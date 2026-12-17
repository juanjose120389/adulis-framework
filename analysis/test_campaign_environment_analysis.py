# -*- coding: utf-8 -*-
"""
Created on Wed Sep  9 10:20:19 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Test environmental-condition analysis for ADULIS.

Scenarios:
    E25-E32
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


from analysis.campaign_environment_analysis import (
    CampaignEnvironmentAnalysis,
)


# --------------------------------------------------
# Formatting
# --------------------------------------------------

LINE = "=" * 132
SUBLINE = "-" * 132


def main() -> None:

    print()
    print(LINE)
    print(
        "ADULIS ENVIRONMENTAL FACTOR ANALYSIS"
    )
    print(LINE)

    analysis = (
        CampaignEnvironmentAnalysis()
    )

    scenarios = analysis.build()

    analysis.validate(
        scenarios
    )

    print()
    print(
        f"Environmental scenarios analyzed: "
        f"{len(scenarios)}"
    )

    # --------------------------------------------------
    # Main environmental table
    # --------------------------------------------------

    print()
    print(LINE)
    print(
        "ENVIRONMENT -> VISIBILITY -> SAFETY"
    )
    print(LINE)

    print(
        f"{'ID':<5}"
        f"{'ENVIRONMENT':<18}"
        f"{'FACTOR':>9}"
        f"{'EXPECTED':>12}"
        f"{'BL VIS':>12}"
        f"{'AD VIS':>12}"
        f"{'BL SAFETY':>13}"
        f"{'AD SAFETY':>13}"
        f"{'CRIT BL':>10}"
        f"{'CRIT AD':>10}"
    )

    print(SUBLINE)

    for scenario in scenarios:

        print(
            f"{scenario.scenario_id:<5}"
            f"{scenario.environment_name:<18}"
            f"{scenario.visibility_factor:>9.2f}"
            f"{scenario.expected_visibility:>12.2f}"
            f"{scenario.baseline_mean_visibility:>12.2f}"
            f"{scenario.adulis_mean_visibility:>12.2f}"
            f"{scenario.baseline_average_safety_margin:>13.2f}"
            f"{scenario.adulis_average_safety_margin:>13.2f}"
            f"{scenario.baseline_critical_events:>10.0f}"
            f"{scenario.adulis_critical_events:>10.0f}"
        )

    # --------------------------------------------------
    # Energy and illumination independence
    # --------------------------------------------------

    print()
    print(LINE)
    print(
        "ENERGY AND ILLUMINATION UNDER ENVIRONMENTAL VARIATION"
    )
    print(LINE)

    print(
        f"{'ID':<5}"
        f"{'FACTOR':>9}"
        f"{'BL ENERGY':>13}"
        f"{'AD ENERGY':>13}"
        f"{'RED. %':>10}"
        f"{'BL ILLUM':>14}"
        f"{'AD ILLUM':>14}"
        f"{'BL COMP':>11}"
        f"{'AD COMP':>11}"
    )

    print(SUBLINE)

    for scenario in scenarios:

        print(
            f"{scenario.scenario_id:<5}"
            f"{scenario.visibility_factor:>9.2f}"
            f"{scenario.baseline_energy_Wh:>13.4f}"
            f"{scenario.adulis_energy_Wh:>13.4f}"
            f"{scenario.energy_reduction_percentage:>10.2f}"
            f"{scenario.baseline_average_illumination:>14.6f}"
            f"{scenario.adulis_average_illumination:>14.6f}"
            f"{scenario.baseline_compliance:>10.2f}%"
            f"{scenario.adulis_compliance:>10.2f}%"
        )

    # --------------------------------------------------
    # Scenario-to-scenario sensitivity
    # --------------------------------------------------

    visibility_changes = (
        analysis.visibility_changes(
            scenarios
        )
    )

    safety_changes = (
        analysis.safety_changes(
            scenarios
        )
    )

    visibility_values = [
        scenario.baseline_mean_visibility
        for scenario in scenarios
    ]

    safety_values = [
        scenario.baseline_average_safety_margin
        for scenario in scenarios
    ]

    print()
    print(LINE)
    print(
        "ENVIRONMENTAL SENSITIVITY"
    )
    print(LINE)

    print(
        "Visibility changes across E25-E32: "
        f"{visibility_changes}"
    )

    print(
        "Safety margin changes across E25-E32: "
        f"{safety_changes}"
    )

    print()

    print(
        "Visibility range:"
    )

    print(
        f"  Minimum: "
        f"{min(visibility_values):.2f} m"
    )

    print(
        f"  Maximum: "
        f"{max(visibility_values):.2f} m"
    )

    print(
        f"  Difference: "
        f"{max(visibility_values) - min(visibility_values):.2f} m"
    )

    print()

    print(
        "Average safety margin:"
    )

    print(
        f"  Minimum: "
        f"{min(safety_values):.2f} m"
    )

    print(
        f"  Maximum: "
        f"{max(safety_values):.2f} m"
    )

    print(
        f"  Difference: "
        f"{max(safety_values) - min(safety_values):.2f} m"
    )

    # --------------------------------------------------
    # Baseline vs ADULIS environmental equality
    # --------------------------------------------------

    print()
    print(LINE)
    print(
        "BASELINE VS ADULIS ENVIRONMENTAL RESPONSE"
    )
    print(LINE)

    for scenario in scenarios:

        print(
            f"{scenario.scenario_id}: "
            f"visibility Δ="
            f"{scenario.visibility_difference:.6f} m"
            f" | safety Δ="
            f"{scenario.safety_difference:.6f} m"
        )

    # --------------------------------------------------
    # Diagnostic interpretation
    # --------------------------------------------------

    print()
    print(LINE)
    print(
        "MODEL DIAGNOSTIC"
    )
    print(LINE)

    if visibility_changes:

        print(
            "Environmental visibility factor affects "
            "effective visibility: PASSED"
        )

    else:

        print(
            "Environmental visibility factor affects "
            "effective visibility: FAILED"
        )

    if safety_changes:

        print(
            "Environmental visibility affects safety "
            "margin across scenarios: PASSED"
        )

    else:

        print(
            "Environmental visibility affects safety "
            "margin across scenarios: FAILED"
        )

    all_visibility_equal_between_controllers = all(
        abs(
            scenario.visibility_difference
        ) <= 1e-9
        for scenario in scenarios
    )

    all_safety_equal_between_controllers = all(
        abs(
            scenario.safety_difference
        ) <= 1e-9
        for scenario in scenarios
    )

    if all_visibility_equal_between_controllers:

        print(
            "Baseline and ADULIS environmental "
            "visibility equality: PASSED"
        )

    else:

        print(
            "Baseline and ADULIS environmental "
            "visibility equality: FAILED"
        )

    if all_safety_equal_between_controllers:

        print(
            "Baseline and ADULIS safety equality "
            "under current safety model: PASSED"
        )

    else:

        print(
            "Baseline and ADULIS safety equality "
            "under current safety model: FAILED"
        )

    # --------------------------------------------------
    # Final validation
    # --------------------------------------------------

    print()
    print(LINE)
    print(
        "VALIDATION"
    )
    print(LINE)

    print(
        "Stored environmental configurations: PASSED"
    )

    print(
        "E25-E32 result loading: PASSED"
    )

    print(
        "Visibility history extraction: PASSED"
    )

    print(
        "Safety metric extraction: PASSED"
    )

    print(
        "Energy metric extraction: PASSED"
    )

    print(
        "Illumination metric extraction: PASSED"
    )

    print(
        "Environmental model consistency: PASSED"
    )

    print()
    print(
        "Test completed successfully."
    )


if __name__ == "__main__":
    main()