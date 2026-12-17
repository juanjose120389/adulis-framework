# -*- coding: utf-8 -*-
"""
Created on Thu Sep 10 08:14:36 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-

"""
Validation test for ADULIS energy metrics.
"""

from dataclasses import dataclass

from metrics.energy_metrics import (
    calculate_energy_metrics,
)


@dataclass
class StreetLightState:
    intensity: float


def test_constant_full_power():
    """
    One 100 W streetlight operating at full intensity
    for 60 seconds should consume 1.666666... Wh.
    """

    times = [
        float(t)
        for t in range(61)
    ]

    streetlight_states = [
        [
            StreetLightState(
                intensity=1.0
            )
        ]
        for _ in times
    ]

    metrics = calculate_energy_metrics(
        streetlight_states=streetlight_states,
        times=times,
        nominal_power=100.0,
    )

    expected_energy = (
        100.0
        * 60.0
        / 3600.0
    )

    print()
    print("=" * 70)
    print("ADULIS ENERGY METRICS VALIDATION")
    print("=" * 70)

    print(
        f"Expected energy: "
        f"{expected_energy:.12f} Wh"
    )

    print(
        f"Calculated energy: "
        f"{metrics['total_energy_Wh']:.12f} Wh"
    )

    print(
        f"Average power: "
        f"{metrics['average_power_W']:.6f} W"
    )

    difference = abs(
        metrics["total_energy_Wh"]
        - expected_energy
    )

    print(
        f"Absolute difference: "
        f"{difference:.12e}"
    )

    assert difference < 1e-12

    assert abs(
        metrics["average_power_W"]
        - 100.0
    ) < 1e-12

    print()
    print("ENERGY VALIDATION PASSED")
    print("=" * 70)


if __name__ == "__main__":
    test_constant_full_power()