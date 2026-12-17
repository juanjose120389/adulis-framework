# -*- coding: utf-8 -*-
"""
Created on Wed Sep  9 10:19:29 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Environmental factor analysis for the ADULIS campaign.

This module analyzes scenarios E25-E32, which represent
the environmental-condition experimental group.

The analysis verifies whether:

    1. environment_visibility_factor reaches the simulation.
    2. effective visibility changes as expected.
    3. safety metrics respond to visibility changes.
    4. Baseline and ADULIS have the same environmental
       visibility within each scenario.
    5. energy and illumination remain independent of the
       environmental visibility factor under the current
       simulation model.

No simulations are executed.
Stored experiment results are not modified.
"""

from dataclasses import dataclass
from statistics import mean

from experiments.experiment_result_store import (
    ExperimentResultStore,
)


# --------------------------------------------------
# Environmental scenario result
# --------------------------------------------------

@dataclass(slots=True)
class EnvironmentScenarioResult:
    """
    Environmental analysis for one scenario.
    """

    scenario_id: str

    environment_name: str
    visibility_factor: float

    expected_visibility: float

    baseline_mean_visibility: float
    adulis_mean_visibility: float

    baseline_minimum_visibility: float
    adulis_minimum_visibility: float

    baseline_average_safety_margin: float
    adulis_average_safety_margin: float

    baseline_minimum_safety_margin: float
    adulis_minimum_safety_margin: float

    baseline_critical_events: float
    adulis_critical_events: float

    baseline_energy_Wh: float
    adulis_energy_Wh: float
    energy_reduction_percentage: float

    baseline_average_illumination: float
    adulis_average_illumination: float

    baseline_compliance: float
    adulis_compliance: float

    @property
    def visibility_difference(self) -> float:
        """
        ADULIS - Baseline visibility.
        """

        return (
            self.adulis_mean_visibility
            - self.baseline_mean_visibility
        )

    @property
    def safety_difference(self) -> float:
        """
        ADULIS - Baseline average safety margin.
        """

        return (
            self.adulis_average_safety_margin
            - self.baseline_average_safety_margin
        )


# --------------------------------------------------
# Environmental campaign analysis
# --------------------------------------------------

