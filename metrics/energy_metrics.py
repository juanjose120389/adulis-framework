# -*- coding: utf-8 -*-
"""
Energy consumption metrics for ADULIS simulations.

Energy is calculated by discrete temporal integration
of the total streetlight power over the simulation period.
"""

from statistics import mean


def calculate_energy_metrics(
    streetlight_states,
    times,
    nominal_power: float = 100.0,
) -> dict[str, float]:
    """
    Calculate energy consumption metrics.

    Parameters
    ----------
    streetlight_states:
        Historical streetlight states recorded by the simulation.

    times:
        Simulation timestamps in seconds.

    nominal_power:
        Nominal power of one streetlight at full intensity,
        in watts.

    Returns
    -------
    dict[str, float]
        Energy consumption metrics.
    """

    if not streetlight_states or not times:
        return {
            "total_energy_Wh": 0.0,
            "average_power_W": 0.0,
            "average_active_lights": 0.0,
        }

    power_values = []
    active_lights_values = []

    for states in streetlight_states:

        total_power = sum(
            state.intensity * nominal_power
            for state in states
        )

        active_lights = sum(
            1
            for state in states
            if state.intensity > 0.20
        )

        power_values.append(total_power)
        active_lights_values.append(
            active_lights
        )

    average_power = mean(power_values)

    total_energy_Wh = 0.0

    if len(times) > 1:

        number_of_intervals = min(
            len(times) - 1,
            len(power_values) - 1,
        )

        for i in range(number_of_intervals):

            delta_time = (
                times[i + 1]
                - times[i]
            )

            total_energy_Wh += (
                power_values[i]
                * delta_time
                / 3600.0
            )

    return {
        "total_energy_Wh": total_energy_Wh,
        "average_power_W": average_power,
        "average_active_lights": mean(
            active_lights_values
        ),
    }