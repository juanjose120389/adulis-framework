# -*- coding: utf-8 -*-
"""
Created on Wed Sep  9 09:41:33 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Energy-illumination trade-off analysis for ADULIS.

This module evaluates the relationship between:

    - energy reduction
    - illumination compliance change
    - safety margin change

for each experimental scenario and experimental group.

It does not execute simulations.
It does not modify stored results.
"""

from dataclasses import dataclass
from statistics import mean

from analysis.campaign_matrix import (
    CampaignMatrix,
    CampaignMatrixRow,
)


# --------------------------------------------------
# Scenario trade-off result
# --------------------------------------------------

@dataclass(slots=True)
class ScenarioTradeoff:
    """
    Energy-illumination trade-off for one scenario.
    """

    scenario_id: str
    group: str

    energy_reduction_percentage: float

    baseline_illumination_compliance: float
    adulis_illumination_compliance: float
    illumination_difference: float

    baseline_safety_margin: float
    adulis_safety_margin: float
    safety_difference: float

    energy_gain_per_illumination_loss: float | None


# --------------------------------------------------
# Group trade-off result
# --------------------------------------------------

@dataclass(slots=True)
class GroupTradeoff:
    """
    Aggregated trade-off statistics for one
    experimental group.
    """

    group: str
    number_of_scenarios: int

    mean_energy_reduction_percentage: float

    mean_illumination_difference: float
    mean_illumination_loss: float

    mean_safety_difference: float

    mean_energy_gain_per_illumination_loss: float | None


# --------------------------------------------------
# Campaign trade-off analysis
# --------------------------------------------------

