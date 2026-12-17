# -*- coding: utf-8 -*-
"""
Statistical preparation and analysis of the ADULIS campaign.

This module works with the CampaignMatrix and does not execute
experiments or modify stored JSON results.

Paired differences are calculated as:

    ADULIS - Baseline

for all 40 experimental scenarios.
"""

from dataclasses import dataclass
from statistics import mean, stdev

from analysis.campaign_matrix import (
    CampaignMatrix,
    CampaignMatrixRow,
)


# --------------------------------------------------
# Scenario statistical comparison
# --------------------------------------------------

@dataclass(slots=True)
class ScenarioStatisticalComparison:
    """
    Statistical comparison between Baseline and ADULIS
    for one experimental scenario.
    """

    scenario_id: str
    group: str

    baseline_energy_Wh: float
    adulis_energy_Wh: float
    energy_difference_Wh: float
    energy_reduction_percentage: float

    baseline_average_power_W: float
    adulis_average_power_W: float
    power_difference_W: float

    baseline_average_intensity: float
    adulis_average_intensity: float
    intensity_difference: float

    baseline_illumination_compliance: float
    adulis_illumination_compliance: float
    illumination_compliance_difference: float

    baseline_intensity_changes: float
    adulis_intensity_changes: float
    intensity_changes_difference: float

    baseline_safety_margin: float
    adulis_safety_margin: float
    safety_margin_difference: float

    baseline_critical_visibility_events: float
    adulis_critical_visibility_events: float
    critical_visibility_events_difference: float

    baseline_critical_event_percentage: float
    adulis_critical_event_percentage: float
    critical_event_percentage_difference: float


# --------------------------------------------------
# Campaign statistical analysis
# --------------------------------------------------

