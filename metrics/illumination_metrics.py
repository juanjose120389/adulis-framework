# -*- coding: utf-8 -*-
"""
Illumination metrics for ADULIS experiments.

The relative illumination reference level is imported
from the shared model definition.
"""

from statistics import mean

from model.illumination_reference import (
    DEFAULT_REFERENCE_ILLUMINATION,
)


def calculate_illumination_metrics(
    illumination_levels,
    reference_minimum: float | None = None,
) -> dict[str, float]:
    """
    Calculate illumination performance metrics.

    The current illumination model produces relative
    illumination values rather than physical lux values.

    Parameters
    ----------
    illumination_levels:
        Historical illumination values recorded during
        the simulation. Each time step contains one value
        per user.

    reference_minimum:
        Relative illumination reference used for
        comparison.

        If None, the value derived from the nominal
        ADULIS street-lighting configuration is used.

        This reference is internal to the experimental
        model and is not a normative lighting threshold.

    Returns
    -------
    dict[str, float]
        Illumination metrics.
    """

    if reference_minimum is None:
        reference_minimum = (
            DEFAULT_REFERENCE_ILLUMINATION
        )

    if reference_minimum <= 0.0:
        raise ValueError(
            "reference_minimum must be "
            "greater than zero."
        )

    values = [
        level
        for time_step in illumination_levels
        for level in time_step
    ]

    if not values:
        return {
            "minimum_illumination": 0.0,
            "maximum_illumination": 0.0,
            "average_illumination": 0.0,
            "reference_minimum_illumination": (
                reference_minimum
            ),
            "reference_compliance_percentage": 0.0,
            "average_illumination_deficit": 0.0,
            "reference_below_threshold_events": 0.0,
        }

    minimum_illumination = min(
        values
    )

    maximum_illumination = max(
        values
    )

    average_illumination = mean(
        values
    )

    compliant_values = [
        value
        for value in values
        if value >= reference_minimum
    ]

    reference_compliance_percentage = (
        len(
            compliant_values
        )
        / len(
            values
        )
        * 100.0
    )

    deficits = [
        max(
            0.0,
            reference_minimum - value,
        )
        for value in values
    ]

    average_illumination_deficit = mean(
        deficits
    )

    reference_below_threshold_events = sum(
        1
        for value in values
        if value < reference_minimum
    )

    return {
        "minimum_illumination": (
            minimum_illumination
        ),
        "maximum_illumination": (
            maximum_illumination
        ),
        "average_illumination": (
            average_illumination
        ),
        "reference_minimum_illumination": (
            reference_minimum
        ),
        "reference_compliance_percentage": (
            reference_compliance_percentage
        ),
        "average_illumination_deficit": (
            average_illumination_deficit
        ),
        "reference_below_threshold_events": float(
            reference_below_threshold_events
        ),
    }