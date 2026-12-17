# -*- coding: utf-8 -*-
"""
Created on Thu Sep 10 09:21:30 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Created on Thu Sep 10 09:13:41 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Context-aware ADULIS lighting controller.

Experimental extension of the original ADULIS controller
for environmentally aware adaptive street lighting.

The controller preserves the original proximity-based logic,
but modifies the activation range according to the
environmental visibility factor.
"""

from control.lighting_controller import LightingController


class ContextAwareADULISController(LightingController):
    """
    Context-aware extension of the ADULIS controller.

    The activation range is dynamically calculated as:

        d_activation =
            base_activation_range
            + gamma * (1 - environment_visibility_factor)

    Therefore:

    - Normal conditions:
        environment_visibility_factor = 1.0
        d_activation = base_activation_range

    - Degraded conditions:
        environment_visibility_factor < 1.0
        d_activation increases

    This allows the lighting system to begin increasing
    illumination earlier when environmental visibility
    deteriorates.

    The environmental visibility factor is assumed to remain
    constant during each experimental run.
    """

    def __init__(
        self,
        environment_visibility_factor: float,
        gamma: float = 40.0,
        minimum_intensity: float = 0.20,
        maximum_intensity: float = 1.00,
        full_intensity_range: float = 15.0,
        base_activation_range: float = 45.0,
    ):
        if not 0.0 < environment_visibility_factor <= 1.0:
            raise ValueError(
                "environment_visibility_factor must be "
                "greater than 0 and less than or equal to 1."
            )

        if gamma < 0.0:
            raise ValueError(
                "gamma must be greater than or equal to 0."
            )

        if full_intensity_range >= base_activation_range:
            raise ValueError(
                "full_intensity_range must be smaller than "
                "base_activation_range."
            )

        self.environment_visibility_factor = (
            environment_visibility_factor
        )

        self.gamma = gamma
        self.minimum_intensity = minimum_intensity
        self.maximum_intensity = maximum_intensity
        self.full_intensity_range = full_intensity_range
        self.base_activation_range = base_activation_range

    def calculate_activation_range(self) -> float:
        """
        Calculate the context-dependent activation range.

        Returns
        -------
        float
            Activation distance in meters.
        """

        return (
            self.base_activation_range
            + self.gamma
            * (
                1.0
                - self.environment_visibility_factor
            )
        )

    def update(
        self,
        users,
        streetlights,
        current_time: float,
    ) -> None:
        """
        Update streetlight intensities.

        Parameters
        ----------
        users
            Current simulated users.

        streetlights
            Streetlights controlled by the system.

        current_time
            Current simulation time. Included to preserve
            compatibility with the LightingController
            interface.
        """

        activation_range = (
            self.calculate_activation_range()
        )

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

            if (
                nearest_distance
                <= self.full_intensity_range
            ):
                streetlight.intensity = (
                    self.maximum_intensity
                )

            elif (
                nearest_distance
                >= activation_range
            ):
                streetlight.intensity = (
                    self.minimum_intensity
                )

            else:
                intensity_range = (
                    activation_range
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