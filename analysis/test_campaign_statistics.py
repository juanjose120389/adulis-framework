# -*- coding: utf-8 -*-
"""
Created on Tue Sep  8 18:25:00 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Validation test for ADULIS campaign statistics.
"""

import sys
from pathlib import Path


# --------------------------------------------------
# Project root
# --------------------------------------------------

PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent
)

if str(PROJECT_ROOT) not in sys.path:

    sys.path.insert(
        0,
        str(PROJECT_ROOT)
    )


from analysis.campaign_statistics import (
    CampaignStatistics,
)


# --------------------------------------------------
# Main test
# --------------------------------------------------

def main():

    print("\n" + "=" * 70)
    print("ADULIS CAMPAIGN STATISTICS TEST")
    print("=" * 70)

    statistics_builder = (
        CampaignStatistics()
    )

    # --------------------------------------------------
    # Analyze campaign
    # --------------------------------------------------

    print("\nRunning statistical analysis...")
    print("-" * 70)

    statistics = (
        statistics_builder.analyze()
    )

    print(
        f"Groups analyzed: "
        f"{len(statistics)}"
    )

    # --------------------------------------------------
    # Validate number of groups
    # --------------------------------------------------

    assert len(statistics) == 5

    print(
        "Five experimental groups: PASSED"
    )

    # --------------------------------------------------
    # Display group statistics
    # --------------------------------------------------

    print("\n" + "=" * 70)
    print("GROUP STATISTICS")
    print("=" * 70)

    print(
        f"{'GROUP':<25}"
        f"{'N':>5}"
        f"{'MEAN RED.':>12}"
        f"{'MIN':>10}"
        f"{'MAX':>10}"
        f"{'STD':>10}"
    )

    print("-" * 72)

    for result in statistics:

        print(
            f"{result.group:<25}"
            f"{result.number_of_scenarios:>5}"
            f"{result.mean_energy_reduction:>11.2f}%"
            f"{result.minimum_energy_reduction:>9.2f}%"
            f"{result.maximum_energy_reduction:>9.2f}%"
            f"{result.standard_deviation_energy_reduction:>9.2f}"
        )

        assert (
            result.number_of_scenarios == 8
        )

    # --------------------------------------------------
    # Validate E03 group
    # --------------------------------------------------

    constant_statistics = (
        statistics_builder.get_group(
            "movement_constant"
        )
    )

    assert (
        constant_statistics is not None
    )

    print("\nMovement constant group:")
    print("-" * 70)

    print(
        f"Scenarios: "
        f"{constant_statistics.number_of_scenarios}"
    )

    print(
        f"Mean energy reduction: "
        f"{constant_statistics.mean_energy_reduction:.2f}%"
    )

    print(
        f"Minimum energy reduction: "
        f"{constant_statistics.minimum_energy_reduction:.2f}%"
    )

    print(
        f"Maximum energy reduction: "
        f"{constant_statistics.maximum_energy_reduction:.2f}%"
    )

    print(
        f"Standard deviation: "
        f"{constant_statistics.standard_deviation_energy_reduction:.2f}"
    )

    # --------------------------------------------------
    # Overall energy statistics
    # --------------------------------------------------

    overall = (
        statistics_builder
        .overall_energy_statistics()
    )

    print("\nOverall campaign energy statistics:")
    print("-" * 70)

    print(
        f"Mean reduction: "
        f"{overall['mean']:.2f}%"
    )

    print(
        f"Minimum reduction: "
        f"{overall['minimum']:.2f}%"
    )

    print(
        f"Maximum reduction: "
        f"{overall['maximum']:.2f}%"
    )

    print(
        f"Standard deviation: "
        f"{overall['standard_deviation']:.2f}"
    )

    # --------------------------------------------------
    # Validate numerical integrity
    # --------------------------------------------------

    assert (
        overall["minimum"]
        <= overall["mean"]
    )

    assert (
        overall["mean"]
        <= overall["maximum"]
    )

    assert (
        overall["standard_deviation"]
        >= 0.0
    )

    print(
        "Overall statistics: PASSED"
    )

    # --------------------------------------------------
    # Validate group order
    # --------------------------------------------------

    expected_groups = [
        "movement_constant",
        "movement_variable",
        "streetlight_density",
        "environment",
        "street_geometry",
    ]

    actual_groups = [
        result.group
        for result in statistics
    ]

    assert (
        actual_groups
        == expected_groups
    )

    print(
        "Group order: PASSED"
    )

    # --------------------------------------------------
    # Final validation
    # --------------------------------------------------

    print("\n" + "=" * 70)
    print("VALIDATION")
    print("=" * 70)

    print(
        "Matrix loading: PASSED"
    )

    print(
        "40 scenarios: PASSED"
    )

    print(
        "Five experimental groups: PASSED"
    )

    print(
        "Descriptive statistics: PASSED"
    )

    print(
        "Energy statistics: PASSED"
    )

    print(
        "Group validation: PASSED"
    )

    print(
        "\nTest completed successfully."
    )


if __name__ == "__main__":
    main()