class CampaignTradeoffAnalysis:
    """
    Evaluates the trade-off between energy reduction
    and illumination performance.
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
    # Scenario conversion
    # --------------------------------------------------

    @staticmethod
    def _to_tradeoff(
        row: CampaignMatrixRow,
    ) -> ScenarioTradeoff:

        illumination_difference = (
            row.adulis_illumination_compliance
            - row.baseline_illumination_compliance
        )

        safety_difference = (
            row.adulis_safety_margin
            - row.baseline_safety_margin
        )

        # --------------------------------------------------
        # Illumination loss
        #
        # Positive value means ADULIS has lower
        # illumination compliance than Baseline.
        # --------------------------------------------------

        illumination_loss = max(
            0.0,
            -illumination_difference,
        )

        # --------------------------------------------------
        # Trade-off ratio
        #
        # Percentage points of energy reduction obtained
        # per percentage point of illumination compliance
        # lost.
        # --------------------------------------------------

        if illumination_loss > 0.0:

            energy_gain_per_illumination_loss = (
                row.energy_reduction_percentage
                / illumination_loss
            )

        else:

            energy_gain_per_illumination_loss = None

        return ScenarioTradeoff(

            scenario_id=row.scenario_id,
            group=row.group,

            energy_reduction_percentage=(
                row.energy_reduction_percentage
            ),

            baseline_illumination_compliance=(
                row.baseline_illumination_compliance
            ),

            adulis_illumination_compliance=(
                row.adulis_illumination_compliance
            ),

            illumination_difference=(
                illumination_difference
            ),

            baseline_safety_margin=(
                row.baseline_safety_margin
            ),

            adulis_safety_margin=(
                row.adulis_safety_margin
            ),

            safety_difference=(
                safety_difference
            ),

            energy_gain_per_illumination_loss=(
                energy_gain_per_illumination_loss
            ),
        )

    # --------------------------------------------------
    # Build scenario trade-offs
    # --------------------------------------------------

    def build(
        self,
    ) -> list[ScenarioTradeoff]:

        matrix = (
            self.matrix_builder.build()
        )

        self.matrix_builder.validate(
            matrix
        )

        return [
            self._to_tradeoff(row)
            for row in matrix
        ]

    # --------------------------------------------------
    # Get scenario
    # --------------------------------------------------

    def get_scenario(
        self,
        scenario_id: str,
    ) -> ScenarioTradeoff | None:

        for result in self.build():

            if result.scenario_id == scenario_id:

                return result

        return None

    # --------------------------------------------------
    # Get group scenarios
    # --------------------------------------------------

    def get_group(
        self,
        group: str,
    ) -> list[ScenarioTradeoff]:

        return [
            result
            for result in self.build()
            if result.group == group
        ]

    # --------------------------------------------------
    # Group analysis
    # --------------------------------------------------

    def analyze_group(
        self,
        group: str,
    ) -> GroupTradeoff:

        scenarios = self.get_group(
            group
        )

        if not scenarios:

            raise ValueError(
                f"No scenarios found for group: {group}"
            )

        energy_reductions = [
            scenario.energy_reduction_percentage
            for scenario in scenarios
        ]

        illumination_differences = [
            scenario.illumination_difference
            for scenario in scenarios
        ]

        illumination_losses = [
            max(
                0.0,
                -scenario.illumination_difference,
            )
            for scenario in scenarios
        ]

        safety_differences = [
            scenario.safety_difference
            for scenario in scenarios
        ]

        valid_ratios = [
            scenario.energy_gain_per_illumination_loss
            for scenario in scenarios
            if scenario.energy_gain_per_illumination_loss
            is not None
        ]

        if valid_ratios:

            mean_ratio = mean(
                valid_ratios
            )

        else:

            mean_ratio = None

        return GroupTradeoff(

            group=group,

            number_of_scenarios=len(
                scenarios
            ),

            mean_energy_reduction_percentage=mean(
                energy_reductions
            ),

            mean_illumination_difference=mean(
                illumination_differences
            ),

            mean_illumination_loss=mean(
                illumination_losses
            ),

            mean_safety_difference=mean(
                safety_differences
            ),

            mean_energy_gain_per_illumination_loss=(
                mean_ratio
            ),
        )

    # --------------------------------------------------
    # Analyze all groups
    # --------------------------------------------------

    def analyze_groups(
        self,
    ) -> list[GroupTradeoff]:

        return [
            self.analyze_group(group)
            for group
            in self.matrix_builder.group_names()
        ]

    # --------------------------------------------------
    # Best energy scenarios
    # --------------------------------------------------

    def best_energy_scenarios(
        self,
        limit: int = 5,
    ) -> list[ScenarioTradeoff]:

        scenarios = self.build()

        return sorted(
            scenarios,
            key=lambda scenario: (
                scenario.energy_reduction_percentage
            ),
            reverse=True,
        )[:limit]

    # --------------------------------------------------
    # Lowest illumination loss
    # --------------------------------------------------

    def lowest_illumination_loss_scenarios(
        self,
        limit: int = 5,
    ) -> list[ScenarioTradeoff]:

        scenarios = self.build()

        return sorted(
            scenarios,
            key=lambda scenario: abs(
                min(
                    0.0,
                    scenario.illumination_difference,
                )
            ),
        )[:limit]

    # --------------------------------------------------
    # Best trade-off ratio
    # --------------------------------------------------

    def best_tradeoff_scenarios(
        self,
        limit: int = 5,
    ) -> list[ScenarioTradeoff]:

        scenarios = [
            scenario
            for scenario in self.build()
            if (
                scenario.energy_gain_per_illumination_loss
                is not None
            )
        ]

        return sorted(
            scenarios,
            key=lambda scenario: (
                scenario.energy_gain_per_illumination_loss
            ),
            reverse=True,
        )[:limit]

    # --------------------------------------------------
    # Validation
    # --------------------------------------------------

    @staticmethod
    def validate(
        scenarios: list[ScenarioTradeoff],
    ) -> None:

        if len(scenarios) != 40:

            raise ValueError(
                "Trade-off analysis must contain "
                "exactly 40 scenarios."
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

            if (
                scenario.energy_reduction_percentage
                < 0.0
            ):

                raise ValueError(
                    f"{scenario.scenario_id}: "
                    "negative energy reduction detected."
                )

    # --------------------------------------------------
    # String representation
    # --------------------------------------------------

    def __str__(
        self,
    ) -> str:

        return (
            "CampaignTradeoffAnalysis("
            "scenarios=40)"
        )