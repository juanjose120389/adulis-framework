# -*- coding: utf-8 -*-
"""
Created on Thu Aug 27 08:34:41 2026

@author: Administrador
"""

from math import sqrt


class IlluminationModel:
    """
    Calculates the illumination received by a user
    from a set of streetlights.
    """

    def calculate(
        self,
        user_position: float,
        streetlights,
    ) -> float:
        """
        Calculate total illumination at the user's position.
        """

        total_illumination = 0.0

        for streetlight in streetlights:

            horizontal_distance = (
                user_position - streetlight.position
            )

            distance = sqrt(
                horizontal_distance ** 2
                + streetlight.height ** 2
            )

            if distance == 0:
                continue

            contribution = (
                streetlight.intensity
                / distance ** 2
            )

            total_illumination += contribution

        return total_illumination