# -*- coding: utf-8 -*-
"""
Created on Wed Sep  9 11:06:18 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Inferential statistical analysis of the ADULIS campaign.

The analysis compares Baseline and ADULIS across the
40 paired experimental scenarios.

Statistical procedures:

- Shapiro-Wilk test on paired differences
- Paired Student t-test
- Wilcoxon signed-rank test
- Cohen's dz effect size

Differences are defined as:

    ADULIS - Baseline
"""

import json
import sys
from pathlib import Path

from statistics import mean, stdev

from scipy.stats import (
    shapiro,
    ttest_rel,
    wilcoxon,
)


# ============================================================
# Project root
# ============================================================

PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent
)

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(
        0,
        str(PROJECT_ROOT)
    )


# ============================================================
# Imports
# ============================================================

from analysis.campaign_statistical_analysis import (
    CampaignStatisticalAnalysis,
)


# ============================================================
# Unique computational configurations
# ============================================================

COMPUTATIONAL_CONFIG_FIELDS = (
    "street_length",
    "street_width",
    "number_of_streetlights",
    "streetlight_spacing",
    "streetlight_height",
    "number_of_users",
    "user_speed",
    "time_step",
    "duration",
    "user_initial_margin",
    "movement_profile_type",
    "environment_visibility_factor",
)


def load_baseline_config(
    results_root: Path,
    scenario_id: str,
) -> dict:
    """
    Load the stored Baseline configuration for one scenario.

    The environment display name is deliberately excluded from
    the computational signature because the simulation uses the
    numerical visibility factor for calculations.
    """

    path = (
        Path(results_root)
        / scenario_id
        / f"{scenario_id}-BL.json"
    )

    if not path.exists():
        raise FileNotFoundError(
            f"Result not found: {path}"
        )

    with path.open(
        "r",
        encoding="utf-8",
    ) as file:
        data = json.load(
            file
        )

    config = data.get(
        "config"
    )

    if not isinstance(
        config,
        dict,
    ):
        raise ValueError(
            f"{scenario_id}: stored configuration "
            "not found."
        )

    return config


def computational_signature(
    config: dict,
) -> tuple:
    """
    Build a deterministic signature from fields that affect the
    simulated experimental configuration.
    """

    missing = [
        field
        for field in COMPUTATIONAL_CONFIG_FIELDS
        if field not in config
    ]

    if missing:
        raise ValueError(
            "Missing computational configuration fields: "
            + ", ".join(
                missing
            )
        )

    return tuple(
        config[
            field
        ]
        for field in COMPUTATIONAL_CONFIG_FIELDS
    )


def deduplicate_comparisons(
    comparisons,
    results_root: Path,
):
    """
    Keep one representative of each unique computational
    configuration.

    Scenario IDs remain unique in the descriptive 40-scenario
    campaign. Deduplication is used only for the global
    inferential analysis so repeated reference configurations
    are not treated as independent paired observations.
    """

    unique_comparisons = []
    representative_by_signature = {}
    duplicate_map = {}

    for comparison in comparisons:

        config = load_baseline_config(
            results_root,
            comparison.scenario_id,
        )

        signature = computational_signature(
            config
        )

        if signature in representative_by_signature:

            representative = (
                representative_by_signature[
                    signature
                ]
            )

            duplicate_map[
                comparison.scenario_id
            ] = representative

            continue

        representative_by_signature[
            signature
        ] = comparison.scenario_id

        unique_comparisons.append(
            comparison
        )

    return (
        unique_comparisons,
        duplicate_map,
    )


# ============================================================
# Effect size
# ============================================================

def calculate_cohens_dz(
    differences,
) -> float:
    """
    Calculate Cohen's dz for paired observations.
    """

    if len(differences) < 2:
        return 0.0

    difference_sd = stdev(
        differences
    )

    if difference_sd == 0.0:
        return 0.0

    return (
        mean(differences)
        / difference_sd
    )


# ============================================================
# Analyze one paired metric
# ============================================================

