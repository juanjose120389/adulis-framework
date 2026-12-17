# -*- coding: utf-8 -*-
"""
Created on Wed Sep  9 12:18:24 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Group-level trade-off analysis for the ADULIS campaign.

Compares Baseline and ADULIS across the five experimental
groups using energy, illumination, and safety indicators.

The module does not execute experiments and does not modify
stored results.

Differences are defined as:

    ADULIS - Baseline

Energy reduction is expressed as a positive percentage when
ADULIS consumes less energy than Baseline.
"""

import sys
from pathlib import Path
from statistics import mean, stdev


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
# Descriptive statistics
# ============================================================

def descriptive_statistics(
    values: list[float],
) -> dict[str, float]:
    """
    Calculate descriptive statistics for one variable.
    """

    if not values:

        return {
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


# ============================================================
# Analyze one experimental group
# ============================================================

def analyze_group(
    analysis: CampaignStatisticalAnalysis,
    group: str,
) -> dict:
    """
    Calculate energy, illumination, and safety results
    for one experimental group.
    """

    comparisons = (
        analysis.get_group(
            group
        )
    )

    if not comparisons:

        raise ValueError(
            f"No scenarios found for group: {group}"
        )

    energy_reduction = [
        comparison.energy_reduction_percentage
        for comparison in comparisons
    ]

    illumination_difference = [
        comparison.illumination_compliance_difference
        for comparison in comparisons
    ]

    safety_margin_difference = [
        comparison.safety_margin_difference
        for comparison in comparisons
    ]

    critical_event_percentage_difference = [
        comparison.critical_event_percentage_difference
        for comparison in comparisons
    ]

    critical_event_count_difference = [
        comparison.critical_visibility_events_difference
        for comparison in comparisons
    ]

    return {
        "group": group,
        "number_of_scenarios": len(
            comparisons
        ),
        "energy_reduction": (
            descriptive_statistics(
                energy_reduction
            )
        ),
        "illumination_difference": (
            descriptive_statistics(
                illumination_difference
            )
        ),
        "safety_margin_difference": (
            descriptive_statistics(
                safety_margin_difference
            )
        ),
        "critical_event_percentage_difference": (
            descriptive_statistics(
                critical_event_percentage_difference
            )
        ),
        "critical_event_count_difference": (
            descriptive_statistics(
                critical_event_count_difference
            )
        ),
    }


# ============================================================
# Print detailed group results
# ============================================================

def print_group_details(
    result: dict,
) -> None:
    """
    Print detailed descriptive statistics for one group.
    """

    print()
    print("=" * 80)
    print(
        result["group"].upper()
    )
    print("=" * 80)

    print(
        f"Scenarios: "
        f"{result['number_of_scenarios']}"
    )

    metrics = [
        (
            "Energy reduction (%)",
            "energy_reduction",
        ),
        (
            "Illumination difference (pp)",
            "illumination_difference",
        ),
        (
            "Safety margin difference (m)",
            "safety_margin_difference",
        ),
        (
            "Critical event difference (pp)",
            "critical_event_percentage_difference",
        ),
        (
            "Critical event count difference",
            "critical_event_count_difference",
        ),
    ]

    for label, key in metrics:

        statistics = result[
            key
        ]

        print()
        print(label)

        print(
            f"  Mean: "
            f"{statistics['mean']:.4f}"
        )

        print(
            f"  Minimum: "
            f"{statistics['minimum']:.4f}"
        )

        print(
            f"  Maximum: "
            f"{statistics['maximum']:.4f}"
        )

        print(
            f"  SD: "
            f"{statistics['standard_deviation']:.4f}"
        )


# ============================================================
# Print summary table
# ============================================================

def print_summary_table(
    results: list[dict],
) -> None:
    """
    Print the main group-level trade-off table.
    """

    print()
    print("=" * 120)
    print(
        "GROUP-LEVEL ENERGY - ILLUMINATION - "
        "SAFETY TRADE-OFF"
    )
    print("=" * 120)

    print(
        f"{'GROUP':<25}"
        f"{'ENERGY RED. %':>18}"
        f"{'ILLUM. DIFF pp':>18}"
        f"{'SAFETY DIFF m':>18}"
        f"{'CRITICAL DIFF pp':>20}"
    )

    print("-" * 120)

    for result in results:

        print(
            f"{result['group']:<25}"
            f"{result['energy_reduction']['mean']:>18.4f}"
            f"{result['illumination_difference']['mean']:>18.4f}"
            f"{result['safety_margin_difference']['mean']:>18.4f}"
            f"{result['critical_event_percentage_difference']['mean']:>20.4f}"
        )


# ============================================================
# Identify extreme groups
# ============================================================

def print_extreme_groups(
    results: list[dict],
) -> None:
    """
    Identify groups with the largest mean changes.
    """

    highest_energy_saving = max(
        results,
        key=lambda item: (
            item[
                "energy_reduction"
            ][
                "mean"
            ]
        ),
    )

    greatest_illumination_loss = min(
        results,
        key=lambda item: (
            item[
                "illumination_difference"
            ][
                "mean"
            ]
        ),
    )

    greatest_safety_margin_loss = min(
        results,
        key=lambda item: (
            item[
                "safety_margin_difference"
            ][
                "mean"
            ]
        ),
    )

    greatest_critical_increase = max(
        results,
        key=lambda item: (
            item[
                "critical_event_percentage_difference"
            ][
                "mean"
            ]
        ),
    )

    print()
    print("=" * 80)
    print("GROUP EXTREMES")
    print("=" * 80)

    print()
    print(
        "Highest mean energy reduction:"
    )

    print(
        f"  {highest_energy_saving['group']}: "
        f"{highest_energy_saving['energy_reduction']['mean']:.4f} %"
    )

    print()
    print(
        "Greatest mean illumination reduction:"
    )

    print(
        f"  {greatest_illumination_loss['group']}: "
        f"{greatest_illumination_loss['illumination_difference']['mean']:.4f} pp"
    )

    print()
    print(
        "Greatest mean safety margin reduction:"
    )

    print(
        f"  {greatest_safety_margin_loss['group']}: "
        f"{greatest_safety_margin_loss['safety_margin_difference']['mean']:.4f} m"
    )

    print()
    print(
        "Greatest mean critical event increase:"
    )

    print(
        f"  {greatest_critical_increase['group']}: "
        f"{greatest_critical_increase['critical_event_percentage_difference']['mean']:.4f} pp"
    )


# ============================================================
# Main
# ============================================================

def main():

    print()
    print("=" * 80)
    print("ADULIS GROUP TRADE-OFF ANALYSIS")
    print("=" * 80)

    analysis = (
        CampaignStatisticalAnalysis()
    )

    print(
        "Results root: "
        f"{analysis.matrix_builder.results_root}"
    )

    comparisons = (
        analysis.build_comparisons()
    )

    if len(comparisons) != 40:

        raise AssertionError(
            "Expected exactly 40 scenarios."
        )

    results = []

    for group in (
        analysis.matrix_builder.group_names()
    ):

        result = analyze_group(
            analysis,
            group,
        )

        results.append(
            result
        )

        print_group_details(
            result
        )

    print_summary_table(
        results
    )

    print_extreme_groups(
        results
    )

    print()
    print(
        "Group trade-off analysis "
        "completed successfully."
    )


if __name__ == "__main__":
    main()