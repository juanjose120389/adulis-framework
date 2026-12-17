from dataclasses import dataclass, field

from model.streetlight import StreetLight


@dataclass(slots=True)
class Street:
    """
    Represents the street where the simulation takes place.
    """

    length: float
    width: float

    streetlights: list[StreetLight] = field(default_factory=list)

    def __str__(self) -> str:

        return (
            f"Street("
            f"length={self.length:.1f} m, "
            f"width={self.width:.1f} m, "
            f"streetlights={len(self.streetlights)})"
        )
    