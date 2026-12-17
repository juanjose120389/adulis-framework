# -*- coding: utf-8 -*-
"""
Created on Tue Aug 25 17:50:49 2026

@author: Administrador
"""

from abc import ABC, abstractmethod


class MovementProfile(ABC):
    """
    Defines the movement profile of a user.
    """

    @abstractmethod
    def get_speed(self, time: float) -> float:
        """
        Return the user speed at a given time.
        """
        pass