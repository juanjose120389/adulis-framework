# -*- coding: utf-8 -*-
"""
Created on Wed Aug 26 08:37:06 2026

@author: Administrador
"""

from dataclasses import dataclass

from model.environment import EnvironmentalCondition


@dataclass(slots=True)
class VisibilityModel:
    """
    Calculates the effective visibility range.
    """

    base_range: float

    def calculate(
        self,
        environment: EnvironmentalCondition,
    ) -> float:
        """
        Calculate the effective visibility range.
        """

        return (
            self.base_range
            * environment.visibility_factor
        )
