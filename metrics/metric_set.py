# -*- coding: utf-8 -*-
"""
Created on Thu Aug 27 08:49:57 2026

@author: Administrador
"""
from dataclasses import dataclass, field


@dataclass(slots=True)
class MetricSet:
    """
    Groups the metrics produced by one experiment.
    """

    trajectory: dict[str, float] = field(
        default_factory=dict
    )

    visibility: dict[str, float] = field(
        default_factory=dict
    )

    illumination: dict[str, float] = field(
        default_factory=dict
    )

    safety: dict[str, float] = field(
        default_factory=dict
    )

    energy: dict[str, float] = field(
        default_factory=dict
    )

    control: dict[str, float] = field(
        default_factory=dict
    )