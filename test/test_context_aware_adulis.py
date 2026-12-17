# -*- coding: utf-8 -*-
"""
Created on Thu Sep 10 09:14:14 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Validation tests for Context-Aware ADULIS.
"""

from dataclasses import dataclass

from control.adulis_controller import (
    ADULISController,
)
from control.context_aware_adulis_controller import (
    ContextAwareADULISController,
)


@dataclass
class SampleUser:
    position: float


@dataclass
class SampleStreetlight:
    position: float
    intensity: float = 0.20


def test_normal_environment_equivalence():

    users = [
        SampleUser(position=30.0),
    ]

    positions = [
        0.0,
        15.0,
        30.0,
        45.0,
        60.0,
        75.0,
        90.0,
    ]

    adulis_lights = [
        SampleStreetlight(position=position)
        for position in positions
    ]

    context_lights = [
        SampleStreetlight(position=position)
        for position in positions
    ]

    adulis = ADULISController()

    context_adulis = (
        ContextAwareADULISController(
            environment_visibility_factor=1.0,
            gamma=40.0,
        )
    )

    adulis.update(
        users,
        adulis_lights,
        current_time=0.0,
    )

    context_adulis.update(
        users,
        context_lights,
        current_time=0.0,
    )

    print(
        "\nNormal environmental conditions"
    )

    print(
        "Context activation range:",
        context_adulis.calculate_activation_range(),
    )

    print()

    for adulis_light, context_light in zip(
        adulis_lights,
        context_lights,
    ):

        print(
            f"Position "
            f"{adulis_light.position:6.1f} m | "
            f"ADULIS "
            f"{adulis_light.intensity:.6f} | "
            f"Context "
            f"{context_light.intensity:.6f}"
        )

        assert abs(
            adulis_light.intensity
            - context_light.intensity
        ) < 1e-12


def test_context_activation_ranges():

    expected_values = {
        1.00: 45.0,
        0.90: 49.0,
        0.80: 53.0,
        0.70: 57.0,
        0.60: 61.0,
        0.55: 63.0,
    }

    print(
        "\nContext activation ranges"
    )

    for visibility_factor, expected in (
        expected_values.items()
    ):

        controller = (
            ContextAwareADULISController(
                environment_visibility_factor=(
                    visibility_factor
                ),
                gamma=40.0,
            )
        )

        calculated = (
            controller.calculate_activation_range()
        )

        print(
            f"f_env = "
            f"{visibility_factor:.2f} | "
            f"expected = {expected:.1f} m | "
            f"calculated = {calculated:.1f} m"
        )

        assert abs(
            calculated - expected
        ) < 1e-12


if __name__ == "__main__":

    test_normal_environment_equivalence()

    test_context_activation_ranges()

    print(
        "\nAll Context-Aware ADULIS "
        "validation tests passed."
    )