def analyze_metric(
    name,
    baseline_values,
    adulis_values,
):
    """
    Perform inferential analysis for one metric.
    """

    differences = [
        adulis - baseline
        for baseline, adulis
        in zip(
            baseline_values,
            adulis_values,
        )
    ]

    print()
    print("=" * 80)
    print(name)
    print("=" * 80)

    print(
        f"Number of paired unique configurations: "
        f"{len(differences)}"
    )

    print(
        f"Baseline mean: "
        f"{mean(baseline_values):.6f}"
    )

    print(
        f"ADULIS mean: "
        f"{mean(adulis_values):.6f}"
    )

    print(
        f"Mean difference (AD - BL): "
        f"{mean(differences):.6f}"
    )

    print(
        f"Minimum difference: "
        f"{min(differences):.6f}"
    )

    print(
        f"Maximum difference: "
        f"{max(differences):.6f}"
    )

    # --------------------------------------------------------
    # Shapiro-Wilk
    # --------------------------------------------------------

    shapiro_result = shapiro(
        differences
    )

    print()
    print("Shapiro-Wilk normality test")

    print(
        f"W = "
        f"{shapiro_result.statistic:.6f}"
    )

    print(
        f"p = "
        f"{shapiro_result.pvalue:.10f}"
    )

    if shapiro_result.pvalue >= 0.05:

        print(
            "Interpretation: normality not rejected."
        )

    else:

        print(
            "Interpretation: normality rejected."
        )

    # --------------------------------------------------------
    # Paired t-test
    # --------------------------------------------------------

    t_result = ttest_rel(
        adulis_values,
        baseline_values,
    )

    print()
    print("Paired Student t-test")

    print(
        f"t = "
        f"{t_result.statistic:.6f}"
    )

    print(
        f"p = "
        f"{t_result.pvalue:.10e}"
    )

    # --------------------------------------------------------
    # Cohen's dz
    # --------------------------------------------------------

    cohens_dz = calculate_cohens_dz(
        differences
    )

    print(
        f"Cohen's dz = "
        f"{cohens_dz:.6f}"
    )

    # --------------------------------------------------------
    # Wilcoxon
    # --------------------------------------------------------

    nonzero_differences = [
        difference
        for difference in differences
        if difference != 0.0
    ]

    print()
    print("Wilcoxon signed-rank test")

    if not nonzero_differences:

        print(
            "All paired differences are zero."
        )

        wilcoxon_statistic = 0.0
        wilcoxon_pvalue = 1.0

    else:

        wilcoxon_result = wilcoxon(
            differences,
            zero_method="wilcox",
            alternative="two-sided",
        )

        wilcoxon_statistic = (
            wilcoxon_result.statistic
        )

        wilcoxon_pvalue = (
            wilcoxon_result.pvalue
        )

        print(
            f"W = "
            f"{wilcoxon_statistic:.6f}"
        )

        print(
            f"p = "
            f"{wilcoxon_pvalue:.10e}"
        )

    # --------------------------------------------------------
    # Direction
    # --------------------------------------------------------

    negative = sum(
        1
        for difference in differences
        if difference < 0.0
    )

    zero = sum(
        1
        for difference in differences
        if difference == 0.0
    )

    positive = sum(
        1
        for difference in differences
        if difference > 0.0
    )

    print()
    print("Difference direction")

    print(
        f"ADULIS < Baseline: {negative}"
    )

    print(
        f"ADULIS = Baseline: {zero}"
    )

    print(
        f"ADULIS > Baseline: {positive}"
    )

    return {
        "metric": name,
        "mean_difference": mean(
            differences
        ),
        "shapiro_p": (
            shapiro_result.pvalue
        ),
        "t_statistic": (
            t_result.statistic
        ),
        "t_pvalue": (
            t_result.pvalue
        ),
        "cohens_dz": cohens_dz,
        "wilcoxon_statistic": (
            wilcoxon_statistic
        ),
        "wilcoxon_pvalue": (
            wilcoxon_pvalue
        ),
        "negative": negative,
        "zero": zero,
        "positive": positive,
    }


# ============================================================
# Main
# ============================================================

