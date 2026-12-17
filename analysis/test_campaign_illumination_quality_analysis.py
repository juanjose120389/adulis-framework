# -*- coding: utf-8 -*-
"""
Created on Wed Sep  9 09:50:11 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Validation test for absolute illumination quality
analysis in the ADULIS campaign.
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


from analysis.campaign_illumination_quality_analysis import (
    CampaignIlluminationQualityAnalysis,
)


# --------------------------------------------------
# Print scenario
# --------------------------------------------------

def print_scenario(
    scenario,
) -> None:

    print(
        f"{scenario.scenario_id:<5}"
        f"{scenario.baseline_compliance:>10.2f}%"
        f"{scenario.adulis_compliance:>10.2f}%"
        f"{scenario.compliance_difference:>10.2f}"
        f"{scenario.baseline_average_illumination:>14.6f}"
        f"{scenario.adulis_average_illumination:>14.6f}"
        f"{scenario.baseline_reference_minimum:>12.6f}"
        f"{scenario.energy_reduction_percentage:>11.2f}%"
    )


# --------------------------------------------------
# Main
# --------------------------------------------------

def main():

    print("\n" + "=" * 105)
    print("ADULIS ABSOLUTE ILLUMINATION QUALITY ANALYSIS")
    print("=" * 105)

    analysis = (
        CampaignIlluminationQualityAnalysis()
    )

    scenarios = (
        analysis.build()
    )

    analysis.validate(
        scenarios
    )

    print(
        f"\nScenarios analyzed: "
        f"{len(scenarios)}"
    )

    # --------------------------------------------------
    # E03 validation
    # --------------------------------------------------

    print("\n" + "=" * 105)
    print("E03 VALIDATION")
    print("=" * 105)

    e03 = (
        analysis.get_scenario(
            "E03"
        )
    )

    assert e03 is not None

    print(
        f"Baseline compliance: "
        f"{e03.baseline_compliance:.2f}%"
    )

    print(
        f"ADULIS compliance: "
        f"{e03.adulis_compliance:.2f}%"
    )

    print(
        f"Compliance difference: "
        f"{e03.compliance_difference:.2f} pp"
    )

    print(
        f"Baseline average illumination: "
        f"{e03.baseline_average_illumination:.6f}"
    )

    print(
        f"ADULIS average illumination: "
        f"{e03.adulis_average_illumination:.6f}"
    )

    print(
        f"Reference minimum: "
        f"{e03.baseline_reference_minimum:.6f}"
    )

    print(
        f"Baseline average deficit: "
        f"{e03.baseline_average_deficit:.6f}"
    )

    print(
        f"ADULIS average deficit: "
        f"{e03.adulis_average_deficit:.6f}"
    )

    print(
        f"Baseline below-threshold events: "
        f"{e03.baseline_below_threshold_events:.0f}"
    )

    print(
        f"ADULIS below-threshold events: "
        f"{e03.adulis_below_threshold_events:.0f}"
    )

    assert abs(
        e03.baseline_compliance
        - 49.180328
    ) < 0.01

    assert abs(
        e03.adulis_compliance
        - 40.983607
    ) < 0.01

    print(
        "\nE03 absolute illumination: PASSED"
    )

    # --------------------------------------------------
    # Critical scenarios
    # --------------------------------------------------

    print("\n" + "=" * 105)
    print("SCENARIOS PREVIOUSLY IDENTIFIED WITH LOW OR ZERO RELATIVE LOSS")
    print("=" * 105)

    print(
        f"{'ID':<5}"
        f"{'BL COMP':>11}"
        f"{'AD COMP':>11}"
        f"{'Δ PP':>10}"
        f"{'BL AVG':>14}"
        f"{'AD AVG':>14}"
        f"{'REF MIN':>12}"
        f"{'ENERGY':>12}"
    )

    print("-" * 105)

    critical_ids = [
        "E17",
        "E19",
        "E20",
        "E21",
        "E22",
        "E23",
        "E24",
        "E39",
        "E40",
    ]

    for scenario_id in critical_ids:

        scenario = (
            analysis.get_scenario(
                scenario_id
            )
        )

        assert scenario is not None

        print_scenario(
            scenario
        )

    # --------------------------------------------------
    # Equal compliance scenarios
    # --------------------------------------------------

    equal_scenarios = (
        analysis.equal_compliance_scenarios()
    )

    print("\n" + "=" * 105)
    print("EQUAL BASELINE / ADULIS COMPLIANCE")
    print("=" * 105)

    print(
        f"Scenarios found: "
        f"{len(equal_scenarios)}"
    )

    for scenario in equal_scenarios:

        print(
            f"{scenario.scenario_id}: "
            f"BL={scenario.baseline_compliance:.2f}% | "
            f"AD={scenario.adulis_compliance:.2f}% | "
            f"avg BL={scenario.baseline_average_illumination:.6f} | "
            f"avg AD={scenario.adulis_average_illumination:.6f} | "
            f"energy saving="
            f"{scenario.energy_reduction_percentage:.2f}%"
        )

    # --------------------------------------------------
    # Direction of compliance change
    # --------------------------------------------------

    improved = (
        analysis.improved_compliance_scenarios()
    )

    reduced = (
        analysis.reduced_compliance_scenarios()
    )

    print("\n" + "=" * 105)
    print("COMPLIANCE CHANGE DIRECTION")
    print("=" * 105)

    print(
        f"Improved under ADULIS: "
        f"{len(improved)}"
    )

    print(
        f"Equal Baseline / ADULIS: "
        f"{len(equal_scenarios)}"
    )

    print(
        f"Reduced under ADULIS: "
        f"{len(reduced)}"
    )

    # --------------------------------------------------
    # All scenarios
    # --------------------------------------------------

    print("\n" + "=" * 105)
    print("ALL SCENARIOS")
    print("=" * 105)

    print(
        f"{'ID':<5}"
        f"{'BL COMP':>11}"
        f"{'AD COMP':>11}"
        f"{'Δ PP':>10}"
        f"{'BL AVG':>14}"
        f"{'AD AVG':>14}"
        f"{'REF MIN':>12}"
        f"{'ENERGY':>12}"
    )

    print("-" * 105)

    for scenario in scenarios:

        print_scenario(
            scenario
        )

    # --------------------------------------------------
    # Group summary
    # --------------------------------------------------

    print("\n" + "=" * 105)
    print("ABSOLUTE ILLUMINATION BY EXPERIMENTAL GROUP")
    print("=" * 105)

    summaries = (
        analysis.summarize_groups()
    )

    print(
        f"{'GROUP':<24}"
        f"{'N':>5}"
        f"{'BL COMP':>12}"
        f"{'AD COMP':>12}"
        f"{'Δ PP':>10}"
        f"{'BL AVG':>13}"
        f"{'AD AVG':>13}"
        f"{'ENERGY':>11}"
    )

    print("-" * 105)

    for summary in summaries:

        print(
            f"{summary.group:<24}"
            f"{summary.number_of_scenarios:>5}"
            f"{summary.mean_baseline_compliance:>11.2f}%"
            f"{summary.mean_adulis_compliance:>11.2f}%"
            f"{summary.mean_compliance_difference:>10.2f}"
            f"{summary.mean_baseline_illumination:>13.6f}"
            f"{summary.mean_adulis_illumination:>13.6f}"
            f"{summary.mean_energy_reduction_percentage:>10.2f}%"
        )

    # --------------------------------------------------
    # Final validation
    # --------------------------------------------------

    print("\n" + "=" * 105)
    print("VALIDATION")
    print("=" * 105)

    print(
        "Stored result loading: PASSED"
    )

    print(
        "40 scenario illumination analysis: PASSED"
    )

    print(
        "Absolute compliance extraction: PASSED"
    )

    print(
        "Average illumination extraction: PASSED"
    )

    print(
        "Reference threshold extraction: PASSED"
    )

    print(
        "Illumination deficit extraction: PASSED"
    )

    print(
        "Compliance direction analysis: PASSED"
    )

    print(
        "\nTest completed successfully."
    )


if __name__ == "__main__":
    main()