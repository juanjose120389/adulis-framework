# -*- coding: utf-8 -*-
"""
Created on Thu Aug 27 08:56:24 2026

@author: Administrador
"""

from abc import ABC, abstractmethod


class LightingController(ABC):
    """
    Base class for streetlight control algorithms.
    """

    @abstractmethod
    def update(
        self,
        users,
        streetlights,
        current_time: float,
    ) -> None:
        """
        Update streetlight states.
        """
        pass