def main():

    print()
    print("=" * 80)
    print("ADULIS CAMPAIGN INFERENTIAL ANALYSIS")
    print("=" * 80)

    analysis = (
        CampaignStatisticalAnalysis()
    )

    all_comparisons = (
        analysis.build_comparisons()
    )

    if len(all_comparisons) != 40:

        raise AssertionError(
            "Expected exactly 40 paired scenarios."
        )

    results_root = (
        analysis.matrix_builder.results_root
    )

    print(
        f"Results root: {results_root}"
    )

    comparisons, duplicate_map = (
        deduplicate_comparisons(
            all_comparisons,
            results_root,
        )
    )

    print()
    print("=" * 80)
    print("INFERENTIAL SAMPLE DEFINITION")
    print("=" * 80)

    print(
        "Descriptive campaign scenarios: "
        f"{len(all_comparisons)}"
    )

    print(
        "Unique computational configurations: "
        f"{len(comparisons)}"
    )

    print(
        "Repeated reference scenarios excluded "
        "from global inference: "
        f"{len(duplicate_map)}"
    )

    if duplicate_map:

        print()
        print("Duplicate -> retained representative")

        for duplicate, representative in (
            duplicate_map.items()
        ):

            print(
                f"  {duplicate} -> {representative}"
            )

    # --------------------------------------------------------
    # Energy
    # --------------------------------------------------------

    energy_baseline = [
        comparison.baseline_energy_Wh
        for comparison in comparisons
    ]

    energy_adulis = [
        comparison.adulis_energy_Wh
        for comparison in comparisons
    ]

    # --------------------------------------------------------
    # Illumination
    # --------------------------------------------------------

    illumination_baseline = [
        comparison.baseline_illumination_compliance
        for comparison in comparisons
    ]

    illumination_adulis = [
        comparison.adulis_illumination_compliance
        for comparison in comparisons
    ]

    # --------------------------------------------------------
    # Average intensity
    # --------------------------------------------------------

    intensity_baseline = [
        comparison.baseline_average_intensity
        for comparison in comparisons
    ]

    intensity_adulis = [
        comparison.adulis_average_intensity
        for comparison in comparisons
    ]

    # --------------------------------------------------------
    # Safety margin
    # --------------------------------------------------------

    safety_baseline = [
        comparison.baseline_safety_margin
        for comparison in comparisons
    ]

    safety_adulis = [
        comparison.adulis_safety_margin
        for comparison in comparisons
    ]

    # --------------------------------------------------------
    # Critical event percentage
    # --------------------------------------------------------

    critical_percentage_baseline = [
        comparison.baseline_critical_event_percentage
        for comparison in comparisons
    ]

    critical_percentage_adulis = [
        comparison.adulis_critical_event_percentage
        for comparison in comparisons
    ]

    # --------------------------------------------------------
    # Critical event count
    # Secondary analysis
    # --------------------------------------------------------

    critical_events_baseline = [
        comparison.baseline_critical_visibility_events
        for comparison in comparisons
    ]

    critical_events_adulis = [
        comparison.adulis_critical_visibility_events
        for comparison in comparisons
    ]

    # --------------------------------------------------------
    # Run analyses
    # --------------------------------------------------------

    results = []

    results.append(
        analyze_metric(
            "TOTAL ENERGY (Wh)",
            energy_baseline,
            energy_adulis,
        )
    )

    results.append(
        analyze_metric(
            "ILLUMINATION REFERENCE COMPLIANCE (%)",
            illumination_baseline,
            illumination_adulis,
        )
    )

    results.append(
        analyze_metric(
            "AVERAGE LIGHTING INTENSITY",
            intensity_baseline,
            intensity_adulis,
        )
    )

    results.append(
        analyze_metric(
            "AVERAGE SAFETY MARGIN (m)",
            safety_baseline,
            safety_adulis,
        )
    )

    results.append(
        analyze_metric(
            "CRITICAL VISIBILITY EVENT PERCENTAGE",
            critical_percentage_baseline,
            critical_percentage_adulis,
        )
    )

    results.append(
        analyze_metric(
            "CRITICAL VISIBILITY EVENTS - COUNT",
            critical_events_baseline,
            critical_events_adulis,
        )
    )

    # --------------------------------------------------------
    # Final summary
    # --------------------------------------------------------

    print()
    print("=" * 110)
    print("INFERENTIAL ANALYSIS SUMMARY - UNIQUE CONFIGURATIONS")
    print("=" * 110)

    print(
        f"{'METRIC':<42}"
        f"{'MEAN DIFF':>14}"
        f"{'SHAPIRO p':>14}"
        f"{'t-test p':>14}"
        f"{'WILCOXON p':>14}"
        f"{'dz':>12}"
    )

    print("-" * 110)

    for result in results:

        print(
            f"{result['metric']:<42}"
            f"{result['mean_difference']:>14.6f}"
            f"{result['shapiro_p']:>14.6f}"
            f"{result['t_pvalue']:>14.3e}"
            f"{result['wilcoxon_pvalue']:>14.3e}"
            f"{result['cohens_dz']:>12.4f}"
        )

    print()
    print(
        "Analysis completed successfully."
    )


if __name__ == "__main__":
    main()