class CampaignEnvironmentAnalysis:
    """
    Analyze environmental scenarios E25-E32.
    """

    FIRST_SCENARIO = 25
    LAST_SCENARIO = 32

    BASE_VISIBILITY_RANGE = 100.0

    def __init__(
        self,
        result_store: ExperimentResultStore | None = None,
    ):

        if result_store is None:

            self.result_store = (
                ExperimentResultStore()
            )

        else:

            self.result_store = (
                result_store
            )

    # --------------------------------------------------
    # Load result
    # --------------------------------------------------

    def _load_result(
        self,
        experiment_id: str,
    ) -> dict:
        """
        Load one stored JSON experiment result.
        """

        result = self.result_store.load(
            experiment_id
        )

        if not isinstance(
            result,
            dict,
        ):

            raise TypeError(
                f"ExperimentResultStore.load() "
                f"must return a dictionary. "
                f"Received: {type(result).__name__}"
            )

        return result

    # --------------------------------------------------
    # Get configuration
    # --------------------------------------------------

    @staticmethod
    def _config(
        result: dict,
    ) -> dict:
        """
        Retrieve experiment configuration.
        """

        config = result.get(
            "config",
            None,
        )

        if config is None:

            raise KeyError(
                "Stored experiment does not contain "
                "a 'config' section."
            )

        if not isinstance(
            config,
            dict,
        ):

            raise TypeError(
                "Stored experiment 'config' must "
                "be a dictionary."
            )

        return config

    # --------------------------------------------------
    # Get metrics section
    # --------------------------------------------------

    @staticmethod
    def _metrics(
        result: dict,
        category: str,
    ) -> dict:
        """
        Retrieve one metric category.
        """

        metrics = result.get(
            "metrics",
            {},
        )

        category_metrics = metrics.get(
            category,
            None,
        )

        if category_metrics is None:

            raise KeyError(
                f"Metric category '{category}' "
                f"not found. Available categories: "
                f"{list(metrics.keys())}"
            )

        return category_metrics

    # --------------------------------------------------
    # Get metric value
    # --------------------------------------------------

    @classmethod
    def _metric(
        cls,
        result: dict,
        category: str,
        key: str,
    ) -> float:
        """
        Retrieve one metric value.
        """

        category_metrics = cls._metrics(
            result,
            category,
        )

        if key not in category_metrics:

            raise KeyError(
                f"Metric '{key}' not found in "
                f"category '{category}'. "
                f"Available metrics: "
                f"{list(category_metrics.keys())}"
            )

        return float(
            category_metrics[key]
        )

    # --------------------------------------------------
    # Get history
    # --------------------------------------------------

    @staticmethod
    def _history(
        result: dict,
    ) -> dict:
        """
        Retrieve simulation history.
        """

        history = result.get(
            "history",
            None,
        )

        if history is None:

            raise KeyError(
                "Stored experiment does not contain "
                "a 'history' section."
            )

        if not isinstance(
            history,
            dict,
        ):

            raise TypeError(
                "Stored experiment 'history' must "
                "be a dictionary."
            )

        return history

    # --------------------------------------------------
    # Visibility history
    # --------------------------------------------------

    @classmethod
    def _visibility_history(
        cls,
        result: dict,
    ) -> list[float]:
        """
        Retrieve stored visibility history.
        """

        history = cls._history(
            result
        )

        if "visibility_history" not in history:

            raise KeyError(
                "visibility_history not found. "
                f"Available history fields: "
                f"{list(history.keys())}"
            )

        values = history[
            "visibility_history"
        ]

        return [
            float(value)
            for value in values
        ]

    # --------------------------------------------------
    # Environment configuration
    # --------------------------------------------------

    @classmethod
    def _environment_configuration(
        cls,
        result: dict,
    ) -> tuple[str, float]:
        """
        Retrieve environment name and visibility factor.
        """

        config = cls._config(
            result
        )

        required_fields = [
            "environment_name",
            "environment_visibility_factor",
        ]

        missing = [
            field
            for field in required_fields
            if field not in config
        ]

        if missing:

            raise KeyError(
                "Missing environment configuration "
                f"fields: {missing}. "
                f"Available config fields: "
                f"{list(config.keys())}"
            )

        environment_name = str(
            config[
                "environment_name"
            ]
        )

        visibility_factor = float(
            config[
                "environment_visibility_factor"
            ]
        )

        return (
            environment_name,
            visibility_factor,
        )

    # --------------------------------------------------
    # Build one scenario
    # --------------------------------------------------

    def _build_scenario(
        self,
        scenario_id: str,
    ) -> EnvironmentScenarioResult:
        """
        Analyze one environmental scenario.
        """

        baseline_id = (
            f"{scenario_id}-BL"
        )

        adulis_id = (
            f"{scenario_id}-AD"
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
        # Environment configuration
        # --------------------------------------------------

        (
            baseline_environment_name,
            baseline_visibility_factor,
        ) = self._environment_configuration(
            baseline
        )

        (
            adulis_environment_name,
            adulis_visibility_factor,
        ) = self._environment_configuration(
            adulis
        )

        # --------------------------------------------------
        # Baseline and ADULIS must use same environment
        # --------------------------------------------------

        if (
            baseline_environment_name
            != adulis_environment_name
        ):

            raise ValueError(
                f"{scenario_id}: Baseline and ADULIS "
                "use different environment names."
            )

        if abs(
            baseline_visibility_factor
            - adulis_visibility_factor
        ) > 1e-12:

            raise ValueError(
                f"{scenario_id}: Baseline and ADULIS "
                "use different visibility factors."
            )

        environment_name = (
            baseline_environment_name
        )

        visibility_factor = (
            baseline_visibility_factor
        )

        # --------------------------------------------------
        # Visibility
        # --------------------------------------------------

        baseline_visibility = (
            self._visibility_history(
                baseline
            )
        )

        adulis_visibility = (
            self._visibility_history(
                adulis
            )
        )

        if not baseline_visibility:

            raise ValueError(
                f"{baseline_id}: empty "
                "visibility history."
            )

        if not adulis_visibility:

            raise ValueError(
                f"{adulis_id}: empty "
                "visibility history."
            )

        expected_visibility = (
            self.BASE_VISIBILITY_RANGE
            * visibility_factor
        )

        # --------------------------------------------------
        # Energy
        # --------------------------------------------------

        baseline_energy = (
            self._metric(
                baseline,
                "energy",
                "total_energy_Wh",
            )
        )

        adulis_energy = (
            self._metric(
                adulis,
                "energy",
                "total_energy_Wh",
            )
        )

        if baseline_energy > 0.0:

            energy_reduction = (
                (
                    baseline_energy
                    - adulis_energy
                )
                / baseline_energy
                * 100.0
            )

        else:

            energy_reduction = 0.0

        # --------------------------------------------------
        # Build result
        # --------------------------------------------------

        return EnvironmentScenarioResult(

            scenario_id=(
                scenario_id
            ),

            environment_name=(
                environment_name
            ),

            visibility_factor=(
                visibility_factor
            ),

            expected_visibility=(
                expected_visibility
            ),

            baseline_mean_visibility=mean(
                baseline_visibility
            ),

            adulis_mean_visibility=mean(
                adulis_visibility
            ),

            baseline_minimum_visibility=min(
                baseline_visibility
            ),

            adulis_minimum_visibility=min(
                adulis_visibility
            ),

            baseline_average_safety_margin=(
                self._metric(
                    baseline,
                    "safety",
                    "average_safety_margin",
                )
            ),

            adulis_average_safety_margin=(
                self._metric(
                    adulis,
                    "safety",
                    "average_safety_margin",
                )
            ),

            baseline_minimum_safety_margin=(
                self._metric(
                    baseline,
                    "safety",
                    "minimum_safety_margin",
                )
            ),

            adulis_minimum_safety_margin=(
                self._metric(
                    adulis,
                    "safety",
                    "minimum_safety_margin",
                )
            ),

            baseline_critical_events=(
                self._metric(
                    baseline,
                    "safety",
                    "critical_visibility_events",
                )
            ),

            adulis_critical_events=(
                self._metric(
                    adulis,
                    "safety",
                    "critical_visibility_events",
                )
            ),

            baseline_energy_Wh=(
                baseline_energy
            ),

            adulis_energy_Wh=(
                adulis_energy
            ),

            energy_reduction_percentage=(
                energy_reduction
            ),

            baseline_average_illumination=(
                self._metric(
                    baseline,
                    "illumination",
                    "average_illumination",
                )
            ),

            adulis_average_illumination=(
                self._metric(
                    adulis,
                    "illumination",
                    "average_illumination",
                )
            ),

            baseline_compliance=(
                self._metric(
                    baseline,
                    "illumination",
                    "reference_compliance_percentage",
                )
            ),

            adulis_compliance=(
                self._metric(
                    adulis,
                    "illumination",
                    "reference_compliance_percentage",
                )
            ),
        )

    # --------------------------------------------------
    # Build E25-E32
    # --------------------------------------------------

    def build(
        self,
    ) -> list[EnvironmentScenarioResult]:
        """
        Build the complete environmental analysis.
        """

        return [
            self._build_scenario(
                f"E{number:02d}"
            )
            for number in range(
                self.FIRST_SCENARIO,
                self.LAST_SCENARIO + 1,
            )
        ]

    # --------------------------------------------------
    # Get one scenario
    # --------------------------------------------------

    def get_scenario(
        self,
        scenario_id: str,
    ) -> EnvironmentScenarioResult | None:
        """
        Retrieve one environmental scenario.
        """

        for scenario in self.build():

            if (
                scenario.scenario_id
                == scenario_id
            ):

                return scenario

        return None

    # --------------------------------------------------
    # Validate environmental model
    # --------------------------------------------------

    def validate(
        self,
        scenarios: list[EnvironmentScenarioResult],
        tolerance: float = 1e-9,
    ) -> None:
        """
        Validate the environmental experiment group.
        """

        if len(scenarios) != 8:

            raise ValueError(
                "Environmental analysis must contain "
                "exactly 8 scenarios."
            )

        expected_ids = [
            f"E{number:02d}"
            for number in range(
                self.FIRST_SCENARIO,
                self.LAST_SCENARIO + 1,
            )
        ]

        actual_ids = [
            scenario.scenario_id
            for scenario in scenarios
        ]

        if actual_ids != expected_ids:

            raise ValueError(
                "Environmental scenario IDs must "
                "be exactly E25-E32."
            )

        for scenario in scenarios:

            # Visibility factor validation

            if not (
                0.0
                < scenario.visibility_factor
                <= 1.0
            ):

                raise ValueError(
                    f"{scenario.scenario_id}: "
                    "invalid visibility factor."
                )

            # VisibilityModel expected value

            if abs(
                scenario.baseline_mean_visibility
                - scenario.expected_visibility
            ) > tolerance:

                raise ValueError(
                    f"{scenario.scenario_id}: "
                    "Baseline visibility does not "
                    "match VisibilityModel expectation."
                )

            if abs(
                scenario.adulis_mean_visibility
                - scenario.expected_visibility
            ) > tolerance:

                raise ValueError(
                    f"{scenario.scenario_id}: "
                    "ADULIS visibility does not "
                    "match VisibilityModel expectation."
                )

            # Controller must not affect environmental
            # visibility under the current model.

            if abs(
                scenario.visibility_difference
            ) > tolerance:

                raise ValueError(
                    f"{scenario.scenario_id}: "
                    "Baseline and ADULIS visibility "
                    "should be identical under the "
                    "current model."
                )

            # Safety is based only on visibility and
            # user speed, therefore BL and AD should
            # have equal safety values.

            if abs(
                scenario.safety_difference
            ) > tolerance:

                raise ValueError(
                    f"{scenario.scenario_id}: "
                    "Baseline and ADULIS safety "
                    "should be identical under the "
                    "current safety model."
                )

    # --------------------------------------------------
    # Environment sensitivity
    # --------------------------------------------------

    @staticmethod
    def visibility_changes(
        scenarios: list[EnvironmentScenarioResult],
        tolerance: float = 1e-9,
    ) -> bool:
        """
        Determine whether visibility varies across
        environmental scenarios.
        """

        values = [
            scenario.baseline_mean_visibility
            for scenario in scenarios
        ]

        return (
            max(values)
            - min(values)
            > tolerance
        )

    # --------------------------------------------------
    # Safety sensitivity
    # --------------------------------------------------

    @staticmethod
    def safety_changes(
        scenarios: list[EnvironmentScenarioResult],
        tolerance: float = 1e-9,
    ) -> bool:
        """
        Determine whether safety margin varies across
        environmental scenarios.
        """

        values = [
            scenario.baseline_average_safety_margin
            for scenario in scenarios
        ]

        return (
            max(values)
            - min(values)
            > tolerance
        )