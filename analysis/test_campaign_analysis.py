# -*- coding: utf-8 -*-
"""
Created on Tue Sep  8 08:10:21 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Test for the ADULIS campaign analysis module.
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


# --------------------------------------------------
# Analysis import
# --------------------------------------------------

from analysis.campaign_analysis import (
    CampaignAnalyzer,
)


# --------------------------------------------------
# Main
# --------------------------------------------------

def main() -> None:

    print(
        "\n"
        + "=" * 70
    )

    print(
        "ADULIS CAMPAIGN ANALYSIS TEST"
    )

    print(
        "=" * 70
    )

    analyzer = CampaignAnalyzer()

    # --------------------------------------------------
    # Analyze campaign
    # --------------------------------------------------

    print(
        "\nAnalyzing stored results..."
    )

    comparisons = (
        analyzer.analyze_all()
    )

    # --------------------------------------------------
    # Validation
    # --------------------------------------------------

    print(
        "\n"
        + "=" * 70
    )

    print(
        "VALIDATION"
    )

    print(
        "=" * 70
    )

    if len(comparisons) != 40:

        raise AssertionError(
            "Expected 40 scenario comparisons."
        )

    print(
        "40 scenario comparisons: PASSED"
    )

    # --------------------------------------------------
    # Validate E03
    # --------------------------------------------------

    e03 = next(
        item
        for item in comparisons
        if item.scenario_id == "E03"
    )

    print(
        "\nE03 validation:"
    )

    print(
        f"  Energy reduction: "
        f"{e03.energy_reduction_percentage:.2f}%"
    )

    print(
        f"  Baseline compliance: "
        f"{e03.baseline_illumination_compliance:.2f}%"
    )

    print(
        f"  ADULIS compliance: "
        f"{e03.adulis_illumination_compliance:.2f}%"
    )

    print(
        f"  Baseline intensity changes: "
        f"{e03.baseline_intensity_changes:.0f}"
    )

    print(
        f"  ADULIS intensity changes: "
        f"{e03.adulis_intensity_changes:.0f}"
    )

    # --------------------------------------------------
    # Expected E03 values
    # --------------------------------------------------

    assert round(
        e03.energy_reduction_percentage,
        2,
    ) == 15.06

    assert round(
        e03.baseline_illumination_compliance,
        2,
    ) == 49.18

    assert round(
        e03.adulis_illumination_compliance,
        2,
    ) == 40.98

    assert (
        e03.baseline_intensity_changes
        == 8.0
    )

    assert (
        e03.adulis_intensity_changes
        == 160.0
    )

    print(
        "E03 metrics: PASSED"
    )

    # --------------------------------------------------
    # Summary
    # --------------------------------------------------

    summary = analyzer.summarize(
        comparisons
    )

    print(
        "\n"
        + "=" * 70
    )

    print(
        "CAMPAIGN SUMMARY"
    )

    print(
        "=" * 70
    )

    print(
        f"Scenarios analyzed: "
        f"{int(summary['number_of_scenarios'])}"
    )

    print(
        f"Average energy reduction: "
        f"{summary['average_energy_reduction']:.2f}%"
    )

    print(
        f"Average Baseline compliance: "
        f"{summary['average_baseline_compliance']:.2f}%"
    )

    print(
        f"Average ADULIS compliance: "
        f"{summary['average_adulis_compliance']:.2f}%"
    )

    # --------------------------------------------------
    # Final validation
    # --------------------------------------------------

    print(
        "\n"
        + "=" * 70
    )

    print(
        "ANALYSIS VALIDATION"
    )

    print(
        "=" * 70
    )

    print(
        "JSON loading: PASSED"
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
        "Campaign summary: PASSED"
    )

    print(
        "\nTest completed successfully."
    )


if __name__ == "__main__":
    main()

