# -*- coding: utf-8 -*-
"""
Created on Tue Aug  4 09:39:30 2026

@author: Administrador
"""

from model.streetlight import StreetLight


def create_streetlights(
    count: int,
    spacing: float,
    height: float
) -> list[StreetLight]:
    """
    Create equally spaced streetlights.
    """

    return [
        StreetLight(
            id=i + 1,
            position=i * spacing,
            height=height
        )
        for i in range(count)
    ]