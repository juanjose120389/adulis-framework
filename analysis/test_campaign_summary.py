# -*- coding: utf-8 -*-
"""
Created on Tue Sep  8 08:27:49 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Validation test for the ADULIS campaign summary.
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


from analysis.campaign_summary import (
    CampaignSummary,
)


# --------------------------------------------------
# Main test
# --------------------------------------------------

def main():

    print("\n" + "=" * 70)
    print("ADULIS CAMPAIGN SUMMARY TEST")
    print("=" * 70)

    summary = CampaignSummary()

    # --------------------------------------------------
    # Load complete campaign
    # --------------------------------------------------

    print("\nLoading stored campaign...")
    print("-" * 70)

    summaries = (
        summary.summarize_campaign()
    )

    print(
        f"Scenarios loaded: "
        f"{len(summaries)}"
    )

    # --------------------------------------------------
    # Validate number of scenarios
    # --------------------------------------------------

    assert len(summaries) == 40

    print(
        "40 scenario summaries: PASSED"
    )

    # --------------------------------------------------
    # Validate IDs
    # --------------------------------------------------

    expected_ids = [
        f"E{i:02d}"
        for i in range(1, 41)
    ]

    actual_ids = [
        item.scenario_id
        for item in summaries
    ]

    assert actual_ids == expected_ids

    print(
        "Scenario IDs E01-E40: PASSED"
    )

    # --------------------------------------------------
    # Validate E03
    # --------------------------------------------------

    e03 = next(
        item
        for item in summaries
        if item.scenario_id == "E03"
    )

    print("\nE03 validation:")
    print("-" * 70)

    print(
        f"Baseline energy: "
        f"{e03.baseline_energy_Wh:.4f} Wh"
    )

    print(
        f"ADULIS energy:   "
        f"{e03.adulis_energy_Wh:.4f} Wh"
    )

    print(
        f"Energy reduction: "
        f"{e03.energy_reduction_percentage:.2f}%"
    )

    print(
        f"Baseline compliance: "
        f"{e03.baseline_illumination_compliance:.2f}%"
    )

    print(
        f"ADULIS compliance: "
        f"{e03.adulis_illumination_compliance:.2f}%"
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
    # Statistics
    # --------------------------------------------------

    statistics = (
        summary.calculate_statistics(
            summaries
        )
    )

    print("\nCampaign statistics:")
    print("-" * 70)

    print(
        f"Scenarios: "
        f"{int(statistics['number_of_scenarios'])}"
    )

    print(
        f"Average energy reduction: "
        f"{statistics['average_energy_reduction_percentage']:.2f}%"
    )

    print(
        f"Minimum energy reduction: "
        f"{statistics['minimum_energy_reduction_percentage']:.2f}%"
    )

    print(
        f"Maximum energy reduction: "
        f"{statistics['maximum_energy_reduction_percentage']:.2f}%"
    )

    assert (
        statistics["number_of_scenarios"]
        == 40
    )

    print(
        "Campaign statistics: PASSED"
    )

    # --------------------------------------------------
    # Final validation
    # --------------------------------------------------

    print("\n" + "=" * 70)
    print("VALIDATION")
    print("=" * 70)

    print(
        "JSON loading: PASSED"
    )

    print(
        "40 scenario summaries: PASSED"
    )

    print(
        "Metric extraction: PASSED"
    )

    print(
        "E03 validation: PASSED"
    )

    print(
        "Campaign statistics: PASSED"
    )

    print(
        "\nTest completed successfully."
    )


if __name__ == "__main__":
    main()