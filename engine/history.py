from dataclasses import dataclass, field


@dataclass(slots=True)
class UserState:
    """
    Represents the state of one user at a given simulation time.
    """

    user_id: int
    position: float
    speed: float


@dataclass(slots=True)
class StreetLightState:
    """
    Represents the state of one streetlight at a given simulation time.
    """

    streetlight_id: int
    position: float
    intensity: float


@dataclass(slots=True)
class SimulationHistory:
    """
    Stores the simulation states over time.

    Visibility information is stored at two levels:

    visibility_history:
        Environmental visibility range for each
        simulation time step.

    effective_visibility_history:
        Effective visibility experienced by each user
        at each simulation time step after considering
        the illumination received by that user.
    """

    times: list[float] = field(
        default_factory=list
    )

    user_states: list[list[UserState]] = field(
        default_factory=list
    )

    streetlight_states: list[list[StreetLightState]] = field(
        default_factory=list
    )

    visibility_history: list[float] = field(
        default_factory=list
    )

    illumination_history: list[list[float]] = field(
        default_factory=list
    )

    effective_visibility_history: list[list[float]] = field(
        default_factory=list
    )

    active_streetlights_history: list[int] = field(
        default_factory=list
    )

    def record(
        self,
        time: float,
        users,
        streetlights,
        visibility_range: float,
        illumination_levels: list[float],
        effective_visibility_levels: list[float] | None = None,
    ) -> None:
        """
        Record the current simulation state.

        Parameters
        ----------
        time:
            Current simulation time.

        users:
            Current users.

        streetlights:
            Current streetlights.

        visibility_range:
            Environmental visibility range.

        illumination_levels:
            Relative illumination received by each user.

        effective_visibility_levels:
            Effective visibility calculated individually
            for each user.

            This parameter is optional to maintain
            compatibility with previous code.
        """

        self.times.append(
            time
        )

        # -----------------------------------------
        # User states
        # -----------------------------------------

        user_states = [
            UserState(
                user_id=user.id,
                position=user.position,
                speed=user.speed,
            )
            for user in users
        ]

        self.user_states.append(
            user_states
        )

        # -----------------------------------------
        # Streetlight states
        # -----------------------------------------

        streetlight_states = [
            StreetLightState(
                streetlight_id=streetlight.id,
                position=streetlight.position,
                intensity=streetlight.intensity,
            )
            for streetlight in streetlights
        ]

        self.streetlight_states.append(
            streetlight_states
        )

        # -----------------------------------------
        # Environmental visibility
        # -----------------------------------------

        self.visibility_history.append(
            visibility_range
        )

        # -----------------------------------------
        # Illumination
        # -----------------------------------------

        self.illumination_history.append(
            illumination_levels
        )

        # -----------------------------------------
        # Effective visibility
        # -----------------------------------------

        if effective_visibility_levels is None:

            effective_visibility_levels = []

        self.effective_visibility_history.append(
            list(
                effective_visibility_levels
            )
        )

        # -----------------------------------------
        # Active streetlights
        # -----------------------------------------

        active_count = sum(
            1
            for streetlight in streetlights
            if streetlight.intensity > 0.20
        )

        self.active_streetlights_history.append(
            active_count
        )