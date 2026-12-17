from dataclasses import dataclass

from control.adulis_controller import ADULISController
from control.lighting_controller import LightingController
from network.message import NeighborMessage
from network.simulated_network import SimulatedNetwork


@dataclass(slots=True)
class CachedNeighborState:
    message: NeighborMessage
    received_at: float


class CommunicationAwareADULISController(LightingController):
    """ADULIS extension that exchanges bounded neighbor-state messages.

    Local intensity remains governed by the unchanged ADULIS controller. The
    communication layer can only raise the local request using recently
    delivered state from a bounded number of downstream nodes. This makes the
    extension removable and preserves the original control core.
    """

    def __init__(
        self,
        neighbor_count: int = 2,
        sensing_range: float = 15.0,
        message_ttl: float = 30.0,
        event_position_delta: float = 5.0,
        periodic_interval: float | None = None,
        latency_seconds: float = 0.0,
        packet_loss_probability: float = 0.0,
        random_seed: int = 42,
        outage_start: float | None = None,
        outage_end: float | None = None,
    ) -> None:
        if neighbor_count < 0:
            raise ValueError("neighbor_count must be non-negative")
        if sensing_range <= 0 or message_ttl <= 0:
            raise ValueError("sensing_range and message_ttl must be positive")
        if event_position_delta <= 0:
            raise ValueError("event_position_delta must be positive")
        if periodic_interval is not None and periodic_interval <= 0:
            raise ValueError("periodic_interval must be positive")

        self.local_controller = ADULISController()
        self.neighbor_count = neighbor_count
        self.sensing_range = sensing_range
        self.message_ttl = message_ttl
        self.event_position_delta = event_position_delta
        self.periodic_interval = periodic_interval
        self.network = SimulatedNetwork(
            latency_seconds=latency_seconds,
            packet_loss_probability=packet_loss_probability,
            random_seed=random_seed,
            outage_start=outage_start,
            outage_end=outage_end,
        )
        self._next_message_id = 1
        self._last_sent_position: dict[tuple[int, int], float] = {}
        self._last_sent_time: dict[tuple[int, int], float] = {}
        self._cache: dict[tuple[int, int], CachedNeighborState] = {}
        self.local_decisions = 0
        self.communicated_decisions = 0
        self.fallback_decisions = 0
        self.stale_messages_removed = 0

    def reset(self) -> None:
        self.network.reset()
        self._next_message_id = 1
        self._last_sent_position.clear()
        self._last_sent_time.clear()
        self._cache.clear()
        self.local_decisions = 0
        self.communicated_decisions = 0
        self.fallback_decisions = 0
        self.stale_messages_removed = 0

    def update(self, users, streetlights, current_time: float) -> None:
        if current_time == 0.0 and not self._last_sent_time and not self._cache:
            self.reset()

        # Each node exposes only locally sensed users to the unchanged ADULIS
        # controller. This emulates distributed information availability while
        # preserving the original distance-to-intensity policy.
        for light in streetlights:
            local_users = [
                user
                for user in users
                if abs(user.position - light.position) <= self.sensing_range
            ]
            self.local_controller.update(local_users, [light], current_time)
        local_intensities = {light.id: light.intensity for light in streetlights}

        self._deliver_messages(current_time)
        self._remove_stale_messages(current_time)
        self._emit_detected_user_states(users, streetlights, current_time)
        self._deliver_messages(current_time)

        for light in streetlights:
            remote_intensity = self.local_controller.minimum_intensity
            has_remote_state = False
            for (destination_id, _), cached in self._cache.items():
                if destination_id != light.id:
                    continue
                has_remote_state = True
                remote_intensity = max(
                    remote_intensity,
                    self._intensity_from_message(light.position, cached.message),
                )

            if remote_intensity > local_intensities[light.id]:
                light.intensity = remote_intensity
                self.communicated_decisions += 1
            else:
                light.intensity = local_intensities[light.id]
                self.local_decisions += 1
                if not has_remote_state and self.neighbor_count > 0:
                    self.fallback_decisions += 1

    def _deliver_messages(self, current_time: float) -> None:
        for message in self.network.deliver(current_time):
            self._cache[(message.destination_id, message.user_id)] = (
                CachedNeighborState(message=message, received_at=current_time)
            )

    def _remove_stale_messages(self, current_time: float) -> None:
        stale = [
            key
            for key, cached in self._cache.items()
            if cached.message.expires_at < current_time
        ]
        for key in stale:
            del self._cache[key]
            self.stale_messages_removed += 1

    def _emit_detected_user_states(self, users, streetlights, current_time: float) -> None:
        if self.neighbor_count == 0:
            return

        ordered = sorted(streetlights, key=lambda light: light.position)
        indices = {light.id: index for index, light in enumerate(ordered)}

        for source in ordered:
            for user in users:
                if abs(user.position - source.position) > self.sensing_range:
                    continue
                key = (source.id, user.id)
                if not self._should_send(key, user.position, current_time):
                    continue

                direction = 1 if user.direction >= 0 else -1
                source_index = indices[source.id]
                for hop in range(1, self.neighbor_count + 1):
                    destination_index = source_index + direction * hop
                    if not 0 <= destination_index < len(ordered):
                        break
                    destination = ordered[destination_index]
                    deliver_at = current_time + self.network.latency_seconds
                    message = NeighborMessage(
                        message_id=self._next_message_id,
                        source_id=source.id,
                        destination_id=destination.id,
                        user_id=user.id,
                        user_position=user.position,
                        user_speed=user.speed,
                        user_direction=user.direction,
                        hop=hop,
                        created_at=current_time,
                        deliver_at=deliver_at,
                        expires_at=current_time + self.message_ttl,
                    )
                    self._next_message_id += 1
                    self.network.send(message)

                self._last_sent_position[key] = user.position
                self._last_sent_time[key] = current_time

    def _should_send(
        self,
        key: tuple[int, int],
        user_position: float,
        current_time: float,
    ) -> bool:
        if key not in self._last_sent_position:
            return True
        if self.periodic_interval is not None:
            return current_time - self._last_sent_time[key] >= self.periodic_interval
        return abs(user_position - self._last_sent_position[key]) >= self.event_position_delta

    def _intensity_from_message(
        self,
        streetlight_position: float,
        message: NeighborMessage,
    ) -> float:
        distance = abs(message.user_position - streetlight_position)
        if distance <= self.local_controller.full_intensity_range:
            return self.local_controller.maximum_intensity
        if distance >= self.local_controller.activation_range:
            return self.local_controller.minimum_intensity

        fraction = 1.0 - (
            distance - self.local_controller.full_intensity_range
        ) / (
            self.local_controller.activation_range
            - self.local_controller.full_intensity_range
        )
        return self.local_controller.minimum_intensity + fraction * (
            self.local_controller.maximum_intensity
            - self.local_controller.minimum_intensity
        )

    def communication_metrics(self) -> dict[str, float]:
        snapshot = self.network.snapshot()
        decisions = self.local_decisions + self.communicated_decisions
        return {
            "messages_sent": float(snapshot.sent),
            "messages_delivered": float(snapshot.delivered),
            "messages_lost": float(snapshot.lost),
            "messages_blocked_by_outage": float(snapshot.blocked_by_outage),
            "messages_expired_before_delivery": float(
                snapshot.expired_before_delivery
            ),
            "mean_delivery_delay_s": snapshot.mean_delivery_delay,
            "communicated_decision_ratio": (
                self.communicated_decisions / decisions if decisions else 0.0
            ),
            "fallback_decisions": float(self.fallback_decisions),
            "stale_messages_removed": float(self.stale_messages_removed),
        }
