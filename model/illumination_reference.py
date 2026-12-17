# -*- coding: utf-8 -*-
"""
Created on Wed Sep  9 20:43:40 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Relative illumination reference for ADULIS.

This module defines the nominal reference configuration
used to derive the internal relative illumination
reference level.

The resulting value is model-based and does not represent
lux or a regulatory street-lighting threshold.
"""


# --------------------------------------------------
# Nominal reference configuration
# --------------------------------------------------

REFERENCE_NUMBER_OF_STREETLIGHTS = 20
REFERENCE_STREETLIGHT_SPACING = 30.0
REFERENCE_STREETLIGHT_HEIGHT = 8.0
REFERENCE_STREETLIGHT_INTENSITY = 1.0


# --------------------------------------------------
# Reference illumination calculation
# --------------------------------------------------

def calculate_reference_illumination(
    number_of_streetlights: int = (
        REFERENCE_NUMBER_OF_STREETLIGHTS
    ),
    streetlight_spacing: float = (
        REFERENCE_STREETLIGHT_SPACING
    ),
    streetlight_height: float = (
        REFERENCE_STREETLIGHT_HEIGHT
    ),
    streetlight_intensity: float = (
        REFERENCE_STREETLIGHT_INTENSITY
    ),
) -> float:
    """
    Calculate the relative illumination reference level.

    The reference is evaluated at the midpoint between
    the first two consecutive streetlights of the nominal
    street configuration.

    Streetlights are assumed to be positioned at:

        0, spacing, 2 * spacing, ...

    All streetlights operate at the specified normalized
    intensity.

    The illumination model follows:

        L = sum(I_i / r_i^2)

    where:

        r_i^2 = horizontal_distance^2 + height^2

    The resulting value is a relative illumination level.
    It does not represent lux or a regulatory lighting
    threshold.
    """

    if number_of_streetlights < 1:
        raise ValueError(
            "number_of_streetlights must be "
            "greater than zero."
        )

    if streetlight_spacing <= 0.0:
        raise ValueError(
            "streetlight_spacing must be "
            "greater than zero."
        )

    if streetlight_height <= 0.0:
        raise ValueError(
            "streetlight_height must be "
            "greater than zero."
        )

    if streetlight_intensity < 0.0:
        raise ValueError(
            "streetlight_intensity must not "
            "be negative."
        )

    reference_position = (
        streetlight_spacing
        / 2.0
    )

    total_illumination = 0.0

    for index in range(
        number_of_streetlights
    ):

        streetlight_position = (
            index
            * streetlight_spacing
        )

        horizontal_distance = (
            reference_position
            - streetlight_position
        )

        distance_squared = (
            horizontal_distance ** 2
            + streetlight_height ** 2
        )

        contribution = (
            streetlight_intensity
            / distance_squared
        )

        total_illumination += (
            contribution
        )

    return total_illumination


# --------------------------------------------------
# Default reference illumination
# --------------------------------------------------

DEFAULT_REFERENCE_ILLUMINATION = (
    calculate_reference_illumination()
)