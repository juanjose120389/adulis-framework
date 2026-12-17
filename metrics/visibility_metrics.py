# -*- coding: utf-8 -*-
"""
Created on Thu Aug 27 08:28:20 2026

@author: Administrador
"""

from statistics import mean


def calculate_visibility_metrics(
    visibility_ranges: list[float],
) -> dict[str, float]:
    """
    Calculate basic visibility metrics.
    """

    if not visibility_ranges:
        return {
            "minimum_visibility": 0.0,
            "maximum_visibility": 0.0,
            "average_visibility": 0.0,
        }

    return {
        "minimum_visibility": min(visibility_ranges),
        "maximum_visibility": max(visibility_ranges),
        "average_visibility": mean(visibility_ranges),
    }