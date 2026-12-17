
# -*- coding: utf-8 -*-
"""
Analysis of stored ADULIS experimental campaign results.
"""

from dataclasses import dataclass
from pathlib import Path
import json


@dataclass(slots=True)
class ExperimentComparison:
    """
    Comparison between Baseline and ADULIS
    for one experimental scenario.
    """

    experiment_id: str

    baseline_energy_Wh: float
    adulis_energy_Wh: float
    energy_reduction_percentage: float

    baseline_power_W: float
    adulis_power_W: float

    baseline_illumination: float
    adulis_illumination: float

    baseline_compliance_percentage: float
    adulis_compliance_percentage: float

    baseline_illumination_deficit: float
    adulis_illumination_deficit: float

    baseline_safety_margin: float
    adulis_safety_margin: float

    baseline_average_intensity: float
    adulis_average_intensity: float

    baseline_intensity_variability: float
    adulis_intensity_variability: float

    baseline_intensity_changes: float
    adulis_intensity_changes: float


class ExperimentAnalysis:
    """
    Loads stored experiment results and compares
    Baseline and ADULIS strategies.
    """

    def __init__(
        self,
        results_directory: str | Path = "results",
    ):

        self.results_directory = Path(
            results_directory
        )

    # --------------------------------------------------
    # Load JSON
    # --------------------------------------------------

    def load_result(
        self,
        experiment_id: str,
    ) -> dict:

        scenario_id = experiment_id.split("-")[0]

        file_path = (
            self.results_directory
            / scenario_id
            / f"{experiment_id}.json"
        )

        if not file_path.exists():

            raise FileNotFoundError(
                f"Result not found: {file_path}"
            )

        with open(
            file_path,
            "r",
            encoding="utf-8",
        ) as file:

            return json.load(file)

    # --------------------------------------------------
    # Check stored result
    # --------------------------------------------------

    def result_exists(
        self,
        experiment_id: str,
    ) -> bool:

        scenario_id = experiment_id.split("-")[0]

        file_path = (
            self.results_directory
            / scenario_id
            / f"{experiment_id}.json"
        )

        return file_path.exists()

    # --------------------------------------------------
    # Discover complete scenarios
    # --------------------------------------------------

    def discover_scenarios(self) -> list[str]:
        """
        Discover scenarios for which both Baseline
        and ADULIS results are available.
        """

        if not self.results_directory.exists():
            return []

        scenarios = []

        for scenario_directory in sorted(
            self.results_directory.iterdir()
        ):

            if not scenario_directory.is_dir():
                continue

            scenario_id = scenario_directory.name

            baseline_file = (
                scenario_directory
                / f"{scenario_id}-BL.json"
            )

            adulis_file = (
                scenario_directory
                / f"{scenario_id}-AD.json"
            )

            if (
                baseline_file.exists()
                and adulis_file.exists()
            ):

                scenarios.append(
                    scenario_id
                )

        return scenarios

    # --------------------------------------------------
    # Discover incomplete scenarios
    # --------------------------------------------------

    def discover_incomplete_scenarios(
        self,
    ) -> list[str]:
        """
        Return scenarios where only one of the two
        control strategies has been stored.
        """

        if not self.results_directory.exists():
            return []

        incomplete = []

        for scenario_directory in sorted(
            self.results_directory.iterdir()
        ):

            if not scenario_directory.is_dir():
                continue

            scenario_id = scenario_directory.name

            baseline_file = (
                scenario_directory
                / f"{scenario_id}-BL.json"
            )

            adulis_file = (
                scenario_directory
                / f"{scenario_id}-AD.json"
            )

            baseline_exists = (
                baseline_file.exists()
            )

            adulis_exists = (
                adulis_file.exists()
            )

            if (
                baseline_exists
                != adulis_exists
            ):

                incomplete.append(
                    scenario_id
                )

        return incomplete

    # --------------------------------------------------
    # Extract metric
    # --------------------------------------------------

    @staticmethod
    def metric(
        result: dict,
        group: str,
        key: str,
        default: float = 0.0,
    ) -> float:

        return float(
            result
            .get("metrics", {})
            .get(group, {})
            .get(key, default)
        )

    # --------------------------------------------------
    # Compare one scenario
    # --------------------------------------------------

    def compare(
        self,
        scenario_id: str,
    ) -> ExperimentComparison:

        baseline = self.load_result(
            f"{scenario_id}-BL"
        )

        adulis = self.load_result(
            f"{scenario_id}-AD"
        )

        baseline_energy = self.metric(
            baseline,
            "energy",
            "total_energy_Wh",
        )

        adulis_energy = self.metric(
            adulis,
            "energy",
            "total_energy_Wh",
        )

        if baseline_energy > 0:

            energy_reduction = (
                (baseline_energy - adulis_energy)
                / baseline_energy
                * 100.0
            )

        else:

            energy_reduction = 0.0

        return ExperimentComparison(

            experiment_id=scenario_id,

            baseline_energy_Wh=baseline_energy,
            adulis_energy_Wh=adulis_energy,
            energy_reduction_percentage=energy_reduction,

            baseline_power_W=self.metric(
                baseline,
                "energy",
                "average_power_W",
            ),

            adulis_power_W=self.metric(
                adulis,
                "energy",
                "average_power_W",
            ),

            baseline_illumination=self.metric(
                baseline,
                "illumination",
                "average_illumination",
            ),

            adulis_illumination=self.metric(
                adulis,
                "illumination",
                "average_illumination",
            ),

            baseline_compliance_percentage=self.metric(
                baseline,
                "illumination",
                "reference_compliance_percentage",
            ),

            adulis_compliance_percentage=self.metric(
                adulis,
                "illumination",
                "reference_compliance_percentage",
            ),

            baseline_illumination_deficit=self.metric(
                baseline,
                "illumination",
                "average_illumination_deficit",
            ),

            adulis_illumination_deficit=self.metric(
                adulis,
                "illumination",
                "average_illumination_deficit",
            ),

            baseline_safety_margin=self.metric(
                baseline,
                "safety",
                "minimum_safety_margin",
            ),

            adulis_safety_margin=self.metric(
                adulis,
                "safety",
                "minimum_safety_margin",
            ),

            baseline_average_intensity=self.metric(
                baseline,
                "control",
                "average_intensity",
            ),

            adulis_average_intensity=self.metric(
                adulis,
                "control",
                "average_intensity",
            ),

            baseline_intensity_variability=self.metric(
                baseline,
                "control",
                "intensity_variability",
            ),

            adulis_intensity_variability=self.metric(
                adulis,
                "control",
                "intensity_variability",
            ),

            baseline_intensity_changes=self.metric(
                baseline,
                "control",
                "intensity_changes",
            ),

            adulis_intensity_changes=self.metric(
                adulis,
                "control",
                "intensity_changes",
            ),
        )

    # --------------------------------------------------
    # Analyze available campaign
    # --------------------------------------------------

    def analyze_campaign(
        self,
        scenario_ids: list[str] | None = None,
    ) -> list[ExperimentComparison]:
        """
        Analyze available scenarios.

        If scenario_ids is None, automatically discovers
        all scenarios having both BL and AD results.
        """

        if scenario_ids is None:

            scenario_ids = (
                self.discover_scenarios()
            )

        comparisons = []

        for scenario_id in scenario_ids:

            if not self.result_exists(
                f"{scenario_id}-BL"
            ):
                continue

            if not self.result_exists(
                f"{scenario_id}-AD"
            ):
                continue

            comparison = self.compare(
                scenario_id
            )

            comparisons.append(
                comparison
            )

        return comparisons

