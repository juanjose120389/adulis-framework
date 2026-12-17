from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class NeighborMessage:
    """State notification sent from one lighting node to a nearby node."""

    message_id: int
    source_id: int
    destination_id: int
    user_id: int
    user_position: float
    user_speed: float
    user_direction: int
    hop: int
    created_at: float
    deliver_at: float
    expires_at: float

    @property
    def age_at_delivery(self) -> float:
        return self.deliver_at - self.created_at
