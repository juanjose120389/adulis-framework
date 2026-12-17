# -*- coding: utf-8 -*-
"""
Created on Thu Sep 10 09:35:23 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Trade-off analysis for the Context-Aware ADULIS study.

The analysis compares:

    BL
    AD
    CTX20
    CTX40
    CTX60

across six environmental visibility conditions.

Main questions:

1. How much energy does each contextual strategy save
   relative to Baseline?

2. How much additional energy does contextual adaptation
   require relative to proximity-only ADULIS?

3. How much of the illumination-performance difference
   between ADULIS and Baseline is recovered?

4. How much of the visibility-reaction margin difference
   between ADULIS and Baseline is recovered?

5. How many modeled critical-margin events are reduced?

Results are exported to CSV for later use in the article.
"""

import csv
import json

from pathlib import Path
from statistics import mean


# ============================================================
# Project paths
# ============================================================

PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent
)

RESULTS_DIRECTORY = (
    PROJECT_ROOT
    / "results_context"
)

OUTPUT_DIRECTORY = (
    PROJECT_ROOT
    / "analysis"
    / "context_results"
)

OUTPUT_DIRECTORY.mkdir(
    parents=True,
    exist_ok=True,
)


# ============================================================
# Experimental definition
# ============================================================

SCENARIO_IDS = (
    "C01",
    "C02",
    "C03",
    "C04",
    "C05",
    "C06",
)

STRATEGY_IDS = (
    "BL",
    "AD",
    "CTX20",
    "CTX40",
    "CTX60",
)

CONTEXT_STRATEGIES = (
    "CTX20",
    "CTX40",
    "CTX60",
)


# ============================================================
# Load result
# ============================================================

def load_result(
    scenario_id,
    strategy_id,
):
    """
    Load one stored experiment result.
    """

    experiment_id = (
        f"{scenario_id}-"
        f"{strategy_id}"
    )

    file_path = (
        RESULTS_DIRECTORY
        / scenario_id
        / f"{experiment_id}.json"
    )

    if not file_path.exists():

        raise FileNotFoundError(
            f"Result not found: "
            f"{file_path}"
        )

    with file_path.open(
        "r",
        encoding="utf-8",
    ) as file:

        return json.load(file)


# ============================================================
# Extract metrics
# ============================================================

def extract_metrics(
    data,
):
    """
    Extract the metrics required for the trade-off analysis.
    """

    config = (
        data["config"]
    )

    metrics = (
        data["metrics"]
    )

    energy = (
        metrics[
            "energy"
        ][
            "total_energy_Wh"
        ]
    )

    illumination = (
        metrics[
            "illumination"
        ][
            "reference_compliance_percentage"
        ]
    )

    margin = (
        metrics[
            "safety"
        ][
            "average_safety_margin"
        ]
    )

    critical_events = (
        metrics[
            "safety"
        ][
            "critical_visibility_events"
        ]
    )

    average_intensity = (
        metrics[
            "control"
        ][
            "average_intensity"
        ]
    )

    return {
        "environment_visibility_factor": (
            config[
                "environment_visibility_factor"
            ]
        ),
        "energy_Wh": energy,
        "illumination_attainment_pct": (
            illumination
        ),
        "average_margin_m": margin,
        "critical_events": critical_events,
        "average_intensity": average_intensity,
    }


# ============================================================
# Percentage helper
# ============================================================

def percentage(
    numerator,
    denominator,
):
    """
    Safe percentage calculation.
    """

    if abs(denominator) < 1e-12:
        return 0.0

    return (
        numerator
        / denominator
        * 100.0
    )


# ============================================================
# Build raw result table
# ============================================================

def build_raw_table():
    """
    Build one row for every experimental run.
    """

    rows = []

    for scenario_id in SCENARIO_IDS:

        for strategy_id in STRATEGY_IDS:

            data = (
                load_result(
                    scenario_id,
                    strategy_id,
                )
            )

            values = (
                extract_metrics(
                    data
                )
            )

            row = {
                "scenario_id": scenario_id,
                "strategy_id": strategy_id,
                **values,
            }

            rows.append(
                row
            )

    return rows


# ============================================================
# Build contextual trade-off table
# ============================================================

