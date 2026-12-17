# -*- coding: utf-8 -*-
"""
Safety-related metrics for ADULIS experiments.

Safety is evaluated at user-time level using effective
visibility and user movement.

Effective visibility combines:

    environmental visibility
    +
    relative illumination received by each user

The resulting safety margin represents the visibility
distance remaining after accounting for the user's
reaction distance.
"""

from statistics import mean


def calculate_safety_metrics(
    effective_visibility_history,
    user_states,
    reaction_time: float = 2.0,
) -> dict[str, float]:
    """
    Calculate safety metrics using user-specific
    effective visibility.

    Parameters
    ----------
    effective_visibility_history:
        Historical effective visibility values.

        Each simulation time step contains one effective
        visibility value for each user.

        Structure:

            [
                [user_1_visibility, user_2_visibility, ...],
                [user_1_visibility, user_2_visibility, ...],
                ...
            ]

    user_states:
        Historical user states recorded during
        the simulation.

    reaction_time:
        Assumed reaction time in seconds.

    Returns
    -------
    dict[str, float]
        Safety metrics.
    """

    # --------------------------------------------------
    # Empty histories
    # --------------------------------------------------

    if (
        not effective_visibility_history
        or not user_states
    ):

        return {
            "minimum_safety_margin": 0.0,
            "average_safety_margin": 0.0,
            "critical_visibility_events": 0.0,
        }

    # --------------------------------------------------
    # Validate reaction time
    # --------------------------------------------------

    if reaction_time < 0.0:

        raise ValueError(
            "reaction_time must not be negative."
        )

    safety_margins = []

    critical_events = 0

    # --------------------------------------------------
    # Process each simulation time step
    # --------------------------------------------------

    for time_index, visibility_levels in enumerate(
        effective_visibility_history
    ):

        if time_index >= len(
            user_states
        ):

            break

        states = (
            user_states[
                time_index
            ]
        )

        if not states:

            continue

        # -----------------------------------------
        # Validate user correspondence
        # -----------------------------------------

        if len(
            visibility_levels
        ) != len(
            states
        ):

            raise ValueError(
                "The number of effective visibility "
                "values must match the number of users "
                f"at time index {time_index}."
            )

        # -----------------------------------------
        # Calculate safety for every user
        # -----------------------------------------

        for user_index, user in enumerate(
            states
        ):

            effective_visibility = (
                visibility_levels[
                    user_index
                ]
            )

            reaction_distance = (
                user.speed
                * reaction_time
            )

            safety_margin = (
                effective_visibility
                - reaction_distance
            )

            safety_margins.append(
                safety_margin
            )

            if safety_margin < 0.0:

                critical_events += 1

    # --------------------------------------------------
    # No valid safety values
    # --------------------------------------------------

    if not safety_margins:

        return {
            "minimum_safety_margin": 0.0,
            "average_safety_margin": 0.0,
            "critical_visibility_events": 0.0,
        }

    # --------------------------------------------------
    # Results
    # --------------------------------------------------

    return {
        "minimum_safety_margin": min(
            safety_margins
        ),

        "average_safety_margin": mean(
            safety_margins
        ),

        "critical_visibility_events": float(
            critical_events
        ),
    }