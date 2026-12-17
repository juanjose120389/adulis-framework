# -*- coding: utf-8 -*-
"""
Created on Wed Sep  9 14:28:08 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Scenario-level trade-off ranking for the ADULIS campaign.

Analyzes the 40 experimental scenarios individually using:

- Energy reduction percentage
- Illumination compliance difference
- Safety margin difference
- Critical event percentage difference

Differences are defined as:

    ADULIS - Baseline

The script does not execute experiments and does not modify
stored results.
"""

import sys
from pathlib import Path


# ============================================================
# Project root
# ============================================================

PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent
)

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(
        0,
        str(PROJECT_ROOT)
    )


# ============================================================
# Imports
# ============================================================

from analysis.campaign_statistical_analysis import (
    CampaignStatisticalAnalysis,
)


# ============================================================
# Trade-off classification
# ============================================================

def classify_tradeoff(
    energy_reduction: float,
    illumination_difference: float,
    safety_margin_difference: float,
    critical_event_difference: float,
) -> str:
    """
    Classify one scenario using simple descriptive thresholds.

    The classification is exploratory and is not intended
    as a validated composite performance index.
    """

    # Critical conditions take precedence over favorable
    # conditions. The thresholds are exploratory analytical
    # criteria and are not normative safety limits.
    if (
        illumination_difference <= -10.0
        or safety_margin_difference <= -2.5
        or critical_event_difference >= 3.0
    ):
        return "critical"

    if (
        energy_reduction >= 14.0
        and illumination_difference >= -2.0
        and safety_margin_difference > -2.5
        and critical_event_difference <= 1.5
    ):
        return "favorable"

    return "intermediate"


# ============================================================
# Build scenario rows
# ============================================================

def build_rows(
    analysis: CampaignStatisticalAnalysis,
) -> list[dict]:
    """
    Build scenario-level trade-off rows.
    """

    comparisons = (
        analysis.build_comparisons()
    )

    rows = []

    for comparison in comparisons:

        classification = (
            classify_tradeoff(
                comparison.energy_reduction_percentage,
                comparison.illumination_compliance_difference,
                comparison.safety_margin_difference,
                comparison.critical_event_percentage_difference,
            )
        )

        rows.append(
            {
                "scenario_id": (
                    comparison.scenario_id
                ),
                "group": (
                    comparison.group
                ),
                "energy_reduction": (
                    comparison.energy_reduction_percentage
                ),
                "illumination_difference": (
                    comparison.illumination_compliance_difference
                ),
                "safety_margin_difference": (
                    comparison.safety_margin_difference
                ),
                "critical_event_difference": (
                    comparison.critical_event_percentage_difference
                ),
                "classification": (
                    classification
                ),
            }
        )

    return rows


# ============================================================
# Print complete matrix
# ============================================================

def print_matrix(
    rows: list[dict],
) -> None:
    """
    Print complete E01-E40 trade-off matrix.
    """

    print()
    print("=" * 130)
    print("SCENARIO-LEVEL ENERGY - ILLUMINATION - SAFETY MATRIX")
    print("=" * 130)

    print(
        f"{'ID':<6}"
        f"{'GROUP':<24}"
        f"{'ENERGY %':>12}"
        f"{'ILLUM pp':>14}"
        f"{'SAFETY m':>14}"
        f"{'CRITICAL pp':>16}"
        f"{'CLASS':>18}"
    )

    print("-" * 130)

    for row in rows:

        print(
            f"{row['scenario_id']:<6}"
            f"{row['group']:<24}"
            f"{row['energy_reduction']:>12.4f}"
            f"{row['illumination_difference']:>14.4f}"
            f"{row['safety_margin_difference']:>14.4f}"
            f"{row['critical_event_difference']:>16.4f}"
            f"{row['classification']:>18}"
        )


# ============================================================
# Find extreme scenarios
# ============================================================