def build_tradeoff_table():
    """
    Compare each Context-Aware ADULIS strategy
    against BL and AD.

    Recovery percentages are interpreted as follows:

    0%:
        no recovery relative to AD.

    100%:
        reaches the corresponding BL value.

    >100%:
        exceeds BL for that modeled indicator.
    """

    rows = []

    for scenario_id in SCENARIO_IDS:

        baseline = (
            extract_metrics(
                load_result(
                    scenario_id,
                    "BL",
                )
            )
        )

        adulis = (
            extract_metrics(
                load_result(
                    scenario_id,
                    "AD",
                )
            )
        )

        baseline_energy = (
            baseline[
                "energy_Wh"
            ]
        )

        adulis_energy = (
            adulis[
                "energy_Wh"
            ]
        )

        original_energy_saving = (
            baseline_energy
            - adulis_energy
        )

        for strategy_id in CONTEXT_STRATEGIES:

            context = (
                extract_metrics(
                    load_result(
                        scenario_id,
                        strategy_id,
                    )
                )
            )

            context_energy = (
                context[
                    "energy_Wh"
                ]
            )

            # -----------------------------------------------
            # Energy
            # -----------------------------------------------

            energy_saving_vs_baseline_pct = (
                percentage(
                    baseline_energy
                    - context_energy,
                    baseline_energy,
                )
            )

            energy_penalty_vs_adulis_pct = (
                percentage(
                    context_energy
                    - adulis_energy,
                    adulis_energy,
                )
            )

            energy_saving_retained_pct = (
                percentage(
                    baseline_energy
                    - context_energy,
                    original_energy_saving,
                )
            )

            # -----------------------------------------------
            # Illumination recovery
            # -----------------------------------------------

            illumination_difference = (
                baseline[
                    "illumination_attainment_pct"
                ]
                - adulis[
                    "illumination_attainment_pct"
                ]
            )

            illumination_recovery = (
                context[
                    "illumination_attainment_pct"
                ]
                - adulis[
                    "illumination_attainment_pct"
                ]
            )

            illumination_recovery_pct = (
                percentage(
                    illumination_recovery,
                    illumination_difference,
                )
            )

            # -----------------------------------------------
            # Margin recovery
            # -----------------------------------------------

            margin_difference = (
                baseline[
                    "average_margin_m"
                ]
                - adulis[
                    "average_margin_m"
                ]
            )

            margin_recovery = (
                context[
                    "average_margin_m"
                ]
                - adulis[
                    "average_margin_m"
                ]
            )

            margin_recovery_pct = (
                percentage(
                    margin_recovery,
                    margin_difference,
                )
            )

            # -----------------------------------------------
            # Critical-event recovery
            # -----------------------------------------------

            critical_difference = (
                adulis[
                    "critical_events"
                ]
                - baseline[
                    "critical_events"
                ]
            )

            critical_reduction = (
                adulis[
                    "critical_events"
                ]
                - context[
                    "critical_events"
                ]
            )

            critical_recovery_pct = (
                percentage(
                    critical_reduction,
                    critical_difference,
                )
            )

            row = {
                "scenario_id": scenario_id,
                "strategy_id": strategy_id,

                "environment_visibility_factor": (
                    context[
                        "environment_visibility_factor"
                    ]
                ),

                "baseline_energy_Wh": (
                    baseline_energy
                ),

                "adulis_energy_Wh": (
                    adulis_energy
                ),

                "context_energy_Wh": (
                    context_energy
                ),

                "energy_saving_vs_baseline_pct": (
                    energy_saving_vs_baseline_pct
                ),

                "energy_penalty_vs_adulis_pct": (
                    energy_penalty_vs_adulis_pct
                ),

                "energy_saving_retained_pct": (
                    energy_saving_retained_pct
                ),

                "adulis_illumination_pct": (
                    adulis[
                        "illumination_attainment_pct"
                    ]
                ),

                "context_illumination_pct": (
                    context[
                        "illumination_attainment_pct"
                    ]
                ),

                "illumination_recovery_pp": (
                    illumination_recovery
                ),

                "illumination_recovery_pct": (
                    illumination_recovery_pct
                ),

                "adulis_margin_m": (
                    adulis[
                        "average_margin_m"
                    ]
                ),

                "context_margin_m": (
                    context[
                        "average_margin_m"
                    ]
                ),

                "margin_recovery_m": (
                    margin_recovery
                ),

                "margin_recovery_pct": (
                    margin_recovery_pct
                ),

                "adulis_critical_events": (
                    adulis[
                        "critical_events"
                    ]
                ),

                "context_critical_events": (
                    context[
                        "critical_events"
                    ]
                ),

                "critical_event_reduction": (
                    critical_reduction
                ),

                "critical_recovery_pct": (
                    critical_recovery_pct
                ),
            }

            rows.append(
                row
            )

    return rows


