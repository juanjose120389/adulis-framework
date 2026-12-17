# -*- coding: utf-8 -*-
"""
Created on Thu Sep  3 14:42:53 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Experiment suite for ADULIS simulations.
"""

from dataclasses import dataclass, field

from experiments.experiment import Experiment


@dataclass(slots=True)
class ExperimentSuite:
    """
    Collection of experiments to be executed.
    """

    experiments: list[Experiment] = field(
        default_factory=list
    )

    def add(
        self,
        experiment: Experiment,
    ) -> None:
        """
        Add an experiment to the suite.
        """

        self.experiments.append(experiment)

    def get(
        self,
        experiment_id: str,
    ) -> Experiment | None:
        """
        Return an experiment by its ID.
        """

        for experiment in self.experiments:
            if experiment.experiment_id == experiment_id:
                return experiment

        return None

    def clear(self) -> None:
        """
        Remove all experiments from the suite.
        """

        self.experiments.clear()

    def __len__(self) -> int:
        """
        Return the number of experiments in the suite.
        """

        return len(self.experiments)