# -*- coding: utf-8 -*-
"""
Absolute illumination quality analysis for the ADULIS campaign.

This module evaluates absolute illumination performance for
Baseline and ADULIS across all experimental scenarios.

The purpose is to distinguish between:

    - equal illumination compliance
    - adequate absolute illumination performance
    - illumination degradation under ADULIS

No simulations are executed.
Stored experiment results are not modified.
"""

from dataclasses import dataclass
from statistics import mean

from analysis.campaign_matrix import CampaignMatrix
from experiments.experiment_result_store import (
    ExperimentResultStore,
)


# --------------------------------------------------
# Scenario illumination quality
# --------------------------------------------------

@dataclass(slots=True)
class ScenarioIlluminationQuality:
    """
    Absolute illumination metrics for one scenario.
    """

    scenario_id: str
    group: str

    baseline_compliance: float
    adulis_compliance: float
    compliance_difference: float

    baseline_average_illumination: float
    adulis_average_illumination: float
    average_illumination_difference: float

    baseline_minimum_illumination: float
    adulis_minimum_illumination: float

    baseline_maximum_illumination: float
    adulis_maximum_illumination: float

    baseline_reference_minimum: float
    adulis_reference_minimum: float

    baseline_average_deficit: float
    adulis_average_deficit: float

    baseline_below_threshold_events: float
    adulis_below_threshold_events: float

    energy_reduction_percentage: float

    baseline_safety_margin: float
    adulis_safety_margin: float
    safety_difference: float


# --------------------------------------------------
# Group illumination quality
# --------------------------------------------------

@dataclass(slots=True)
class GroupIlluminationQuality:
    """
    Average illumination performance for one
    experimental group.
    """

    group: str
    number_of_scenarios: int

    mean_baseline_compliance: float
    mean_adulis_compliance: float
    mean_compliance_difference: float

    mean_baseline_illumination: float
    mean_adulis_illumination: float

    mean_energy_reduction_percentage: float


# --------------------------------------------------
# Campaign illumination quality analysis
# --------------------------------------------------