# ============================================================
# Strategy summary
# ============================================================

def build_strategy_summary(
    tradeoff_rows,
    include_normal_condition=False,
):
    """
    Calculate mean trade-off values by contextual strategy.

    By default C01 is excluded because f_env = 1.0
    represents the control condition in which all Context
    controllers are mathematically identical to ADULIS.
    """

    rows = []

    for strategy_id in CONTEXT_STRATEGIES:

        selected = [
            row
            for row in tradeoff_rows
            if (
                row["strategy_id"]
                == strategy_id
            )
        ]

        if not include_normal_condition:

            selected = [
                row
                for row in selected
                if (
                    row[
                        "environment_visibility_factor"
                    ]
                    < 1.0
                )
            ]

        summary = {
            "strategy_id": strategy_id,

            "number_of_conditions": (
                len(selected)
            ),

            "mean_energy_saving_vs_baseline_pct": (
                mean(
                    row[
                        "energy_saving_vs_baseline_pct"
                    ]
                    for row in selected
                )
            ),

            "mean_energy_penalty_vs_adulis_pct": (
                mean(
                    row[
                        "energy_penalty_vs_adulis_pct"
                    ]
                    for row in selected
                )
            ),

            "mean_energy_saving_retained_pct": (
                mean(
                    row[
                        "energy_saving_retained_pct"
                    ]
                    for row in selected
                )
            ),

            "mean_illumination_recovery_pp": (
                mean(
                    row[
                        "illumination_recovery_pp"
                    ]
                    for row in selected
                )
            ),

            "mean_illumination_recovery_pct": (
                mean(
                    row[
                        "illumination_recovery_pct"
                    ]
                    for row in selected
                )
            ),

            "mean_margin_recovery_m": (
                mean(
                    row[
                        "margin_recovery_m"
                    ]
                    for row in selected
                )
            ),

            "mean_margin_recovery_pct": (
                mean(
                    row[
                        "margin_recovery_pct"
                    ]
                    for row in selected
                )
            ),

            "mean_critical_event_reduction": (
                mean(
                    row[
                        "critical_event_reduction"
                    ]
                    for row in selected
                )
            ),

            "mean_critical_recovery_pct": (
                mean(
                    row[
                        "critical_recovery_pct"
                    ]
                    for row in selected
                )
            ),
        }

        rows.append(
            summary
        )

    return rows


# ============================================================
# CSV export
# ============================================================

def save_csv(
    rows,
    output_path,
):
    """
    Save a list of dictionaries to CSV.
    """

    if not rows:
        return

    fieldnames = list(
        rows[0].keys()
    )

    with output_path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()

        writer.writerows(
            rows
        )


# ============================================================
# Print detailed table
# ============================================================

def print_tradeoff_table(
    rows,
):
    """
    Print the main contextual trade-off results.
    """

    print()
    print("=" * 138)

    print(
        "CONTEXTUAL TRADE-OFF ANALYSIS"
    )

    print("=" * 138)

    print(
        f"{'ID':<12}"
        f"{'f_env':>8}"
        f"{'SAVE BL %':>12}"
        f"{'PEN AD %':>12}"
        f"{'SAVE RET %':>13}"
        f"{'ILL REC %':>12}"
        f"{'MARG REC %':>13}"
        f"{'CRIT RED':>11}"
        f"{'CRIT REC %':>13}"
    )

    print("-" * 138)

    for row in rows:

        experiment_id = (
            f"{row['scenario_id']}-"
            f"{row['strategy_id']}"
        )

        print(
            f"{experiment_id:<12}"
            f"{row['environment_visibility_factor']:>8.2f}"
            f"{row['energy_saving_vs_baseline_pct']:>12.2f}"
            f"{row['energy_penalty_vs_adulis_pct']:>12.2f}"
            f"{row['energy_saving_retained_pct']:>13.2f}"
            f"{row['illumination_recovery_pct']:>12.2f}"
            f"{row['margin_recovery_pct']:>13.2f}"
            f"{row['critical_event_reduction']:>11.0f}"
            f"{row['critical_recovery_pct']:>13.2f}"
        )

        if row["strategy_id"] == "CTX60":

            print("-" * 138)


