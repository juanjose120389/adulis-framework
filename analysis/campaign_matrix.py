# -*- coding: utf-8 -*-
"""
ADULIS campaign result matrix.

Builds a structured matrix from the stored results of the
40 experimental scenarios executed with:

    - Baseline control
    - ADULIS control

The module does not execute experiments.
It only reads stored JSON results.

The matrix is intended to serve as the main data structure
for subsequent statistical analysis and visualization.
"""

from dataclasses import dataclass
from pathlib import Path

from analysis.campaign_summary import (
    CampaignSummary,
    ScenarioSummary,
    RESULTS_ROOT,
)


# --------------------------------------------------
# Matrix row
# --------------------------------------------------

@dataclass(slots=True)
class CampaignMatrixRow:
    """
    One row of the experimental campaign matrix.

    One row represents one scenario and contains the
    comparison between Baseline and ADULIS.
    """

    scenario_id: str
    group: str

    baseline_energy_Wh: float
    adulis_energy_Wh: float
    energy_reduction_percentage: float

    baseline_average_power_W: float
    adulis_average_power_W: float

    baseline_average_intensity: float
    adulis_average_intensity: float

    baseline_illumination_compliance: float
    adulis_illumination_compliance: float

    baseline_intensity_changes: float
    adulis_intensity_changes: float

    baseline_safety_margin: float
    adulis_safety_margin: float

    baseline_critical_visibility_events: float
    adulis_critical_visibility_events: float

    baseline_safety_observations: float
    adulis_safety_observations: float

    baseline_critical_event_percentage: float
    adulis_critical_event_percentage: float


# --------------------------------------------------
# Campaign matrix
# --------------------------------------------------

