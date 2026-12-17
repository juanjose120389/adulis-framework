# -*- coding: utf-8 -*-
"""
Created on Thu Aug 27 08:57:13 2026

@author: Administrador
"""

from control.lighting_controller import LightingController


class BaselineController(LightingController):
    """
    Basic baseline lighting controller.

    Streetlights turn on at full intensity when a user
    is within the activation range.
    Otherwise they remain at minimum intensity.
    """

    def __init__(
        self,
        activation_range: float = 45.0,
        minimum_intensity: float = 0.20,
        maximum_intensity: float = 1.00,
    ):
        self.activation_range = activation_range
        self.minimum_intensity = minimum_intensity
        self.maximum_intensity = maximum_intensity

    def update(
        self,
        users,
        streetlights,
        current_time: float,
    ) -> None:

        for streetlight in streetlights:

            nearby_user = any(
                abs(
                    user.position
                    - streetlight.position
                )
                <= self.activation_range
                for user in users
            )

            if nearby_user:
                streetlight.intensity = (
                    self.maximum_intensity
                )
            else:
                streetlight.intensity = (
                    self.minimum_intensity
                )