class CampaignStatisticalAnalysis:
    """
    Performs statistical preparation and descriptive analysis
    of the complete 40-scenario campaign.
    """

    def __init__(
        self,
        matrix_builder: CampaignMatrix | None = None,
    ):
        if matrix_builder is None:

            self.matrix_builder = (
                CampaignMatrix()
            )

        else:

            self.matrix_builder = (
                matrix_builder
            )

    # --------------------------------------------------
    # Convert matrix row
    # --------------------------------------------------

    @staticmethod
    def _to_comparison(
        row: CampaignMatrixRow,
    ) -> ScenarioStatisticalComparison:
        """
        Convert one campaign matrix row into a statistical
        comparison between Baseline and ADULIS.
        """

        return ScenarioStatisticalComparison(

            scenario_id=(
                row.scenario_id
            ),

            group=(
                row.group
            ),

            baseline_energy_Wh=(
                row.baseline_energy_Wh
            ),

            adulis_energy_Wh=(
                row.adulis_energy_Wh
            ),

            energy_difference_Wh=(
                row.adulis_energy_Wh
                - row.baseline_energy_Wh
            ),

            energy_reduction_percentage=(
                row.energy_reduction_percentage
            ),

            baseline_average_power_W=(
                row.baseline_average_power_W
            ),

            adulis_average_power_W=(
                row.adulis_average_power_W
            ),

            power_difference_W=(
                row.adulis_average_power_W
                - row.baseline_average_power_W
            ),

            baseline_average_intensity=(
                row.baseline_average_intensity
            ),

            adulis_average_intensity=(
                row.adulis_average_intensity
            ),

            intensity_difference=(
                row.adulis_average_intensity
                - row.baseline_average_intensity
            ),

            baseline_illumination_compliance=(
                row.baseline_illumination_compliance
            ),

            adulis_illumination_compliance=(
                row.adulis_illumination_compliance
            ),

            illumination_compliance_difference=(
                row.adulis_illumination_compliance
                - row.baseline_illumination_compliance
            ),

            baseline_intensity_changes=(
                row.baseline_intensity_changes
            ),

            adulis_intensity_changes=(
                row.adulis_intensity_changes
            ),

            intensity_changes_difference=(
                row.adulis_intensity_changes
                - row.baseline_intensity_changes
            ),

            baseline_safety_margin=(
                row.baseline_safety_margin
            ),

            adulis_safety_margin=(
                row.adulis_safety_margin
            ),

            safety_margin_difference=(
                row.adulis_safety_margin
                - row.baseline_safety_margin
            ),

            baseline_critical_visibility_events=(
                row.baseline_critical_visibility_events
            ),

            adulis_critical_visibility_events=(
                row.adulis_critical_visibility_events
            ),

            critical_visibility_events_difference=(
                row.adulis_critical_visibility_events
                - row.baseline_critical_visibility_events
            ),

            baseline_critical_event_percentage=(
                row.baseline_critical_event_percentage
            ),

            adulis_critical_event_percentage=(
                row.adulis_critical_event_percentage
            ),

            critical_event_percentage_difference=(
                row.adulis_critical_event_percentage
                - row.baseline_critical_event_percentage
            ),
        )

    # --------------------------------------------------
    # Build comparisons
    # --------------------------------------------------

    def build_comparisons(
        self,
    ) -> list[ScenarioStatisticalComparison]:
        """
        Build statistical comparisons for all 40 scenarios.
        """

        matrix = (
            self.matrix_builder.build()
        )

        self.matrix_builder.validate(
            matrix
        )

        return [
            self._to_comparison(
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
    ) -> ScenarioStatisticalComparison | None:
        """
        Return the statistical comparison for one scenario.
        """

        comparisons = (
            self.build_comparisons()
        )

        for comparison in comparisons:

            if (
                comparison.scenario_id
                == scenario_id
            ):

                return comparison

        return None

    # --------------------------------------------------
    # Get group
    # --------------------------------------------------

    def get_group(
        self,
        group: str,
    ) -> list[ScenarioStatisticalComparison]:
        """
        Return all statistical comparisons belonging
        to one experimental group.
        """

        comparisons = (
            self.build_comparisons()
        )

        return [
            comparison
            for comparison in comparisons
            if comparison.group == group
        ]

    # --------------------------------------------------
    # Difference collections
    # --------------------------------------------------

    def energy_differences(
        self,
    ) -> list[float]:

        return [
            comparison.energy_difference_Wh
            for comparison
            in self.build_comparisons()
        ]

    def energy_reductions(
        self,
    ) -> list[float]:

        return [
            comparison.energy_reduction_percentage
            for comparison
            in self.build_comparisons()
        ]

    def illumination_compliance_differences(
        self,
    ) -> list[float]:

        return [
            comparison.illumination_compliance_difference
            for comparison
            in self.build_comparisons()
        ]

    def intensity_differences(
        self,
    ) -> list[float]:

        return [
            comparison.intensity_difference
            for comparison
            in self.build_comparisons()
        ]

    def safety_margin_differences(
        self,
    ) -> list[float]:

        return [
            comparison.safety_margin_difference
            for comparison
            in self.build_comparisons()
        ]

    def critical_visibility_event_differences(
        self,
    ) -> list[float]:

        return [
            comparison.critical_visibility_events_difference
            for comparison
            in self.build_comparisons()
        ]

    def critical_event_percentage_differences(
        self,
    ) -> list[float]:

        return [
            comparison.critical_event_percentage_difference
            for comparison
            in self.build_comparisons()
        ]

    # --------------------------------------------------
    # Generic descriptive statistics
    # --------------------------------------------------

    @staticmethod
    def _descriptive_statistics(
        values: list[float],
    ) -> dict[str, float]:
        """
        Calculate basic descriptive statistics.
        """

        if not values:

            return {
                "number_of_scenarios": 0.0,
                "mean": 0.0,
                "minimum": 0.0,
                "maximum": 0.0,
                "standard_deviation": 0.0,
            }

        if len(values) > 1:

            standard_deviation = stdev(
                values
            )

        else:

            standard_deviation = 0.0

        return {
            "number_of_scenarios": float(
                len(
                    values
                )
            ),

            "mean": mean(
                values
            ),

            "minimum": min(
                values
            ),

            "maximum": max(
                values
            ),

            "standard_deviation": (
                standard_deviation
            ),
        }

    # --------------------------------------------------
    # Overall statistics
    # --------------------------------------------------

    def energy_statistics(
        self,
    ) -> dict[str, float]:
        """
        Calculate descriptive statistics for
        energy reduction percentages.
        """

        return (
            self._descriptive_statistics(
                self.energy_reductions()
            )
        )

    def safety_margin_statistics(
        self,
    ) -> dict[str, float]:
        """
        Calculate descriptive statistics for
        ADULIS minus Baseline safety margin.
        """

        return (
            self._descriptive_statistics(
                self.safety_margin_differences()
            )
        )

    def critical_event_statistics(
        self,
    ) -> dict[str, float]:
        """
        Calculate descriptive statistics for
        ADULIS minus Baseline critical events.
        """

        return (
            self._descriptive_statistics(
                self.critical_visibility_event_differences()
            )
        )

    def critical_event_percentage_statistics(
        self,
    ) -> dict[str, float]:
        """
        Calculate descriptive statistics for
        critical event percentage differences.
        """

        return (
            self._descriptive_statistics(
                self.critical_event_percentage_differences()
            )
        )

    # --------------------------------------------------
    # Group energy statistics
    # --------------------------------------------------

    def group_energy_statistics(
        self,
    ) -> dict[str, dict[str, float]]:
        """
        Calculate energy-reduction statistics for every
        experimental group.
        """

        statistics = {}

        for group in (
            self.matrix_builder.group_names()
        ):

            comparisons = (
                self.get_group(
                    group
                )
            )

            reductions = [
                comparison.energy_reduction_percentage
                for comparison
                in comparisons
            ]

            statistics[
                group
            ] = (
                self._descriptive_statistics(
                    reductions
                )
            )

        return statistics

    # --------------------------------------------------
    # Group safety statistics
    # --------------------------------------------------

    def group_safety_statistics(
        self,
    ) -> dict[str, dict[str, dict[str, float]]]:
        """
        Calculate safety statistics for every
        experimental group.
        """

        statistics = {}

        for group in (
            self.matrix_builder.group_names()
        ):

            comparisons = (
                self.get_group(
                    group
                )
            )

            margin_differences = [
                comparison.safety_margin_difference
                for comparison
                in comparisons
            ]

            critical_event_differences = [
                comparison.critical_visibility_events_difference
                for comparison
                in comparisons
            ]

            critical_percentage_differences = [
                comparison.critical_event_percentage_difference
                for comparison
                in comparisons
            ]

            statistics[
                group
            ] = {

                "safety_margin": (
                    self._descriptive_statistics(
                        margin_differences
                    )
                ),

                "critical_events": (
                    self._descriptive_statistics(
                        critical_event_differences
                    )
                ),

                "critical_event_percentage": (
                    self._descriptive_statistics(
                        critical_percentage_differences
                    )
                ),
            }

        return statistics

    # --------------------------------------------------
    # String representation
    # --------------------------------------------------

    def __str__(
        self,
    ) -> str:

        return (
            "CampaignStatisticalAnalysis("
            "scenarios=40)"
        )