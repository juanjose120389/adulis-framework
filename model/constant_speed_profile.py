# -*- coding: utf-8 -*-
"""
Created on Tue Aug 25 17:51:42 2026

@author: Administrador
"""

from dataclasses import dataclass

from model.movement_profile import MovementProfile


@dataclass(slots=True)
class ConstantSpeedProfile(MovementProfile):
    """
    Movement profile with constant speed.
    """

    speed: float

    def get_speed(self, time: float) -> float:
        """
        Return the constant speed.
        """

        return self.speed