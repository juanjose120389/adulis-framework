# -*- coding: utf-8 -*-
"""
Created on Sun Aug  9 22:28:47 2026

@author: Administrador
"""

from dataclasses import dataclass


@dataclass(slots=True)
class Clock:
    """
    Controls simulation time.
    """

    time_step: float
    current_time: float = 0.0
    iteration: int = 0

    def tick(self) -> None:
        """
        Advance the simulation clock by one time step.
        """

        self.current_time += self.time_step
        self.iteration += 1

    def reset(self) -> None:
        """
        Reset the clock to the initial state.
        """

        self.current_time = 0.0
        self.iteration = 0