def print_extremes(
    rows: list[dict],
) -> None:
    """
    Identify relevant scenario extremes.
    """

    highest_energy = max(
        rows,
        key=lambda row: (
            row["energy_reduction"]
        ),
    )

    lowest_energy = min(
        rows,
        key=lambda row: (
            row["energy_reduction"]
        ),
    )

    smallest_illumination_loss = max(
        rows,
        key=lambda row: (
            row["illumination_difference"]
        ),
    )

    greatest_illumination_loss = min(
        rows,
        key=lambda row: (
            row["illumination_difference"]
        ),
    )

    smallest_safety_loss = max(
        rows,
        key=lambda row: (
            row["safety_margin_difference"]
        ),
    )

    greatest_safety_loss = min(
        rows,
        key=lambda row: (
            row["safety_margin_difference"]
        ),
    )

    smallest_critical_increase = min(
        rows,
        key=lambda row: (
            row["critical_event_difference"]
        ),
    )

    greatest_critical_increase = max(
        rows,
        key=lambda row: (
            row["critical_event_difference"]
        ),
    )

    print()
    print("=" * 80)
    print("SCENARIO EXTREMES")
    print("=" * 80)

    print()
    print(
        "Highest energy reduction:"
    )
    print(
        f"  {highest_energy['scenario_id']} "
        f"({highest_energy['group']}): "
        f"{highest_energy['energy_reduction']:.4f} %"
    )

    print()
    print(
        "Lowest energy reduction:"
    )
    print(
        f"  {lowest_energy['scenario_id']} "
        f"({lowest_energy['group']}): "
        f"{lowest_energy['energy_reduction']:.4f} %"
    )

    print()
    print(
        "Smallest illumination loss:"
    )
    print(
        f"  {smallest_illumination_loss['scenario_id']} "
        f"({smallest_illumination_loss['group']}): "
        f"{smallest_illumination_loss['illumination_difference']:.4f} pp"
    )

    print()
    print(
        "Greatest illumination loss:"
    )
    print(
        f"  {greatest_illumination_loss['scenario_id']} "
        f"({greatest_illumination_loss['group']}): "
        f"{greatest_illumination_loss['illumination_difference']:.4f} pp"
    )

    print()
    print(
        "Smallest safety margin loss:"
    )
    print(
        f"  {smallest_safety_loss['scenario_id']} "
        f"({smallest_safety_loss['group']}): "
        f"{smallest_safety_loss['safety_margin_difference']:.4f} m"
    )

    print()
    print(
        "Greatest safety margin loss:"
    )
    print(
        f"  {greatest_safety_loss['scenario_id']} "
        f"({greatest_safety_loss['group']}): "
        f"{greatest_safety_loss['safety_margin_difference']:.4f} m"
    )

    print()
    print(
        "Smallest critical event increase:"
    )
    print(
        f"  {smallest_critical_increase['scenario_id']} "
        f"({smallest_critical_increase['group']}): "
        f"{smallest_critical_increase['critical_event_difference']:.4f} pp"
    )

    print()
    print(
        "Greatest critical event increase:"
    )
    print(
        f"  {greatest_critical_increase['scenario_id']} "
        f"({greatest_critical_increase['group']}): "
        f"{greatest_critical_increase['critical_event_difference']:.4f} pp"
    )


# ============================================================
# Print classification summary
# ============================================================

def print_classification_summary(
    rows: list[dict],
) -> None:
    """
    Print scenarios grouped by trade-off classification.
    """

    categories = [
        "favorable",
        "intermediate",
        "critical",
    ]

    print()
    print("=" * 80)
    print("EXPLORATORY TRADE-OFF CLASSIFICATION")
    print("=" * 80)

    for category in categories:

        scenarios = [
            row["scenario_id"]
            for row in rows
            if row["classification"] == category
        ]

        print()
        print(
            f"{category.upper()}: "
            f"{len(scenarios)}"
        )

        if scenarios:

            print(
                "  "
                + ", ".join(
                    scenarios
                )
            )


# ============================================================
# Main
# ============================================================

def main():

    print()
    print("=" * 80)
    print("ADULIS SCENARIO TRADE-OFF RANKING")
    print("=" * 80)

    analysis = (
        CampaignStatisticalAnalysis()
    )

    rows = build_rows(
        analysis
    )

    if len(rows) != 40:

        raise AssertionError(
            "Expected exactly 40 scenarios."
        )

    print_matrix(
        rows
    )

    print_extremes(
        rows
    )

    print_classification_summary(
        rows
    )

    print()
    print(
        "Scenario trade-off ranking "
        "completed successfully."
    )


if __name__ == "__main__":
    main()