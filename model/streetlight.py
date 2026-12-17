from dataclasses import dataclass


@dataclass(slots=True)
class StreetLight:
    """
    Represents a streetlight in the simulation.
    """

    id: int
    position: float
    height: float
    intensity: float = 1.0

    def __str__(self) -> str:
        return (
            f"StreetLight("
            f"id={self.id}, "
            f"position={self.position:.1f} m, "
            f"height={self.height:.1f} m, "
            f"intensity={self.intensity:.2f})"
        )