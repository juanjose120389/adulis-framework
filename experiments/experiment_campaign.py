# -*- coding: utf-8 -*-
"""
Experiment campaign management for ADULIS simulations.
"""

from dataclasses import dataclass, field

from experiments.experiment import Experiment
from experiments.experiment_result import ExperimentResult
from experiments.experiment_result_store import ExperimentResultStore


@dataclass(slots=True)
class ExperimentCampaign:
    """
    Represents an experimental campaign.

    A campaign contains several experiments, executes them,
    stores their results and keeps the results available
    for further analysis.
    """

    name: str

    experiments: list[Experiment] = field(
        default_factory=list
    )

    results: list[ExperimentResult] = field(
        default_factory=list
    )

    result_store: ExperimentResultStore = field(
        default_factory=ExperimentResultStore
    )

    # ---------------------------------------------------------
    # Add experiment
    # ---------------------------------------------------------

    def add_experiment(
        self,
        experiment: Experiment,
    ) -> None:
        """
        Add an experiment to the campaign.
        """

        self.experiments.append(experiment)

    # ---------------------------------------------------------
    # Add several experiments
    # ---------------------------------------------------------

    def add_experiments(
        self,
        experiments: list[Experiment],
    ) -> None:
        """
        Add several experiments to the campaign.
        """

        self.experiments.extend(
            experiments
        )

    # ---------------------------------------------------------
    # Run campaign
    # ---------------------------------------------------------

    def run(
        self,
        save_results: bool = True,
    ) -> list[ExperimentResult]:
        """
        Execute all experiments in the campaign.

        Each experiment is executed independently.

        If save_results is True, each result is stored
        immediately after its execution.
        """

        self.results = []

        print(
            f"\nRunning campaign: {self.name}"
        )

        print(
            "=" * 70
        )

        print(
            f"Experiments to execute: "
            f"{len(self.experiments)}"
        )

        for experiment in self.experiments:

            print(
                "\n" + "-" * 70
            )

            print(
                f"Executing: "
                f"{experiment.experiment_id}"
            )

            result = experiment.run()

            self.results.append(
                result
            )

            if save_results:

                output_path = (
                    self.result_store.save(
                        result
                    )
                )

                print(
                    f"Result stored: "
                    f"{output_path}"
                )

        print(
            "\n" + "=" * 70
        )

        print(
            "Campaign completed."
        )

        print(
            f"Results generated: "
            f"{len(self.results)}"
        )

        return self.results

    # ---------------------------------------------------------
    # Get experiment
    # ---------------------------------------------------------

    def get_experiment(
        self,
        experiment_id: str,
    ) -> Experiment | None:
        """
        Return an experiment from the campaign.
        """

        for experiment in self.experiments:

            if experiment.experiment_id == experiment_id:
                return experiment

        return None

    # ---------------------------------------------------------
    # Get result
    # ---------------------------------------------------------

    def get_result(
        self,
        experiment_id: str,
    ) -> ExperimentResult | None:
        """
        Return an executed result from memory.
        """

        for result in self.results:

            if result.experiment_id == experiment_id:
                return result

        return None

    # ---------------------------------------------------------
    # Load stored result
    # ---------------------------------------------------------

    def load_stored_result(
        self,
        experiment_id: str,
    ) -> dict:
        """
        Load a previously stored result from JSON.

        This method is kept as the main public interface
        for compatibility with previous tests and scripts.
        """

        return self.result_store.load(
            experiment_id
        )

    # ---------------------------------------------------------
    # Load result
    # ---------------------------------------------------------

    def load_result(
        self,
        experiment_id: str,
    ) -> dict:
        """
        Alias for load_stored_result().
        """

        return self.load_stored_result(
            experiment_id
        )
    # ---------------------------------------------------------
    # List stored experiments
    # ---------------------------------------------------------

    def stored_experiment_ids(
        self,
    ) -> list[str]:
        """
        Return the IDs of stored experiments.
        """

        return self.result_store.list_experiments()

    # ---------------------------------------------------------
    # Clear memory
    # ---------------------------------------------------------

    def clear_results(self) -> None:
        """
        Clear results currently stored in memory.

        JSON files on disk are not affected.
        """

        self.results.clear()

    # ---------------------------------------------------------
    # Campaign status
    # ---------------------------------------------------------

    @property
    def number_of_experiments(self) -> int:
        """
        Number of experiments defined in the campaign.
        """

        return len(
            self.experiments
        )

    @property
    def number_of_results(self) -> int:
        """
        Number of results generated by the campaign.
        """

        return len(
            self.results
        )
    # ---------------------------------------------------------
    # Length
    # ---------------------------------------------------------

    def __len__(self) -> int:
        """
        Return the number of experiments in the campaign.
        """

        return len(
            self.experiments
        )
    # ---------------------------------------------------------
    # String representation
    # ---------------------------------------------------------

    def __str__(self) -> str:

        return (
            f"ExperimentCampaign("
            f"name='{self.name}', "
            f"experiments="
            f"{self.number_of_experiments}, "
            f"results="
            f"{self.number_of_results})"
        )