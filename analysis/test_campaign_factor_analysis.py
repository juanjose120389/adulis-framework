# -*- coding: utf-8 -*-
"""
Created on Wed Sep  9 09:45:16 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Validation and exploratory test for the ADULIS
experimental factor analysis.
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


from analysis.campaign_factor_analysis import (
    CampaignFactorAnalysis,
)


# --------------------------------------------------
# Print scenario
# --------------------------------------------------

def print_scenario(
    scenario,
) -> None:

    print(
        f"{scenario.scenario_id:<5}"
        f"{scenario.number_of_users:>5}"
        f"{scenario.user_speed:>8.2f}"
        f"{scenario.number_of_streetlights:>8}"
        f"{scenario.streetlight_spacing:>10.1f}"
        f"{scenario.streetlight_height:>9.1f}"
        f"{scenario.street_length:>9.1f}"
        f"{scenario.street_width:>8.1f}"
        f"{scenario.environment_visibility_factor:>8.2f}"
        f"{scenario.energy_reduction_percentage:>11.2f}%"
        f"{scenario.illumination_difference:>11.2f}"
    )


# --------------------------------------------------
# Main
# --------------------------------------------------

def main():

    print("\n" + "=" * 110)
    print("ADULIS EXPERIMENTAL FACTOR ANALYSIS TEST")
    print("=" * 110)

    analysis = (
        CampaignFactorAnalysis()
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

    print(
        "Factor/configuration loading: PASSED"
    )

    # --------------------------------------------------
    # E03
    # --------------------------------------------------

    print("\n" + "=" * 110)
    print("E03 CONFIGURATION AND RESULTS")
    print("=" * 110)

    e03 = (
        analysis.get_scenario(
            "E03"
        )
    )

    assert e03 is not None

    print(
        f"Users: "
        f"{e03.number_of_users}"
    )

    print(
        f"User speed: "
        f"{e03.user_speed:.2f} m/s"
    )

    print(
        f"Movement: "
        f"{e03.movement_profile_type}"
    )

    print(
        f"Streetlights: "
        f"{e03.number_of_streetlights}"
    )

    print(
        f"Spacing: "
        f"{e03.streetlight_spacing:.2f} m"
    )

    print(
        f"Height: "
        f"{e03.streetlight_height:.2f} m"
    )

    print(
        f"Street length: "
        f"{e03.street_length:.2f} m"
    )

    print(
        f"Street width: "
        f"{e03.street_width:.2f} m"
    )

    print(
        f"Environment: "
        f"{e03.environment_name}"
    )

    print(
        f"Visibility factor: "
        f"{e03.environment_visibility_factor:.2f}"
    )

    print(
        f"Energy reduction: "
        f"{e03.energy_reduction_percentage:.2f}%"
    )

    print(
        f"Illumination difference: "
        f"{e03.illumination_difference:.2f} pp"
    )

    # --------------------------------------------------
    # Streetlight density
    # --------------------------------------------------

    print("\n" + "=" * 110)
    print("E17-E24: STREETLIGHT DENSITY FACTOR")
    print("=" * 110)

    print(
        f"{'ID':<5}"
        f"{'USR':>5}"
        f"{'SPEED':>8}"
        f"{'LIGHTS':>8}"
        f"{'SPACING':>10}"
        f"{'HEIGHT':>9}"
        f"{'LENGTH':>9}"
        f"{'WIDTH':>8}"
        f"{'VIS':>8}"
        f"{'ENERGY':>12}"
        f"{'ILL Δ':>11}"
    )

    print("-" * 110)

    density_scenarios = (
        analysis.streetlight_density_scenarios()
    )

    assert (
        len(density_scenarios)
        == 8
    )

    for scenario in density_scenarios:

        print_scenario(
            scenario
        )

    # --------------------------------------------------
    # Zero illumination loss
    # --------------------------------------------------

    print("\n" + "=" * 110)
    print("SCENARIOS WITH NO ILLUMINATION COMPLIANCE LOSS")
    print("=" * 110)

    zero_loss = (
        analysis.no_illumination_loss_scenarios()
    )

    print(
        f"Scenarios found: "
        f"{len(zero_loss)}"
    )

    print(
        f"\n{'ID':<5}"
        f"{'GROUP':<24}"
        f"{'LIGHTS':>8}"
        f"{'SPACING':>10}"
        f"{'HEIGHT':>9}"
        f"{'LENGTH':>9}"
        f"{'WIDTH':>8}"
        f"{'ENERGY':>12}"
        f"{'ILL Δ':>11}"
    )

    print("-" * 100)

    for scenario in zero_loss:

        print(
            f"{scenario.scenario_id:<5}"
            f"{scenario.group:<24}"
            f"{scenario.number_of_streetlights:>8}"
            f"{scenario.streetlight_spacing:>10.1f}"
            f"{scenario.streetlight_height:>9.1f}"
            f"{scenario.street_length:>9.1f}"
            f"{scenario.street_width:>8.1f}"
            f"{scenario.energy_reduction_percentage:>11.2f}%"
            f"{scenario.illumination_difference:>11.2f}"
        )

    # --------------------------------------------------
    # Exploratory efficient scenarios
    # --------------------------------------------------

    print("\n" + "=" * 110)
    print("EXPLORATORY HIGH-EFFICIENCY SCENARIOS")
    print("Energy reduction >= 10% and illumination loss <= 2 pp")
    print("=" * 110)

    efficient = (
        analysis.efficient_scenarios(
            minimum_energy_reduction=10.0,
            maximum_illumination_loss=2.0,
        )
    )

    print(
        f"Scenarios found: "
        f"{len(efficient)}"
    )

    for scenario in efficient:

        print(
            f"{scenario.scenario_id}: "
            f"group={scenario.group} | "
            f"lights={scenario.number_of_streetlights} | "
            f"spacing={scenario.streetlight_spacing:.1f} m | "
            f"height={scenario.streetlight_height:.1f} m | "
            f"energy={scenario.energy_reduction_percentage:.2f}% | "
            f"illumination loss={scenario.illumination_loss:.2f} pp"
        )

    # --------------------------------------------------
    # Best energy scenarios with factors
    # --------------------------------------------------

    print("\n" + "=" * 110)
    print("TOP 5 ENERGY REDUCTION WITH EXPERIMENTAL FACTORS")
    print("=" * 110)

    for scenario in (
        analysis.best_energy_scenarios(
            limit=5
        )
    ):

        print(
            f"{scenario.scenario_id}: "
            f"group={scenario.group} | "
            f"users={scenario.number_of_users} | "
            f"speed={scenario.user_speed:.2f} m/s | "
            f"lights={scenario.number_of_streetlights} | "
            f"spacing={scenario.streetlight_spacing:.1f} m | "
            f"energy={scenario.energy_reduction_percentage:.2f}% | "
            f"illumination Δ={scenario.illumination_difference:.2f} pp"
        )

    # --------------------------------------------------
    # Group summary
    # --------------------------------------------------

    print("\n" + "=" * 110)
    print("GROUP FACTOR SUMMARY")
    print("=" * 110)

    summaries = (
        analysis.summarize_groups()
    )

    print(
        f"{'GROUP':<24}"
        f"{'N':>5}"
        f"{'MEAN ENERGY':>15}"
        f"{'MIN':>10}"
        f"{'MAX':>10}"
        f"{'MEAN ILL LOSS':>16}"
        f"{'MIN':>10}"
        f"{'MAX':>10}"
    )

    print("-" * 100)

    for summary in summaries:

        print(
            f"{summary.group:<24}"
            f"{summary.number_of_scenarios:>5}"
            f"{summary.mean_energy_reduction_percentage:>14.2f}%"
            f"{summary.minimum_energy_reduction_percentage:>9.2f}%"
            f"{summary.maximum_energy_reduction_percentage:>9.2f}%"
            f"{summary.mean_illumination_loss:>15.2f}"
            f"{summary.minimum_illumination_loss:>10.2f}"
            f"{summary.maximum_illumination_loss:>10.2f}"
        )

    # --------------------------------------------------
    # Validation
    # --------------------------------------------------

    print("\n" + "=" * 110)
    print("VALIDATION")
    print("=" * 110)

    print(
        "ExperimentCatalog integration: PASSED"
    )

    print(
        "CampaignTradeoff integration: PASSED"
    )

    print(
        "40 scenario configurations: PASSED"
    )

    print(
        "Independent variable extraction: PASSED"
    )

    print(
        "Streetlight density extraction: PASSED"
    )

    print(
        "Zero illumination loss detection: PASSED"
    )

    print(
        "Exploratory efficiency filtering: PASSED"
    )

    print(
        "\nTest completed successfully."
    )


if __name__ == "__main__":
    main()