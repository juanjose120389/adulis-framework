from dataclasses import dataclass
import heapq
import random

from network.message import NeighborMessage


@dataclass(frozen=True, slots=True)
class NetworkSnapshot:
    sent: int
    delivered: int
    lost: int
    blocked_by_outage: int
    expired_before_delivery: int
    queued: int
    mean_delivery_delay: float


class SimulatedNetwork:
    """Deterministic-seed network model with latency and packet loss.

    The network does not know how a message affects lighting. It only schedules,
    drops and delivers immutable messages, keeping the communication layer
    independent from the ADULIS control policy.
    """

    def __init__(
        self,
        latency_seconds: float = 0.0,
        packet_loss_probability: float = 0.0,
        random_seed: int = 42,
        outage_start: float | None = None,
        outage_end: float | None = None,
    ) -> None:
        if latency_seconds < 0:
            raise ValueError("latency_seconds must be non-negative")
        if not 0.0 <= packet_loss_probability <= 1.0:
            raise ValueError("packet_loss_probability must be in [0, 1]")
        if (outage_start is None) != (outage_end is None):
            raise ValueError("outage_start and outage_end must be provided together")
        if outage_start is not None and outage_end <= outage_start:
            raise ValueError("outage_end must be greater than outage_start")

        self.latency_seconds = latency_seconds
        self.packet_loss_probability = packet_loss_probability
        self.outage_start = outage_start
        self.outage_end = outage_end
        self._rng = random.Random(random_seed)
        self._queue: list[tuple[float, int, NeighborMessage]] = []
        self._sequence = 0
        self.sent = 0
        self.delivered = 0
        self.lost = 0
        self.blocked_by_outage = 0
        self.expired_before_delivery = 0
        self._delivery_delays: list[float] = []

    def reset(self) -> None:
        self._queue.clear()
        self._sequence = 0
        self.sent = 0
        self.delivered = 0
        self.lost = 0
        self.blocked_by_outage = 0
        self.expired_before_delivery = 0
        self._delivery_delays.clear()

    def send(self, message: NeighborMessage) -> bool:
        """Queue a message or drop it according to the configured loss rate."""

        self.sent += 1
        if (
            self.outage_start is not None
            and self.outage_start <= message.created_at < self.outage_end
        ):
            self.blocked_by_outage += 1
            return False
        if self._rng.random() < self.packet_loss_probability:
            self.lost += 1
            return False

        self._sequence += 1
        heapq.heappush(
            self._queue,
            (message.deliver_at, self._sequence, message),
        )
        return True

    def deliver(self, current_time: float) -> list[NeighborMessage]:
        """Return every non-expired message whose delivery time has arrived."""

        ready: list[NeighborMessage] = []
        while self._queue and self._queue[0][0] <= current_time:
            _, _, message = heapq.heappop(self._queue)
            if message.expires_at < current_time:
                self.expired_before_delivery += 1
                continue
            self.delivered += 1
            self._delivery_delays.append(message.age_at_delivery)
            ready.append(message)
        return ready

    def snapshot(self) -> NetworkSnapshot:
        mean_delay = (
            sum(self._delivery_delays) / len(self._delivery_delays)
            if self._delivery_delays
            else 0.0
        )
        return NetworkSnapshot(
            sent=self.sent,
            delivered=self.delivered,
            lost=self.lost,
            blocked_by_outage=self.blocked_by_outage,
            expired_before_delivery=self.expired_before_delivery,
            queued=len(self._queue),
            mean_delivery_delay=mean_delay,
        )
