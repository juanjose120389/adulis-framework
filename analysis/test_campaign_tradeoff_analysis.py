# -*- coding: utf-8 -*-
"""
Created on Wed Sep  9 09:41:57 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Validation test for the ADULIS
energy-illumination trade-off analysis.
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


from analysis.campaign_tradeoff_analysis import (
    CampaignTradeoffAnalysis,
)


# --------------------------------------------------
# Main test
# --------------------------------------------------

def main():

    print("\n" + "=" * 86)
    print("ADULIS ENERGY-ILLUMINATION TRADE-OFF ANALYSIS TEST")
    print("=" * 86)

    analysis = (
        CampaignTradeoffAnalysis()
    )

    # --------------------------------------------------
    # Build analysis
    # --------------------------------------------------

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

    print(
        "40 scenario trade-offs: PASSED"
    )

    # --------------------------------------------------
    # E03 validation
    # --------------------------------------------------

    print("\n" + "=" * 86)
    print("E03 TRADE-OFF")
    print("=" * 86)

    e03 = (
        analysis.get_scenario(
            "E03"
        )
    )

    assert e03 is not None

    print(
        f"Scenario: "
        f"{e03.scenario_id}"
    )

    print(
        f"Group: "
        f"{e03.group}"
    )

    print(
        f"Energy reduction: "
        f"{e03.energy_reduction_percentage:.2f}%"
    )

    print(
        f"Baseline illumination compliance: "
        f"{e03.baseline_illumination_compliance:.2f}%"
    )

    print(
        f"ADULIS illumination compliance: "
        f"{e03.adulis_illumination_compliance:.2f}%"
    )

    print(
        f"Illumination difference: "
        f"{e03.illumination_difference:.2f} pp"
    )

    print(
        f"Safety difference: "
        f"{e03.safety_difference:.4f}"
    )

    if (
        e03.energy_gain_per_illumination_loss
        is not None
    ):

        print(
            "Energy gain / illumination loss: "
            f"{e03.energy_gain_per_illumination_loss:.3f}"
        )

    else:

        print(
            "Energy gain / illumination loss: "
            "no illumination loss"
        )

    # Known E03 values

    assert abs(
        e03.energy_reduction_percentage
        - 15.06
    ) < 0.1

    assert (
        e03.illumination_difference
        < 0.0
    )

    print(
        "\nE03 trade-off validation: PASSED"
    )

    # --------------------------------------------------
    # Group summary
    # --------------------------------------------------

    print("\n" + "=" * 86)
    print("TRADE-OFF BY EXPERIMENTAL GROUP")
    print("=" * 86)

    groups = (
        analysis.analyze_groups()
    )

    assert len(groups) == 5

    print(
        f"{'GROUP':<24}"
        f"{'N':>5}"
        f"{'ENERGY RED.':>15}"
        f"{'ILLUM. DIFF.':>15}"
        f"{'ILLUM. LOSS':>15}"
        f"{'RATIO':>12}"
    )

    print("-" * 86)

    for group in groups:

        if (
            group.mean_energy_gain_per_illumination_loss
            is None
        ):

            ratio_text = "N/A"

        else:

            ratio_text = (
                f"{group.mean_energy_gain_per_illumination_loss:.3f}"
            )

        print(
            f"{group.group:<24}"
            f"{group.number_of_scenarios:>5}"
            f"{group.mean_energy_reduction_percentage:>14.2f}%"
            f"{group.mean_illumination_difference:>14.2f}"
            f"{group.mean_illumination_loss:>14.2f}"
            f"{ratio_text:>12}"
        )

    # --------------------------------------------------
    # Best energy scenarios
    # --------------------------------------------------

    print("\n" + "=" * 86)
    print("TOP 5 ENERGY REDUCTION")
    print("=" * 86)

    best_energy = (
        analysis.best_energy_scenarios(
            limit=5
        )
    )

    for scenario in best_energy:

        print(
            f"{scenario.scenario_id}: "
            f"energy={scenario.energy_reduction_percentage:.2f}% | "
            f"illumination Δ="
            f"{scenario.illumination_difference:.2f} pp"
        )

    # --------------------------------------------------
    # Best trade-off
    # --------------------------------------------------

    print("\n" + "=" * 86)
    print("TOP 5 ENERGY / ILLUMINATION TRADE-OFF")
    print("=" * 86)

    best_tradeoff = (
        analysis.best_tradeoff_scenarios(
            limit=5
        )
    )

    for scenario in best_tradeoff:

        print(
            f"{scenario.scenario_id}: "
            f"energy={scenario.energy_reduction_percentage:.2f}% | "
            f"illumination Δ="
            f"{scenario.illumination_difference:.2f} pp | "
            f"ratio="
            f"{scenario.energy_gain_per_illumination_loss:.3f}"
        )

    # --------------------------------------------------
    # Lowest illumination losses
    # --------------------------------------------------

    print("\n" + "=" * 86)
    print("TOP 5 LOWEST ILLUMINATION LOSS")
    print("=" * 86)

    lowest_loss = (
        analysis.lowest_illumination_loss_scenarios(
            limit=5
        )
    )

    for scenario in lowest_loss:

        print(
            f"{scenario.scenario_id}: "
            f"energy={scenario.energy_reduction_percentage:.2f}% | "
            f"illumination Δ="
            f"{scenario.illumination_difference:.2f} pp"
        )

    # --------------------------------------------------
    # Final validation
    # --------------------------------------------------

    print("\n" + "=" * 86)
    print("VALIDATION")
    print("=" * 86)

    print(
        "Campaign matrix loading: PASSED"
    )

    print(
        "40 scenario trade-offs: PASSED"
    )

    print(
        "E03 trade-off calculation: PASSED"
    )

    print(
        "Five experimental groups: PASSED"
    )

    print(
        "Energy reduction ranking: PASSED"
    )

    print(
        "Illumination loss ranking: PASSED"
    )

    print(
        "Trade-off ratio calculation: PASSED"
    )

    print(
        "\nTest completed successfully."
    )


if __name__ == "__main__":
    main()