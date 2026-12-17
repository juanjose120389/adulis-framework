from dataclasses import dataclass, field

from engine.clock import Clock
from engine.history import SimulationHistory

from model.environment import EnvironmentalCondition
from model.street import Street
from model.user import User

from model.visibility import VisibilityModel
from model.illumination import IlluminationModel
from model.effective_visibility import (
    EffectiveVisibilityModel,
)

from control.lighting_controller import LightingController


@dataclass(slots=True)
class Simulation:
    """
    Represents one simulation.

    The simulation coordinates:

        users
        environment
        lighting controller
        streetlights
        environmental visibility model
        illumination model
        effective visibility model
        simulation history
    """

    street: Street

    users: list[User] = field(
        default_factory=list
    )

    environment: EnvironmentalCondition = field(
        default_factory=lambda: EnvironmentalCondition(
            name="normal",
            visibility_factor=1.0,
        )
    )

    clock: Clock = field(
        default_factory=lambda: Clock(
            time_step=1.0
        )
    )

    history: SimulationHistory = field(
        default_factory=SimulationHistory
    )

    visibility_model: VisibilityModel = field(
        default_factory=lambda: VisibilityModel(
            base_range=100.0
        )
    )

    illumination_model: IlluminationModel = field(
        default_factory=IlluminationModel
    )

    effective_visibility_model: EffectiveVisibilityModel = field(
        default_factory=EffectiveVisibilityModel
    )

    controller: LightingController | None = None

    # --------------------------------------------------
    # Initialize
    # --------------------------------------------------

    def initialize(self) -> None:
        """
        Initialize the simulation.

        The controller is executed first so that the
        initial streetlight states are already determined
        before illumination and effective visibility are
        calculated.
        """

        self.clock.reset()

        self.history = (
            SimulationHistory()
        )

        # -----------------------------------------
        # Initialize user speeds
        # -----------------------------------------

        for user in self.users:

            user.current_speed = (
                user.movement_profile.get_speed(
                    self.clock.current_time
                )
            )

        # -----------------------------------------
        # Apply lighting controller
        # -----------------------------------------

        if self.controller is not None:

            self.controller.update(
                users=self.users,
                streetlights=(
                    self.street.streetlights
                ),
                current_time=(
                    self.clock.current_time
                ),
            )

        # -----------------------------------------
        # Record initial state
        # -----------------------------------------

        self._record_state()

    # --------------------------------------------------
    # Step
    # --------------------------------------------------

    def step(self) -> None:
        """
        Execute one simulation step.

        Order:

        1. Move users.
        2. Advance simulation clock.
        3. Execute lighting controller.
        4. Calculate environmental visibility.
        5. Calculate illumination for each user.
        6. Calculate effective visibility for each user.
        7. Record simulation state.
        """

        # -----------------------------------------
        # 1. Move users
        # -----------------------------------------

        for user in self.users:

            user.move(
                time_step=(
                    self.clock.time_step
                ),
                current_time=(
                    self.clock.current_time
                ),
            )

        # -----------------------------------------
        # 2. Advance clock
        # -----------------------------------------

        self.clock.tick()

        # -----------------------------------------
        # 3. Execute lighting controller
        # -----------------------------------------

        if self.controller is not None:

            self.controller.update(
                users=self.users,
                streetlights=(
                    self.street.streetlights
                ),
                current_time=(
                    self.clock.current_time
                ),
            )

        # -----------------------------------------
        # 4-7. Calculate and record state
        # -----------------------------------------

        self._record_state()

    # --------------------------------------------------
    # Record state
    # --------------------------------------------------

    def _record_state(self) -> None:
        """
        Calculate current measurements and record the
        complete simulation state.
        """

        # -----------------------------------------
        # Environmental visibility
        # -----------------------------------------

        visibility_range = (
            self.visibility_model.calculate(
                self.environment
            )
        )

        # -----------------------------------------
        # Illumination received by each user
        # -----------------------------------------

        illumination_levels = [
            self.illumination_model.calculate(
                user_position=user.position,
                streetlights=(
                    self.street.streetlights
                ),
            )
            for user in self.users
        ]

        # -----------------------------------------
        # Effective visibility for each user
        # -----------------------------------------

        effective_visibility_levels = [
            self.effective_visibility_model.calculate(
                environmental_visibility=(
                    visibility_range
                ),
                illumination=illumination,
            )
            for illumination in illumination_levels
        ]

        # -----------------------------------------
        # Store state
        # -----------------------------------------

        self.history.record(
            time=(
                self.clock.current_time
            ),
            users=(
                self.users
            ),
            streetlights=(
                self.street.streetlights
            ),
            visibility_range=(
                visibility_range
            ),
            illumination_levels=(
                illumination_levels
            ),
            effective_visibility_levels=(
                effective_visibility_levels
            ),
        )

    # --------------------------------------------------
    # Reset
    # --------------------------------------------------

    def reset(self) -> None:
        """
        Reset the simulation.
        """

        self.clock.reset()

        self.history = (
            SimulationHistory()
        )

        for user in self.users:

            user.current_speed = (
                user.movement_profile.get_speed(
                    0.0
                )
            )

        # -----------------------------------------
        # Restore controller state
        # -----------------------------------------

        if self.controller is not None:

            self.controller.update(
                users=self.users,
                streetlights=(
                    self.street.streetlights
                ),
                current_time=0.0,
            )

    # --------------------------------------------------
    # String representation
    # --------------------------------------------------

    def __str__(self) -> str:

        return (
            f"Simulation("
            f"time={self.clock.current_time:.1f}s, "
            f"iteration={self.clock.iteration}, "
            f"users={len(self.users)}, "
            f"environment={self.environment.name})"
        )