class CampaignMatrix:
    """
    Builds the complete E01-E40 campaign matrix.
    """

    def __init__(
        self,
        results_root: Path = RESULTS_ROOT,
    ):
        self.results_root = Path(
            results_root
        )

        self.summary = CampaignSummary(
            results_root=(
                self.results_root
            )
        )

    # --------------------------------------------------
    # Determine experimental group
    # --------------------------------------------------

    @staticmethod
    def get_group(
        scenario_id: str,
    ) -> str:
        """
        Return the experimental group associated
        with a scenario.
        """

        number = int(
            scenario_id[1:]
        )

        if 1 <= number <= 8:
            return "movement_constant"

        if 9 <= number <= 16:
            return "movement_variable"

        if 17 <= number <= 24:
            return "streetlight_density"

        if 25 <= number <= 32:
            return "environment"

        if 33 <= number <= 40:
            return "street_configuration"

        raise ValueError(
            f"Invalid scenario ID: "
            f"{scenario_id}"
        )

    # --------------------------------------------------
    # Convert summary to matrix row
    # --------------------------------------------------

    @classmethod
    def _to_row(
        cls,
        summary: ScenarioSummary,
    ) -> CampaignMatrixRow:
        """
        Convert a ScenarioSummary into one matrix row.
        """

        return CampaignMatrixRow(

            scenario_id=(
                summary.scenario_id
            ),

            group=(
                cls.get_group(
                    summary.scenario_id
                )
            ),

            baseline_energy_Wh=(
                summary.baseline_energy_Wh
            ),

            adulis_energy_Wh=(
                summary.adulis_energy_Wh
            ),

            energy_reduction_percentage=(
                summary.energy_reduction_percentage
            ),

            baseline_average_power_W=(
                summary.baseline_average_power_W
            ),

            adulis_average_power_W=(
                summary.adulis_average_power_W
            ),

            baseline_average_intensity=(
                summary.baseline_average_intensity
            ),

            adulis_average_intensity=(
                summary.adulis_average_intensity
            ),

            baseline_illumination_compliance=(
                summary.baseline_illumination_compliance
            ),

            adulis_illumination_compliance=(
                summary.adulis_illumination_compliance
            ),

            baseline_intensity_changes=(
                summary.baseline_intensity_changes
            ),

            adulis_intensity_changes=(
                summary.adulis_intensity_changes
            ),

            baseline_safety_margin=(
                summary.baseline_safety_margin
            ),

            adulis_safety_margin=(
                summary.adulis_safety_margin
            ),

            baseline_critical_visibility_events=(
                summary.baseline_critical_visibility_events
            ),

            adulis_critical_visibility_events=(
                summary.adulis_critical_visibility_events
            ),

            baseline_safety_observations=(
                summary.baseline_safety_observations
            ),

            adulis_safety_observations=(
                summary.adulis_safety_observations
            ),

            baseline_critical_event_percentage=(
                summary.baseline_critical_event_percentage
            ),

            adulis_critical_event_percentage=(
                summary.adulis_critical_event_percentage
            ),
        )

    # --------------------------------------------------
    # Build complete matrix
    # --------------------------------------------------

    def build(
        self,
    ) -> list[CampaignMatrixRow]:
        """
        Build the complete E01-E40 matrix.
        """

        summaries = (
            self.summary.summarize_campaign()
        )

        return [
            self._to_row(
                summary
            )
            for summary
            in summaries
        ]

    # --------------------------------------------------
    # Get scenario
    # --------------------------------------------------

    def get_scenario(
        self,
        scenario_id: str,
    ) -> CampaignMatrixRow | None:
        """
        Return one scenario from the matrix.
        """

        matrix = self.build()

        for row in matrix:

            if (
                row.scenario_id
                == scenario_id
            ):

                return row

        return None

    # --------------------------------------------------
    # Get group rows
    # --------------------------------------------------

    def get_group_rows(
        self,
        group: str,
    ) -> list[CampaignMatrixRow]:
        """
        Return all rows belonging to an experimental group.
        """

        matrix = self.build()

        return [
            row
            for row in matrix
            if row.group == group
        ]

    # --------------------------------------------------
    # Validate matrix
    # --------------------------------------------------

    @staticmethod
    def validate(
        matrix: list[CampaignMatrixRow],
    ) -> None:
        """
        Validate matrix integrity.
        """

        if len(matrix) != 40:

            raise ValueError(
                "Campaign matrix must contain "
                "exactly 40 scenarios."
            )

        expected_ids = [
            f"E{i:02d}"
            for i in range(
                1,
                41,
            )
        ]

        actual_ids = [
            row.scenario_id
            for row in matrix
        ]

        if (
            actual_ids
            != expected_ids
        ):

            raise ValueError(
                "Campaign matrix IDs must be "
                "exactly E01 through E40."
            )

        expected_groups = {
            "movement_constant": 8,
            "movement_variable": 8,
            "streetlight_density": 8,
            "environment": 8,
            "street_configuration": 8,
        }

        group_counts = {}

        for row in matrix:

            group_counts[
                row.group
            ] = (
                group_counts.get(
                    row.group,
                    0,
                )
                + 1
            )

            if (
                row.baseline_energy_Wh
                < 0.0
            ):

                raise ValueError(
                    f"{row.scenario_id}: "
                    "baseline energy cannot "
                    "be negative."
                )

            if (
                row.adulis_energy_Wh
                < 0.0
            ):

                raise ValueError(
                    f"{row.scenario_id}: "
                    "ADULIS energy cannot "
                    "be negative."
                )

            if (
                row.baseline_average_power_W
                < 0.0
            ):

                raise ValueError(
                    f"{row.scenario_id}: "
                    "baseline power cannot "
                    "be negative."
                )

            if (
                row.adulis_average_power_W
                < 0.0
            ):

                raise ValueError(
                    f"{row.scenario_id}: "
                    "ADULIS power cannot "
                    "be negative."
                )

            if (
                row.baseline_safety_observations
                <= 0.0
            ):

                raise ValueError(
                    f"{row.scenario_id}: "
                    "baseline safety observations "
                    "must be greater than zero."
                )

            if (
                row.adulis_safety_observations
                <= 0.0
            ):

                raise ValueError(
                    f"{row.scenario_id}: "
                    "ADULIS safety observations "
                    "must be greater than zero."
                )

            if not (
                0.0
                <= row.baseline_critical_event_percentage
                <= 100.0
            ):

                raise ValueError(
                    f"{row.scenario_id}: "
                    "invalid baseline critical "
                    "event percentage."
                )

            if not (
                0.0
                <= row.adulis_critical_event_percentage
                <= 100.0
            ):

                raise ValueError(
                    f"{row.scenario_id}: "
                    "invalid ADULIS critical "
                    "event percentage."
                )

        if (
            group_counts
            != expected_groups
        ):

            raise ValueError(
                "Experimental group distribution "
                "is invalid: "
                f"{group_counts}"
            )

    # --------------------------------------------------
    # Group names
    # --------------------------------------------------

    @staticmethod
    def group_names() -> list[str]:
        """
        Return the experimental groups in thesis order.
        """

        return [
            "movement_constant",
            "movement_variable",
            "streetlight_density",
            "environment",
            "street_configuration",
        ]

    # --------------------------------------------------
    # String representation
    # --------------------------------------------------

    def __str__(
        self,
    ) -> str:

        return (
            "CampaignMatrix("
            "scenarios=40)"
        )