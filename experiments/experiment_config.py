# -*- coding: utf-8 -*-
"""
Created on Sun Aug  9 22:51:51 2026

@author: Administrador
"""

from dataclasses import dataclass


@dataclass(slots=True)
class ExperimentConfig:
    """
    Configuration parameters for an ADULIS experiment.
    """

    street_length: float
    street_width: float

    number_of_streetlights: int
    streetlight_spacing: float
    streetlight_height: float

    number_of_users: int
    user_speed: float

    time_step: float
    duration: float
    user_initial_margin: float
    
    movement_profile_type: str = "constant"
    environment_name: str = "normal"
    environment_visibility_factor: float = 1.0