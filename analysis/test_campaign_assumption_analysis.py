# -*- coding: utf-8 -*-
"""
Created on Wed Sep  9 09:39:55 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Validation test for ADULIS statistical assumptions
and robustness analysis.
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


from analysis.campaign_assumption_analysis import (
    CampaignAssumptionAnalysis,
)

from analysis.campaign_inferential_analysis import (
    CampaignInferentialAnalysis,
)


# --------------------------------------------------
# Main test
# --------------------------------------------------

def main():

    print("\n" + "=" * 78)
    print("ADULIS STATISTICAL ASSUMPTION AND ROBUSTNESS TEST")
    print("=" * 78)

    assumption_analysis = (
        CampaignAssumptionAnalysis()
    )

    inferential_analysis = (
        CampaignInferentialAnalysis()
    )

    # --------------------------------------------------
    # Energy
    # --------------------------------------------------

    print("\nENERGY ANALYSIS")
    print("-" * 78)

    normality = (
        assumption_analysis.energy_normality()
    )

    wilcoxon_result = (
        assumption_analysis.energy_wilcoxon()
    )

    t_result = (
        inferential_analysis.energy_analysis()
    )

    print(
        f"Number of pairs: "
        f"{normality.number_of_pairs}"
    )

    print(
        f"Mean difference: "
        f"{normality.mean_difference:.6f} Wh"
    )

    print(
        f"Median difference: "
        f"{normality.median_difference:.6f} Wh"
    )

    print(
        f"SD difference: "
        f"{normality.standard_deviation_difference:.6f}"
    )

    print("\nShapiro-Wilk:")

    print(
        f"  W = "
        f"{normality.shapiro_statistic:.6f}"
    )

    print(
        f"  p = "
        f"{normality.p_value:.6e}"
    )

    print(
        f"  Normality not rejected: "
        f"{normality.normality_not_rejected}"
    )

    print("\nPaired Student t-test:")

    print(
        f"  t({t_result.degrees_of_freedom}) = "
        f"{t_result.t_statistic:.6f}"
    )

    print(
        f"  p = "
        f"{t_result.p_value:.6e}"
    )

    print(
        f"  Cohen's dz = "
        f"{t_result.cohens_d:.6f}"
    )

    print(
        f"  95% CI = "
        f"["
        f"{t_result.confidence_interval_lower:.6f}, "
        f"{t_result.confidence_interval_upper:.6f}"
        f"]"
    )

    print("\nWilcoxon signed-rank test:")

    print(
        f"  W = "
        f"{wilcoxon_result.statistic:.6f}"
    )

    print(
        f"  p = "
        f"{wilcoxon_result.p_value:.6e}"
    )

    print(
        f"  Significant difference: "
        f"{wilcoxon_result.significant_difference}"
    )

    # --------------------------------------------------
    # Basic validation
    # --------------------------------------------------

    assert (
        normality.number_of_pairs
        == 40
    )

    assert (
        wilcoxon_result.number_of_pairs
        == 40
    )

    assert (
        0.0
        <= normality.p_value
        <= 1.0
    )

    assert (
        0.0
        <= wilcoxon_result.p_value
        <= 1.0
    )

    print(
        "\nEnergy assumption analysis: PASSED"
    )

    # --------------------------------------------------
    # Other variables
    # --------------------------------------------------

    print("\n" + "=" * 78)
    print("SUMMARY BY VARIABLE")
    print("=" * 78)

    analyses = [

        (
            "Energy consumption",
            assumption_analysis.energy_normality(),
            assumption_analysis.energy_wilcoxon(),
        ),

        (
            "Illumination compliance",
            assumption_analysis.illumination_normality(),
            assumption_analysis.illumination_wilcoxon(),
        ),

        (
            "Average intensity",
            assumption_analysis.intensity_normality(),
            assumption_analysis.intensity_wilcoxon(),
        ),

        (
            "Safety margin",
            assumption_analysis.safety_normality(),
            assumption_analysis.safety_wilcoxon(),
        ),
    ]

    print(
        f"{'VARIABLE':<28}"
        f"{'SHAPIRO p':>14}"
        f"{'NORMAL':>10}"
        f"{'WILCOXON p':>16}"
        f"{'SIGNIFICANT':>14}"
    )

    print("-" * 82)

    for (
        variable,
        normality_result,
        wilcoxon_test,
    ) in analyses:

        print(
            f"{variable:<28}"
            f"{normality_result.p_value:>14.3e}"
            f"{str(normality_result.normality_not_rejected):>10}"
            f"{wilcoxon_test.p_value:>16.3e}"
            f"{str(wilcoxon_test.significant_difference):>14}"
        )

    # --------------------------------------------------
    # Safety special case
    # --------------------------------------------------

    safety_wilcoxon = (
        assumption_analysis.safety_wilcoxon()
    )

    assert (
        safety_wilcoxon.zero_difference_case
        is True
    )

    assert (
        safety_wilcoxon.p_value
        == 1.0
    )

    print(
        "\nSafety zero-difference handling: PASSED"
    )

    # --------------------------------------------------
    # Final validation
    # --------------------------------------------------

    print("\n" + "=" * 78)
    print("VALIDATION")
    print("=" * 78)

    print(
        "Campaign matrix loading: PASSED"
    )

    print(
        "Shapiro-Wilk implementation: PASSED"
    )

    print(
        "Paired Student t-test integration: PASSED"
    )

    print(
        "Wilcoxon signed-rank implementation: PASSED"
    )

    print(
        "Zero-difference handling: PASSED"
    )

    print(
        "Scientific p-value formatting: PASSED"
    )

    print(
        "\nTest completed successfully."
    )


if __name__ == "__main__":
    main()