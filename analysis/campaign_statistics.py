# -*- coding: utf-8 -*-
"""
Statistical analysis of the ADULIS experimental campaign.

Uses the campaign matrix as input and calculates descriptive
statistics for the five experimental groups.

The module does not execute experiments and does not modify
stored JSON results.
"""

from dataclasses import dataclass
from statistics import mean, stdev

from analysis.campaign_matrix import (
    CampaignMatrix,
    CampaignMatrixRow,
)


# --------------------------------------------------
# Group statistics
# --------------------------------------------------

@dataclass(slots=True)
class GroupStatistics:
    """
    Descriptive statistics for one experimental group.
    """

    group: str
    number_of_scenarios: int

    mean_energy_reduction: float
    minimum_energy_reduction: float
    maximum_energy_reduction: float
    standard_deviation_energy_reduction: float

    mean_baseline_compliance: float
    mean_adulis_compliance: float
    mean_compliance_difference: float

    mean_baseline_intensity: float
    mean_adulis_intensity: float
    mean_intensity_difference: float

    mean_baseline_intensity_changes: float
    mean_adulis_intensity_changes: float


# --------------------------------------------------
# Campaign statistics
# --------------------------------------------------

class CampaignStatistics:
    """
    Calculates descriptive statistics for the complete
    ADULIS experimental campaign.
    """

    def __init__(
        self,
        matrix_builder: CampaignMatrix | None = None,
    ):
        if matrix_builder is None:
            self.matrix_builder = CampaignMatrix()
        else:
            self.matrix_builder = matrix_builder

    # --------------------------------------------------
    # Calculate group statistics
    # --------------------------------------------------

    @staticmethod
    def _calculate_group_statistics(
        group: str,
        rows: list[CampaignMatrixRow],
    ) -> GroupStatistics:
        """
        Calculate descriptive statistics for one group.
        """

        if not rows:
            raise ValueError(
                f"No scenarios found for group: {group}"
            )

        energy_reductions = [
            row.energy_reduction_percentage
            for row in rows
        ]

        baseline_compliance = [
            row.baseline_illumination_compliance
            for row in rows
        ]

        adulis_compliance = [
            row.adulis_illumination_compliance
            for row in rows
        ]

        compliance_difference = [
            row.adulis_illumination_compliance
            - row.baseline_illumination_compliance
            for row in rows
        ]

        baseline_intensity = [
            row.baseline_average_intensity
            for row in rows
        ]

        adulis_intensity = [
            row.adulis_average_intensity
            for row in rows
        ]

        intensity_difference = [
            row.adulis_average_intensity
            - row.baseline_average_intensity
            for row in rows
        ]

        baseline_changes = [
            row.baseline_intensity_changes
            for row in rows
        ]

        adulis_changes = [
            row.adulis_intensity_changes
            for row in rows
        ]

        if len(energy_reductions) > 1:
            energy_std = stdev(
                energy_reductions
            )
        else:
            energy_std = 0.0

        return GroupStatistics(
            group=group,
            number_of_scenarios=len(rows),

            mean_energy_reduction=mean(
                energy_reductions
            ),

            minimum_energy_reduction=min(
                energy_reductions
            ),

            maximum_energy_reduction=max(
                energy_reductions
            ),

            standard_deviation_energy_reduction=(
                energy_std
            ),

            mean_baseline_compliance=mean(
                baseline_compliance
            ),

            mean_adulis_compliance=mean(
                adulis_compliance
            ),

            mean_compliance_difference=mean(
                compliance_difference
            ),

            mean_baseline_intensity=mean(
                baseline_intensity
            ),

            mean_adulis_intensity=mean(
                adulis_intensity
            ),

            mean_intensity_difference=mean(
                intensity_difference
            ),

            mean_baseline_intensity_changes=mean(
                baseline_changes
            ),

            mean_adulis_intensity_changes=mean(
                adulis_changes
            ),
        )

    # --------------------------------------------------
    # Analyze complete campaign
    # --------------------------------------------------

    def analyze(
        self,
    ) -> list[GroupStatistics]:
        """
        Calculate statistics for all five experimental groups.
        """

        matrix = (
            self.matrix_builder.build()
        )

        self.matrix_builder.validate(
            matrix
        )

        statistics = []

        for group in (
            self.matrix_builder.group_names()
        ):

            rows = [
                row
                for row in matrix
                if row.group == group
            ]

            group_statistics = (
                self._calculate_group_statistics(
                    group,
                    rows,
                )
            )

            statistics.append(
                group_statistics
            )

        return statistics

    # --------------------------------------------------
    # Get one group
    # --------------------------------------------------

    def get_group(
        self,
        group: str,
    ) -> GroupStatistics | None:
        """
        Return statistics for one experimental group.
        """

        statistics = self.analyze()

        for result in statistics:

            if result.group == group:

                return result

        return None

    # --------------------------------------------------
    # Overall energy statistics
    # --------------------------------------------------

    def overall_energy_statistics(
        self,
    ) -> dict[str, float]:
        """
        Calculate descriptive statistics for energy reduction
        across all 40 scenarios.
        """

        matrix = (
            self.matrix_builder.build()
        )

        self.matrix_builder.validate(
            matrix
        )

        reductions = [
            row.energy_reduction_percentage
            for row in matrix
        ]

        if not reductions:
            return {
                "mean": 0.0,
                "minimum": 0.0,
                "maximum": 0.0,
                "standard_deviation": 0.0,
            }

        if len(reductions) > 1:
            standard_deviation = stdev(
                reductions
            )
        else:
            standard_deviation = 0.0

        return {
            "mean": mean(
                reductions
            ),

            "minimum": min(
                reductions
            ),

            "maximum": max(
                reductions
            ),

            "standard_deviation": (
                standard_deviation
            ),
        }

    # --------------------------------------------------
    # String representation
    # --------------------------------------------------

    def __str__(self) -> str:
        return (
            "CampaignStatistics("
            "groups=5, "
            "scenarios=40)"
        )