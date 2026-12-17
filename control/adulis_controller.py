# -*- coding: utf-8 -*-
"""
ADULIS lighting controller.

First experimental version of the distributed adaptive
lighting control algorithm.
"""

from control.lighting_controller import LightingController


class ADULISController(LightingController):
    """
    Adaptive lighting controller for ADULIS.

    Lighting intensity is determined by the distance
    between each streetlight and the nearest user.

    The controller uses three distance zones:

    - Far from users: minimum intensity
    - Intermediate distance: progressive intensity
    - Close to users: maximum intensity
    """

    def __init__(
        self,
        minimum_intensity: float = 0.20,
        maximum_intensity: float = 1.00,
        full_intensity_range: float = 15.0,
        activation_range: float = 45.0,
    ):
        self.minimum_intensity = minimum_intensity
        self.maximum_intensity = maximum_intensity
        self.full_intensity_range = full_intensity_range
        self.activation_range = activation_range

    def update(
        self,
        users,
        streetlights,
        current_time: float,
    ) -> None:

        for streetlight in streetlights:

            if not users:
                streetlight.intensity = (
                    self.minimum_intensity
                )
                continue

            nearest_distance = min(
                abs(
                    user.position
                    - streetlight.position
                )
                for user in users
            )

            if nearest_distance <= self.full_intensity_range:

                streetlight.intensity = (
                    self.maximum_intensity
                )

            elif nearest_distance >= self.activation_range:

                streetlight.intensity = (
                    self.minimum_intensity
                )

            else:

                intensity_range = (
                    self.activation_range
                    - self.full_intensity_range
                )

                distance_from_full = (
                    nearest_distance
                    - self.full_intensity_range
                )

                intensity_fraction = (
                    1.0
                    - distance_from_full
                    / intensity_range
                )

                streetlight.intensity = (
                    self.minimum_intensity
                    + intensity_fraction
                    * (
                        self.maximum_intensity
                        - self.minimum_intensity
                    )
                )