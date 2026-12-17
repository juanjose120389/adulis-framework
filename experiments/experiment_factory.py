# -*- coding: utf-8 -*-
"""
Created on Sun Sep  6 08:21:54 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Factory for creating ADULIS thesis experiments.

This module transforms an experiment definition such as E03
into the concrete Baseline and ADULIS experiments.
"""

from experiments.experiment import Experiment
from experiments.experiment_definitions import (
    get_experiment_definition,
)

from control.baseline_controller import BaselineController
from control.adulis_controller import ADULISController


# ---------------------------------------------------------
# Controller configuration
# ---------------------------------------------------------

def create_baseline_controller() -> BaselineController:
    """
    Create the baseline lighting controller.
    """

    return BaselineController(
        activation_range=45.0,
        minimum_intensity=0.20,
        maximum_intensity=1.00,
    )


def create_adulis_controller() -> ADULISController:
    """
    Create the ADULIS lighting controller.
    """

    return ADULISController(
        minimum_intensity=0.20,
        maximum_intensity=1.00,
        full_intensity_range=15.0,
        activation_range=45.0,
    )


# ---------------------------------------------------------
# Create baseline experiment
# ---------------------------------------------------------

def create_baseline_experiment(
    experiment_id: str,
) -> Experiment:
    """
    Create the baseline version of a thesis experiment.
    """

    definition = get_experiment_definition(
        experiment_id
    )

    return Experiment(
        experiment_id=f"{experiment_id}-BL",
        name=(
            f"{definition['name']} - Baseline"
        ),
        description=(
            f"{definition['description']} "
            "Baseline lighting control."
        ),
        config=definition["config"],
        controller=create_baseline_controller(),
    )


# ---------------------------------------------------------
# Create ADULIS experiment
# ---------------------------------------------------------

def create_adulis_experiment(
    experiment_id: str,
) -> Experiment:
    """
    Create the ADULIS version of a thesis experiment.
    """

    definition = get_experiment_definition(
        experiment_id
    )

    return Experiment(
        experiment_id=f"{experiment_id}-AD",
        name=(
            f"{definition['name']} - ADULIS"
        ),
        description=(
            f"{definition['description']} "
            "Adaptive ADULIS lighting control."
        ),
        config=definition["config"],
        controller=create_adulis_controller(),
    )


# ---------------------------------------------------------
# Create experiment pair
# ---------------------------------------------------------

def create_experiment_pair(
    experiment_id: str,
) -> list[Experiment]:
    """
    Create both Baseline and ADULIS versions
    of the same experiment.
    """

    baseline = create_baseline_experiment(
        experiment_id
    )

    adulis = create_adulis_experiment(
        experiment_id
    )

    return [
        baseline,
        adulis,
    ]


# ---------------------------------------------------------
# Create experiment set
# ---------------------------------------------------------

def create_experiment_set(
    experiment_id: str,
) -> list[Experiment]:
    """
    Return the complete experimental set for one
    thesis experiment.

    Currently this consists of:

        - Baseline
        - ADULIS
    """

    return create_experiment_pair(
        experiment_id
    )