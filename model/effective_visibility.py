# -*- coding: utf-8 -*-
"""
Effective visibility model for ADULIS.

This model combines environmental visibility with the
relative illumination received by an individual user.

The model is experimental and normalized. It does not
represent a physical photometric visibility law.
"""

from dataclasses import dataclass

from model.illumination_reference import (
    DEFAULT_REFERENCE_ILLUMINATION,
)


@dataclass(slots=True)
class EffectiveVisibilityModel:
    """
    Calculates modeled effective visibility.

    The illumination reference is derived from the
    nominal ADULIS street-lighting configuration.

    The resulting effective visibility is an analytical
    surrogate and must not be interpreted as a physical
    or psychophysically validated human visibility model.
    """

    reference_illumination: float = (
        DEFAULT_REFERENCE_ILLUMINATION
    )

    def __post_init__(self) -> None:
        """
        Validate model parameters.
        """

        if self.reference_illumination <= 0.0:
            raise ValueError(
                "reference_illumination must be "
                "greater than zero."
            )

    def illumination_factor(
        self,
        illumination: float,
    ) -> float:
        """
        Calculate the normalized illumination factor.

        The factor is defined as:

            f_L = min(
                1,
                illumination
                / reference_illumination
            )

        A value of 1 indicates that the modeled relative
        illumination reaches or exceeds the reference
        level.

        This relationship is an experimental analytical
        assumption. It does not imply that proportional
        changes in relative illumination produce
        equivalent proportional changes in human
        visibility distance.
        """

        if illumination <= 0.0:
            return 0.0

        factor = (
            illumination
            / self.reference_illumination
        )

        return min(
            1.0,
            factor,
        )

    def calculate(
        self,
        environmental_visibility: float,
        illumination: float,
    ) -> float:
        """
        Calculate modeled effective visibility.

        The model is defined as:

            V_eff = V_env * f_L

        where:

            V_eff:
                Modeled effective visibility.

            V_env:
                Environmental visibility.

            f_L:
                Normalized illumination factor.

        This value is an experimental surrogate used for
        comparative analysis between lighting-control
        strategies.

        It does not represent measured human visibility,
        visual detection distance, or accident risk.
        """

        if environmental_visibility < 0.0:
            raise ValueError(
                "environmental_visibility must not "
                "be negative."
            )

        factor = (
            self.illumination_factor(
                illumination
            )
        )

        return (
            environmental_visibility
            * factor
        )