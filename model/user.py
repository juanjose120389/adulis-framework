from dataclasses import dataclass

from model.movement_profile import MovementProfile


@dataclass(slots=True)
class User:
    """
    Represents a moving user in the simulation.
    """

    id: int
    position: float
    movement_profile: MovementProfile
    direction: int = 1
    current_speed: float = 0.0

    def move(
        self,
        time_step: float,
        current_time: float = 0.0,
    ) -> None:
        """
        Move the user according to its movement profile.
        """

        self.current_speed = (
            self.movement_profile.get_speed(
                current_time
            )
        )

        self.position += (
            self.current_speed
            * time_step
            * self.direction
        )

    @property
    def speed(self) -> float:
        """
        Return the current speed of the user.
        """

        return self.current_speed

    def __str__(self) -> str:
        return (
            f"User("
            f"id={self.id}, "
            f"position={self.position:.2f} m, "
            f"speed={self.speed:.2f} m/s, "
            f"direction={self.direction})"
        )