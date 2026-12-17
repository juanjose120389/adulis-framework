# -*- coding: utf-8 -*-
"""
Created on Wed Sep  2 09:49:42 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Control performance metrics for ADULIS experiments.
"""

from statistics import mean


def calculate_control_metrics(
    streetlight_states,
    minimum_intensity: float = 0.20,
    maximum_intensity: float = 1.00,
) -> dict[str, float]:
    """
    Calculate lighting-control performance metrics.

    Parameters
    ----------
    streetlight_states:
        Historical streetlight states recorded by the simulation.

    minimum_intensity:
        Minimum permitted streetlight intensity.

    maximum_intensity:
        Maximum permitted streetlight intensity.

    Returns
    -------
    dict[str, float]
        Control performance metrics.
    """

    if not streetlight_states:
        return {
            "average_intensity": 0.0,
            "minimum_intensity_observed": 0.0,
            "maximum_intensity_observed": 0.0,
            "maximum_intensity_percentage": 0.0,
            "minimum_intensity_percentage": 0.0,
            "intensity_variability": 0.0,
            "intensity_changes": 0.0,
        }

    all_intensities = [
        state.intensity
        for states in streetlight_states
        for state in states
    ]

    if not all_intensities:
        return {
            "average_intensity": 0.0,
            "minimum_intensity_observed": 0.0,
            "maximum_intensity_observed": 0.0,
            "maximum_intensity_percentage": 0.0,
            "minimum_intensity_percentage": 0.0,
            "intensity_variability": 0.0,
            "intensity_changes": 0.0,
        }

    average_intensity = mean(all_intensities)

    minimum_observed = min(all_intensities)
    maximum_observed = max(all_intensities)

    maximum_count = sum(
        1
        for intensity in all_intensities
        if intensity >= maximum_intensity
    )

    minimum_count = sum(
        1
        for intensity in all_intensities
        if intensity <= minimum_intensity
    )

    total_values = len(all_intensities)

    maximum_percentage = (
        maximum_count / total_values * 100.0
    )

    minimum_percentage = (
        minimum_count / total_values * 100.0
    )

    # --------------------------------------------------
    # Intensity variability
    # --------------------------------------------------

    if len(all_intensities) > 1:
        intensity_variability = (
            sum(
                abs(
                    all_intensities[index]
                    - all_intensities[index - 1]
                )
                for index in range(1, len(all_intensities))
            )
            / (len(all_intensities) - 1)
        )
    else:
        intensity_variability = 0.0

    # --------------------------------------------------
    # Intensity changes over time
    # --------------------------------------------------

    intensity_changes = 0

    for previous_states, current_states in zip(
        streetlight_states[:-1],
        streetlight_states[1:],
    ):

        for previous, current in zip(
            previous_states,
            current_states,
        ):

            if abs(
                current.intensity
                - previous.intensity
            ) > 1e-6:

                intensity_changes += 1

    return {
        "average_intensity": average_intensity,
        "minimum_intensity_observed": minimum_observed,
        "maximum_intensity_observed": maximum_observed,
        "maximum_intensity_percentage": maximum_percentage,
        "minimum_intensity_percentage": minimum_percentage,
        "intensity_variability": intensity_variability,
        "intensity_changes": float(intensity_changes),
    }