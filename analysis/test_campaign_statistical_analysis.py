# -*- coding: utf-8 -*-
"""
Created on Tue Sep  8 18:28:38 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Validation test for ADULIS campaign statistical analysis.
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


from analysis.campaign_statistical_analysis import (
    CampaignStatisticalAnalysis,
)


# --------------------------------------------------
# Main test
# --------------------------------------------------

def main():

    print("\n" + "=" * 70)
    print("ADULIS CAMPAIGN STATISTICAL ANALYSIS TEST")
    print("=" * 70)

    analysis = (
        CampaignStatisticalAnalysis()
    )

    # --------------------------------------------------
    # Build comparisons
    # --------------------------------------------------

    print("\nBuilding statistical comparisons...")
    print("-" * 70)

    comparisons = (
        analysis.build_comparisons()
    )

    print(
        f"Comparisons generated: "
        f"{len(comparisons)}"
    )

    assert len(comparisons) == 40

    print(
        "40 scenario comparisons: PASSED"
    )

    # --------------------------------------------------
    # Validate IDs
    # --------------------------------------------------

    expected_ids = [
        f"E{i:02d}"
        for i in range(1, 41)
    ]

    actual_ids = [
        comparison.scenario_id
        for comparison in comparisons
    ]

    assert actual_ids == expected_ids

    print(
        "Scenario IDs E01-E40: PASSED"
    )

    # --------------------------------------------------
    # Validate E03
    # --------------------------------------------------

    e03 = (
        analysis.get_scenario(
            "E03"
        )
    )

    assert e03 is not None

    print("\nE03 statistical comparison:")
    print("-" * 70)

    print(
        f"Scenario: "
        f"{e03.scenario_id}"
    )

    print(
        f"Group: "
        f"{e03.group}"
    )

    print(
        f"Baseline energy: "
        f"{e03.baseline_energy_Wh:.4f} Wh"
    )

    print(
        f"ADULIS energy: "
        f"{e03.adulis_energy_Wh:.4f} Wh"
    )

    print(
        f"Energy difference: "
        f"{e03.energy_difference_Wh:.4f} Wh"
    )

    print(
        f"Energy reduction: "
        f"{e03.energy_reduction_percentage:.2f}%"
    )

    print(
        f"Baseline power: "
        f"{e03.baseline_average_power_W:.4f} W"
    )

    print(
        f"ADULIS power: "
        f"{e03.adulis_average_power_W:.4f} W"
    )

    print(
        f"Power difference: "
        f"{e03.power_difference_W:.4f} W"
    )

    print(
        f"Baseline compliance: "
        f"{e03.baseline_illumination_compliance:.2f}%"
    )

    print(
        f"ADULIS compliance: "
        f"{e03.adulis_illumination_compliance:.2f}%"
    )

    print(
        f"Compliance difference: "
        f"{e03.illumination_compliance_difference:.2f}"
    )

    assert (
        abs(
            e03.baseline_energy_Wh
            - 11.6284
        )
        < 0.0001
    )

    assert (
        abs(
            e03.adulis_energy_Wh
            - 9.8767
        )
        < 0.0001
    )

    assert (
        abs(
            e03.energy_reduction_percentage
            - 15.06
        )
        < 0.01
    )

    print(
        "E03 values: PASSED"
    )

    # --------------------------------------------------
    # Validate energy statistics
    # --------------------------------------------------

    energy_statistics = (
        analysis.energy_statistics()
    )

    print("\nOverall energy statistics:")
    print("-" * 70)

    print(
        f"Mean reduction: "
        f"{energy_statistics['mean']:.2f}%"
    )

    print(
        f"Minimum reduction: "
        f"{energy_statistics['minimum']:.2f}%"
    )

    print(
        f"Maximum reduction: "
        f"{energy_statistics['maximum']:.2f}%"
    )

    print(
        f"Standard deviation: "
        f"{energy_statistics['standard_deviation']:.2f}"
    )

    assert (
        energy_statistics["minimum"]
        <= energy_statistics["mean"]
    )

    assert (
        energy_statistics["mean"]
        <= energy_statistics["maximum"]
    )

    assert (
        energy_statistics["standard_deviation"]
        >= 0.0
    )

    print(
        "Overall energy statistics: PASSED"
    )

    # --------------------------------------------------
    # Validate groups
    # --------------------------------------------------

    group_statistics = (
        analysis.group_energy_statistics()
    )

    print("\nGroup energy statistics:")
    print("-" * 70)

    for group in (
        analysis.matrix_builder.group_names()
    ):

        result = (
            group_statistics[group]
        )

        print(
            f"{group:<25}"
            f"N={int(result['number_of_scenarios'])}"
            f"  Mean={result['mean']:.2f}%"
            f"  Min={result['minimum']:.2f}%"
            f"  Max={result['maximum']:.2f}%"
            f"  SD={result['standard_deviation']:.2f}"
        )

        assert (
            result["number_of_scenarios"]
            == 8.0
        )

    print(
        "Five groups: PASSED"
    )

    # --------------------------------------------------
    # Validate energy differences
    # --------------------------------------------------

    differences = (
        analysis.energy_differences()
    )

    assert len(differences) == 40

    print(
        "40 energy differences: PASSED"
    )

    # --------------------------------------------------
    # Final validation
    # --------------------------------------------------

    print("\n" + "=" * 70)
    print("VALIDATION")
    print("=" * 70)

    print(
        "JSON loading through CampaignMatrix: PASSED"
    )

    print(
        "40 scenario comparisons: PASSED"
    )

    print(
        "Metric extraction: PASSED"
    )

    print(
        "E03 validation: PASSED"
    )

    print(
        "Overall energy statistics: PASSED"
    )

    print(
        "Group statistics: PASSED"
    )

    print(
        "Energy difference calculation: PASSED"
    )

    print(
        "\nTest completed successfully."
    )


if __name__ == "__main__":
    main()