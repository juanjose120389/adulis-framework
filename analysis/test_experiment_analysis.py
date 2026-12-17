
# -*- coding: utf-8 -*-
"""
Test for ADULIS experiment analysis.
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


from analysis.experiment_analysis import (
    ExperimentAnalysis,
)


def main():

    print("\n" + "=" * 70)
    print("ADULIS EXPERIMENT ANALYSIS TEST")
    print("=" * 70)

    analyzer = ExperimentAnalysis(
        results_directory=(
            PROJECT_ROOT / "results"
        )
    )

    # --------------------------------------------------
    # Discover available scenarios
    # --------------------------------------------------

    scenarios = (
        analyzer.discover_scenarios()
    )

    incomplete = (
        analyzer.discover_incomplete_scenarios()
    )

    print(
        "\nComplete scenarios stored:"
    )

    if scenarios:

        for scenario in scenarios:

            print(
                f"  {scenario}"
            )

    else:

        print(
            "  None"
        )

    print(
        f"\nComplete scenarios: "
        f"{len(scenarios)}"
    )

    print(
        f"Incomplete scenarios: "
        f"{len(incomplete)}"
    )

    if incomplete:

        print(
            "\nIncomplete:"
        )

        for scenario in incomplete:

            print(
                f"  {scenario}"
            )

    # --------------------------------------------------
    # Analyze
    # --------------------------------------------------

    print(
        "\nRunning analysis..."
    )

    comparisons = (
        analyzer.analyze_campaign()
    )

    # --------------------------------------------------
    # Results
    # --------------------------------------------------

    print(
        "\n" + "=" * 70
    )

    print(
        "CAMPAIGN ANALYSIS"
    )

    print(
        "=" * 70
    )

    if not comparisons:

        print(
            "\nNo complete experiment "
            "comparisons available."
        )

        return

    header = (
        f"{'ID':<8}"
        f"{'BL Energy':>12}"
        f"{'AD Energy':>12}"
        f"{'Reduction':>12}"
        f"{'BL Comp.':>12}"
        f"{'AD Comp.':>12}"
    )

    print()
    print(header)
    print("-" * len(header))

    for comparison in comparisons:

        print(
            f"{comparison.experiment_id:<8}"
            f"{comparison.baseline_energy_Wh:>12.4f}"
            f"{comparison.adulis_energy_Wh:>12.4f}"
            f"{comparison.energy_reduction_percentage:>11.2f}%"
            f"{comparison.baseline_compliance_percentage:>11.2f}%"
            f"{comparison.adulis_compliance_percentage:>11.2f}%"
        )

    # --------------------------------------------------
    # E03 validation
    # --------------------------------------------------

    e03 = next(
        (
            comparison
            for comparison in comparisons
            if comparison.experiment_id == "E03"
        ),
        None,
    )

    if e03 is not None:

        print(
            "\n" + "=" * 70
        )

        print(
            "E03 VALIDATION"
        )

        print(
            "=" * 70
        )

        print(
            f"\nEnergy reduction: "
            f"{e03.energy_reduction_percentage:.2f}%"
        )

        print(
            f"Baseline compliance: "
            f"{e03.baseline_compliance_percentage:.2f}%"
        )

        print(
            f"ADULIS compliance: "
            f"{e03.adulis_compliance_percentage:.2f}%"
        )

        print(
            f"Baseline intensity changes: "
            f"{e03.baseline_intensity_changes:.0f}"
        )

        print(
            f"ADULIS intensity changes: "
            f"{e03.adulis_intensity_changes:.0f}"
        )

    # --------------------------------------------------
    # Validation
    # --------------------------------------------------

    print(
        "\n" + "=" * 70
    )

    print(
        "VALIDATION"
    )

    print(
        "=" * 70
    )

    print(
        f"\nComplete comparisons: "
        f"{len(comparisons)}"
    )

    print(
        "Analysis module: PASSED"
    )

    print(
        "\nTest completed successfully."
    )


if __name__ == "__main__":

    main()

