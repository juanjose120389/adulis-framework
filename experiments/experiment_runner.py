# -*- coding: utf-8 -*-
"""
Created on Thu Sep  3 14:41:12 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Experiment runner for ADULIS simulations.
"""

from dataclasses import dataclass, field

from experiments.experiment import Experiment
from experiments.experiment_result import ExperimentResult


@dataclass(slots=True)
class ExperimentRunner:
    """
    Executes experiments and stores their results.
    """

    results: list[ExperimentResult] = field(
        default_factory=list
    )

    def run(
        self,
        experiment: Experiment,
    ) -> ExperimentResult:
        """
        Execute one experiment and store its result.
        """

        result = experiment.run()

        self.results.append(result)

        return result

    def run_all(
        self,
        experiments: list[Experiment],
    ) -> list[ExperimentResult]:
        """
        Execute a collection of experiments.
        """

        results = []

        for experiment in experiments:
            result = self.run(experiment)
            results.append(result)

        return results

    def get_result(
        self,
        experiment_id: str,
    ) -> ExperimentResult | None:
        """
        Return the result associated with an experiment ID.
        """

        for result in self.results:
            if result.experiment_id == experiment_id:
                return result

        return None

    def clear(self) -> None:
        """
        Clear all stored results.
        """

        self.results.clear()

    def __len__(self) -> int:
        """
        Return the number of stored experiment results.
        """

        return len(self.results)