# -*- coding: utf-8 -*-
"""
Created on Wed Aug 26 08:34:30 2026

@author: Administrador
"""

from dataclasses import dataclass


@dataclass(slots=True)
class EnvironmentalCondition:
    """
    Represents environmental conditions affecting visibility.
    """

    name: str
    visibility_factor: float

    def __post_init__(self) -> None:
        """
        Validate the visibility factor.
        """

        if not 0.0 < self.visibility_factor <= 1.0:
            raise ValueError(
                "visibility_factor must be "
                "greater than 0 and less than or equal to 1."
            )

    def __str__(self) -> str:
        return (
            f"EnvironmentalCondition("
            f"name={self.name}, "
            f"visibility_factor="
            f"{self.visibility_factor:.2f})"
        )