# ============================================================
# Print strategy summary
# ============================================================

def print_strategy_summary(
    rows,
):
    """
    Print mean results for degraded conditions C02-C06.
    """

    print()
    print("=" * 128)

    print(
        "MEAN PERFORMANCE UNDER DEGRADED "
        "ENVIRONMENTAL CONDITIONS (C02-C06)"
    )

    print("=" * 128)

    print(
        f"{'STRATEGY':<12}"
        f"{'SAVE BL %':>12}"
        f"{'PEN AD %':>12}"
        f"{'SAVE RET %':>13}"
        f"{'ILL REC %':>12}"
        f"{'MARG REC %':>13}"
        f"{'CRIT RED':>11}"
        f"{'CRIT REC %':>13}"
    )

    print("-" * 128)

    for row in rows:

        print(
            f"{row['strategy_id']:<12}"
            f"{row['mean_energy_saving_vs_baseline_pct']:>12.2f}"
            f"{row['mean_energy_penalty_vs_adulis_pct']:>12.2f}"
            f"{row['mean_energy_saving_retained_pct']:>13.2f}"
            f"{row['mean_illumination_recovery_pct']:>12.2f}"
            f"{row['mean_margin_recovery_pct']:>13.2f}"
            f"{row['mean_critical_event_reduction']:>11.2f}"
            f"{row['mean_critical_recovery_pct']:>13.2f}"
        )


# ============================================================
# Main
# ============================================================

def main():

    print()
    print("=" * 70)

    print(
        "ADULIS CONTEXT-AWARE "
        "TRADE-OFF ANALYSIS"
    )

    print("=" * 70)

    print(
        f"\nResults directory: "
        f"{RESULTS_DIRECTORY}"
    )

    print(
        f"Output directory: "
        f"{OUTPUT_DIRECTORY}"
    )

    # --------------------------------------------------------
    # Raw data
    # --------------------------------------------------------

    raw_rows = (
        build_raw_table()
    )

    # --------------------------------------------------------
    # Context trade-off
    # --------------------------------------------------------

    tradeoff_rows = (
        build_tradeoff_table()
    )

    # --------------------------------------------------------
    # Strategy summary
    # --------------------------------------------------------

    strategy_summary = (
        build_strategy_summary(
            tradeoff_rows,
            include_normal_condition=False,
        )
    )

    # --------------------------------------------------------
    # Save
    # --------------------------------------------------------

    raw_path = (
        OUTPUT_DIRECTORY
        / "context_raw_results.csv"
    )

    tradeoff_path = (
        OUTPUT_DIRECTORY
        / "context_tradeoff_results.csv"
    )

    summary_path = (
        OUTPUT_DIRECTORY
        / "context_strategy_summary.csv"
    )

    save_csv(
        raw_rows,
        raw_path,
    )

    save_csv(
        tradeoff_rows,
        tradeoff_path,
    )

    save_csv(
        strategy_summary,
        summary_path,
    )

    # --------------------------------------------------------
    # Print
    # --------------------------------------------------------

    print_tradeoff_table(
        tradeoff_rows
    )

    print_strategy_summary(
        strategy_summary
    )

    print()
    print("=" * 70)

    print(
        "FILES GENERATED"
    )

    print("=" * 70)

    print(
        raw_path
    )

    print(
        tradeoff_path
    )

    print(
        summary_path
    )

    print()
    print(
        "Analysis completed successfully."
    )


if __name__ == "__main__":

    main()