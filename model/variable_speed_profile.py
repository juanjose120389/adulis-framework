# -*- coding: utf-8 -*-
"""
Created on Tue Aug 25 17:57:53 2026

@author: Administrador
"""

from dataclasses import dataclass

from model.movement_profile import MovementProfile


@dataclass(slots=True)
class VariableSpeedProfile(MovementProfile):
    """
    Movement profile defined by time intervals and speeds.
    """

    intervals: list[tuple[float, float, float]]

    def get_speed(self, time: float) -> float:
        """
        Return the speed corresponding to the current time.
        """

        for start_time, end_time, speed in self.intervals:
            if start_time <= time < end_time:
                return speed

        return self.intervals[-1][2]