class CampaignIlluminationQualityAnalysis:
    """
    Evaluates absolute illumination quality for
    Baseline and ADULIS.
    """

    def __init__(
        self,
        matrix_builder: CampaignMatrix | None = None,
        result_store: ExperimentResultStore | None = None,
    ):
        if matrix_builder is None:

            self.matrix_builder = (
                CampaignMatrix()
            )

        else:

            self.matrix_builder = (
                matrix_builder
            )

        if result_store is None:

            self.result_store = (
                ExperimentResultStore()
            )

        else:

            self.result_store = (
                result_store
            )

    # --------------------------------------------------
    # Load stored experiment
    # --------------------------------------------------

    def _load_result(
        self,
        experiment_id: str,
    ):
        """
        Load one stored experiment result.
        """

        return self.result_store.load(
            experiment_id
        )

    # --------------------------------------------------
    # Get illumination metric
    # --------------------------------------------------

    @staticmethod
    def _metric(
        result,
        key: str,
    ) -> float:
        """
        Retrieve one illumination metric from a stored
        experiment result.

        ExperimentResultStore.load() currently returns
        the JSON representation as a dictionary.

        Compatibility with ExperimentResult objects is
        also preserved.
        """

        # --------------------------------------------------
        # Stored JSON dictionary
        # --------------------------------------------------

        if isinstance(
            result,
            dict,
        ):

            experiment_id = result.get(
                "experiment_id",
                "unknown",
            )

            metrics = result.get(
                "metrics",
                {},
            )

            illumination = metrics.get(
                "illumination",
                {},
            )

            if key not in illumination:

                raise KeyError(
                    f"Illumination metric '{key}' "
                    f"not found in experiment "
                    f"{experiment_id}. "
                    f"Available metrics: "
                    f"{list(illumination.keys())}"
                )

            return float(
                illumination[key]
            )

        # --------------------------------------------------
        # ExperimentResult object
        # --------------------------------------------------

        if hasattr(
            result,
            "metrics",
        ):

            illumination = (
                result.metrics.illumination
            )

            if key not in illumination:

                experiment_id = getattr(
                    result,
                    "experiment_id",
                    "unknown",
                )

                raise KeyError(
                    f"Illumination metric '{key}' "
                    f"not found in experiment "
                    f"{experiment_id}. "
                    f"Available metrics: "
                    f"{list(illumination.keys())}"
                )

            return float(
                illumination[key]
            )

        # --------------------------------------------------
        # Unsupported structure
        # --------------------------------------------------

        raise TypeError(
            "Unsupported experiment result structure. "
            f"Received type: {type(result).__name__}"
        )

    # --------------------------------------------------
    # Build one scenario
    # --------------------------------------------------

    def _build_scenario(
        self,
        row,
    ) -> ScenarioIlluminationQuality:

        baseline_id = (
            f"{row.scenario_id}-BL"
        )

        adulis_id = (
            f"{row.scenario_id}-AD"
        )

        baseline = (
            self._load_result(
                baseline_id
            )
        )

        adulis = (
            self._load_result(
                adulis_id
            )
        )

        # --------------------------------------------------
        # Compliance
        # --------------------------------------------------

        baseline_compliance = (
            self._metric(
                baseline,
                "reference_compliance_percentage",
            )
        )

        adulis_compliance = (
            self._metric(
                adulis,
                "reference_compliance_percentage",
            )
        )

        # --------------------------------------------------
        # Average illumination
        # --------------------------------------------------

        baseline_average = (
            self._metric(
                baseline,
                "average_illumination",
            )
        )

        adulis_average = (
            self._metric(
                adulis,
                "average_illumination",
            )
        )

        # --------------------------------------------------
        # Build result
        # --------------------------------------------------

        return ScenarioIlluminationQuality(

            scenario_id=(
                row.scenario_id
            ),

            group=(
                row.group
            ),

            baseline_compliance=(
                baseline_compliance
            ),

            adulis_compliance=(
                adulis_compliance
            ),

            compliance_difference=(
                adulis_compliance
                - baseline_compliance
            ),

            baseline_average_illumination=(
                baseline_average
            ),

            adulis_average_illumination=(
                adulis_average
            ),

            average_illumination_difference=(
                adulis_average
                - baseline_average
            ),

            baseline_minimum_illumination=(
                self._metric(
                    baseline,
                    "minimum_illumination",
                )
            ),

            adulis_minimum_illumination=(
                self._metric(
                    adulis,
                    "minimum_illumination",
                )
            ),

            baseline_maximum_illumination=(
                self._metric(
                    baseline,
                    "maximum_illumination",
                )
            ),

            adulis_maximum_illumination=(
                self._metric(
                    adulis,
                    "maximum_illumination",
                )
            ),

            baseline_reference_minimum=(
                self._metric(
                    baseline,
                    "reference_minimum_illumination",
                )
            ),

            adulis_reference_minimum=(
                self._metric(
                    adulis,
                    "reference_minimum_illumination",
                )
            ),

            baseline_average_deficit=(
                self._metric(
                    baseline,
                    "average_illumination_deficit",
                )
            ),

            adulis_average_deficit=(
                self._metric(
                    adulis,
                    "average_illumination_deficit",
                )
            ),

            baseline_below_threshold_events=(
                self._metric(
                    baseline,
                    "reference_below_threshold_events",
                )
            ),

            adulis_below_threshold_events=(
                self._metric(
                    adulis,
                    "reference_below_threshold_events",
                )
            ),

            energy_reduction_percentage=(
                row.energy_reduction_percentage
            ),

            baseline_safety_margin=(
                row.baseline_safety_margin
            ),

            adulis_safety_margin=(
                row.adulis_safety_margin
            ),

            safety_difference=(
                row.adulis_safety_margin
                - row.baseline_safety_margin
            ),
        )

    # --------------------------------------------------
    # Build campaign
    # --------------------------------------------------

    def build(
        self,
    ) -> list[ScenarioIlluminationQuality]:

        matrix = (
            self.matrix_builder.build()
        )

        self.matrix_builder.validate(
            matrix
        )

        return [
            self._build_scenario(
                row
            )
            for row in matrix
        ]

    # --------------------------------------------------
    # Get scenario
    # --------------------------------------------------

    def get_scenario(
        self,
        scenario_id: str,
    ) -> ScenarioIlluminationQuality | None:

        for scenario in self.build():

            if (
                scenario.scenario_id
                == scenario_id
            ):

                return scenario

        return None

    # --------------------------------------------------
    # Get group
    # --------------------------------------------------

    def get_group(
        self,
        group: str,
    ) -> list[ScenarioIlluminationQuality]:

        return [
            scenario
            for scenario in self.build()
            if scenario.group == group
        ]

    # --------------------------------------------------
    # Equal compliance scenarios
    # --------------------------------------------------

    def equal_compliance_scenarios(
        self,
        tolerance: float = 1e-9,
    ) -> list[ScenarioIlluminationQuality]:

        return [
            scenario
            for scenario in self.build()
            if abs(
                scenario.compliance_difference
            ) <= tolerance
        ]

    # --------------------------------------------------
    # Improved compliance scenarios
    # --------------------------------------------------

    def improved_compliance_scenarios(
        self,
        tolerance: float = 1e-9,
    ) -> list[ScenarioIlluminationQuality]:

        return [
            scenario
            for scenario in self.build()
            if (
                scenario.compliance_difference
                > tolerance
            )
        ]

    # --------------------------------------------------
    # Reduced compliance scenarios
    # --------------------------------------------------

    def reduced_compliance_scenarios(
        self,
        tolerance: float = 1e-9,
    ) -> list[ScenarioIlluminationQuality]:

        return [
            scenario
            for scenario in self.build()
            if (
                scenario.compliance_difference
                < -tolerance
            )
        ]

    # --------------------------------------------------
    # Group summary
    # --------------------------------------------------

    def summarize_group(
        self,
        group: str,
    ) -> GroupIlluminationQuality:

        scenarios = (
            self.get_group(
                group
            )
        )

        if not scenarios:

            raise ValueError(
                f"No scenarios found for group: "
                f"{group}"
            )

        return GroupIlluminationQuality(

            group=(
                group
            ),

            number_of_scenarios=(
                len(scenarios)
            ),

            mean_baseline_compliance=mean(
                scenario.baseline_compliance
                for scenario in scenarios
            ),

            mean_adulis_compliance=mean(
                scenario.adulis_compliance
                for scenario in scenarios
            ),

            mean_compliance_difference=mean(
                scenario.compliance_difference
                for scenario in scenarios
            ),

            mean_baseline_illumination=mean(
                scenario.baseline_average_illumination
                for scenario in scenarios
            ),

            mean_adulis_illumination=mean(
                scenario.adulis_average_illumination
                for scenario in scenarios
            ),

            mean_energy_reduction_percentage=mean(
                scenario.energy_reduction_percentage
                for scenario in scenarios
            ),
        )

    # --------------------------------------------------
    # Group summaries
    # --------------------------------------------------

    def summarize_groups(
        self,
    ) -> list[GroupIlluminationQuality]:

        return [
            self.summarize_group(
                group
            )
            for group
            in self.matrix_builder.group_names()
        ]

    # --------------------------------------------------
    # Validation
    # --------------------------------------------------

    @staticmethod
    def validate(
        scenarios: list[ScenarioIlluminationQuality],
    ) -> None:

        if len(scenarios) != 40:

            raise ValueError(
                "Illumination quality analysis "
                "must contain exactly 40 scenarios."
            )

        expected_ids = [
            f"E{i:02d}"
            for i in range(1, 41)
        ]

        actual_ids = [
            scenario.scenario_id
            for scenario in scenarios
        ]

        if actual_ids != expected_ids:

            raise ValueError(
                "Scenario IDs must be exactly "
                "E01 through E40."
            )

        for scenario in scenarios:

            if not (
                0.0
                <= scenario.baseline_compliance
                <= 100.0
            ):

                raise ValueError(
                    f"{scenario.scenario_id}: "
                    "invalid Baseline compliance."
                )

            if not (
                0.0
                <= scenario.adulis_compliance
                <= 100.0
            ):

                raise ValueError(
                    f"{scenario.scenario_id}: "
                    "invalid ADULIS compliance."
                )

            if (
                scenario.baseline_reference_minimum
                < 0.0
            ):

                raise ValueError(
                    f"{scenario.scenario_id}: "
                    "invalid Baseline reference minimum."
                )

            if (
                scenario.adulis_reference_minimum
                < 0.0
            ):

                raise ValueError(
                    f"{scenario.scenario_id}: "
                    "invalid ADULIS reference minimum."
                )

    # --------------------------------------------------
    # String representation
    # --------------------------------------------------

    def __str__(
        self,
    ) -> str:

        return (
            "CampaignIlluminationQualityAnalysis("
            "scenarios=40)"
        )