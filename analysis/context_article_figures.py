# -*- coding: utf-8 -*-
"""
Final publication figures for the Context-Aware ADULIS study.

The script reads previously generated experimental results.
No simulations are executed.

Figures:
    Figure 1:
        Energy-saving response to environmental degradation.

    Figure 2:
        Visibility-reaction margin recovery relative to
        proximity-only ADULIS.

    Figure 3:
        Energy-saving retention versus visibility-reaction
        margin recovery.

Means in Figure 3 correspond to degraded environmental
conditions C02-C06 only.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


# ============================================================
# Paths
# ============================================================

PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent
)

INPUT_DIRECTORY = (
    PROJECT_ROOT
    / "analysis"
    / "context_results"
)

OUTPUT_DIRECTORY = (
    INPUT_DIRECTORY
    / "article_figures_v2"
)

OUTPUT_DIRECTORY.mkdir(
    parents=True,
    exist_ok=True,
)

RAW_FILE = (
    INPUT_DIRECTORY
    / "context_raw_results.csv"
)

TRADEOFF_FILE = (
    INPUT_DIRECTORY
    / "context_tradeoff_results.csv"
)

SUMMARY_FILE = (
    INPUT_DIRECTORY
    / "context_strategy_summary.csv"
)


# ============================================================
# Strategy definitions
# ============================================================

CONTEXT_STRATEGIES = (
    "CTX20",
    "CTX40",
    "CTX60",
)

LABELS = {
    "BL": "Baseline",
    "AD": "ADULIS-Proximity",
    "CTX20": r"Context ($\gamma=20$ m)",
    "CTX40": r"Context ($\gamma=40$ m)",
    "CTX60": r"Context ($\gamma=60$ m)",
}

MARKERS = {
    "BL": "s",
    "AD": "o",
    "CTX20": "^",
    "CTX40": "D",
    "CTX60": "v",
}

LINESTYLES = {
    "BL": "--",
    "AD": "-",
    "CTX20": "-",
    "CTX40": "-",
    "CTX60": "-",
}


# ============================================================
# Load data
# ============================================================

def load_data():

    raw = pd.read_csv(
        RAW_FILE
    )

    tradeoff = pd.read_csv(
        TRADEOFF_FILE
    )

    summary = pd.read_csv(
        SUMMARY_FILE
    )

    return (
        raw,
        tradeoff,
        summary,
    )


# ============================================================
# Common axis configuration
# ============================================================

def configure_environment_axis(
    ax,
):
    """
    Configure environmental visibility axis.

    Values decrease from left to right to visually represent
    increasing environmental degradation.
    """

    ax.set_xlim(
        1.02,
        0.53,
    )

    ax.set_xticks(
        [
            1.00,
            0.90,
            0.80,
            0.70,
            0.60,
            0.55,
        ]
    )

    ax.set_xlabel(
        "Environmental visibility factor"
    )

    ax.grid(
        alpha=0.25
    )


# ============================================================
# Figure 1
# ============================================================

def create_energy_figure(
    raw,
):
    """
    Energy saving relative to Baseline.
    """

    baseline = (
        raw[
            raw["strategy_id"]
            == "BL"
        ][
            [
                "scenario_id",
                "energy_Wh",
            ]
        ]
        .rename(
            columns={
                "energy_Wh":
                    "baseline_energy_Wh"
            }
        )
    )

    data = raw.merge(
        baseline,
        on="scenario_id",
        how="left",
    )

    data[
        "energy_saving_pct"
    ] = (
        (
            data[
                "baseline_energy_Wh"
            ]
            - data[
                "energy_Wh"
            ]
        )
        / data[
            "baseline_energy_Wh"
        ]
        * 100.0
    )

    strategies = (
        "AD",
        "CTX20",
        "CTX40",
        "CTX60",
    )

    fig, ax = plt.subplots(
        figsize=(7.2, 4.8)
    )

    for strategy in strategies:

        selected = (
            data[
                data["strategy_id"]
                == strategy
            ]
            .sort_values(
                "environment_visibility_factor",
                ascending=False,
            )
        )

        ax.plot(
            selected[
                "environment_visibility_factor"
            ],
            selected[
                "energy_saving_pct"
            ],
            marker=MARKERS[strategy],
            linestyle=LINESTYLES[strategy],
            linewidth=2,
            markersize=6,
            label=LABELS[strategy],
        )

    configure_environment_axis(
        ax
    )

    ax.set_ylabel(
        "Energy saving vs. Baseline (%)"
    )

    ax.legend(
        frameon=False,
        loc="lower left",
    )

    fig.tight_layout()

    output_path = (
        OUTPUT_DIRECTORY
        / "Figure_1_energy_response_v2.png"
    )

    fig.savefig(
        output_path,
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(
        fig
    )

    return output_path


# ============================================================
# Figure 2
# ============================================================

def create_margin_recovery_figure(
    tradeoff,
):
    """
    Visibility-reaction margin recovery relative to
    proximity-only ADULIS.

    C01 is included as the zero-recovery control condition.
    """

    fig, ax = plt.subplots(
        figsize=(7.2, 4.8)
    )

    for strategy in CONTEXT_STRATEGIES:

        selected = (
            tradeoff[
                tradeoff["strategy_id"]
                == strategy
            ]
            .sort_values(
                "environment_visibility_factor",
                ascending=False,
            )
        )

        ax.plot(
            selected[
                "environment_visibility_factor"
            ],
            selected[
                "margin_recovery_pct"
            ],
            marker=MARKERS[strategy],
            linestyle=LINESTYLES[strategy],
            linewidth=2,
            markersize=6,
            label=LABELS[strategy],
        )

    configure_environment_axis(
        ax
    )

    ax.set_ylabel(
        "Visibility-reaction margin recovery (%)"
    )

    ax.set_ylim(
        0,
        85,
    )

    ax.legend(
        frameon=False,
        loc="upper left",
    )

    fig.tight_layout()

    output_path = (
        OUTPUT_DIRECTORY
        / "Figure_2_margin_recovery_v2.png"
    )

    fig.savefig(
        output_path,
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(
        fig
    )

    return output_path


# ============================================================
# Figure 3
# ============================================================

def create_tradeoff_figure(
    summary,
):
    """
    Mean trade-off under degraded conditions C02-C06.

    X:
        Percentage of the original ADULIS energy-saving
        advantage retained by Context-Aware ADULIS.

    Y:
        Percentage of the visibility-reaction margin
        difference recovered relative to ADULIS.

    The connecting line illustrates the progression produced
    by increasing gamma. It is not interpreted as a formal
    Pareto frontier.
    """

    points = []

    for strategy in CONTEXT_STRATEGIES:

        row = (
            summary[
                summary["strategy_id"]
                == strategy
            ]
            .iloc[0]
        )

        points.append(
            (
                strategy,
                row[
                    "mean_energy_saving_retained_pct"
                ],
                row[
                    "mean_margin_recovery_pct"
                ],
            )
        )

    fig, ax = plt.subplots(
        figsize=(6.4, 5.0)
    )

    x_values = [
        point[1]
        for point in points
    ]

    y_values = [
        point[2]
        for point in points
    ]

    ax.plot(
        x_values,
        y_values,
        linestyle="--",
        linewidth=1.4,
    )

    annotation_offsets = {
        "CTX20": (-125, 12),
        "CTX40": (10, 12),
        "CTX60": (10, 12),
    }

    for (
        strategy,
        x,
        y,
    ) in points:

        ax.scatter(
            x,
            y,
            s=95,
            marker=MARKERS[strategy],
            zorder=3,
        )

        ax.annotate(
            LABELS[strategy],
            (
                x,
                y,
            ),
            xytext=(
                annotation_offsets[
                    strategy
                ]
            ),
            textcoords="offset points",
        )

    ax.set_xlabel(
        "Original energy-saving advantage retained (%)"
    )

    ax.set_ylabel(
        "Visibility-reaction margin recovery (%)"
    )

    ax.set_xlim(
        30,
        90,
    )

    ax.set_ylim(
        15,
        65,
    )

    ax.grid(
        alpha=0.25
    )

    fig.tight_layout()

    output_path = (
        OUTPUT_DIRECTORY
        / "Figure_3_tradeoff_v2.png"
    )

    fig.savefig(
        output_path,
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(
        fig
    )

    return output_path


# ============================================================
# Compact publication table
# ============================================================

def create_compact_table(
    summary,
):
    """
    Create compact strategy-level table.

    Mean values correspond to degraded environmental
    conditions C02-C06.
    """

    table = summary[
        [
            "strategy_id",
            "mean_energy_saving_vs_baseline_pct",
            "mean_energy_saving_retained_pct",
            "mean_illumination_recovery_pct",
            "mean_margin_recovery_pct",
            "mean_critical_recovery_pct",
        ]
    ].copy()

    table.columns = [
        "Strategy",
        "Energy saving vs BL (%)",
        "Energy advantage retained (%)",
        "Illumination recovery (%)",
        "Margin recovery (%)",
        "Critical-event recovery (%)",
    ]

    numeric_columns = [
        column
        for column in table.columns
        if column != "Strategy"
    ]

    table[
        numeric_columns
    ] = (
        table[
            numeric_columns
        ]
        .round(2)
    )

    output_path = (
        OUTPUT_DIRECTORY
        / "Table_1_context_summary_v2.csv"
    )

    table.to_csv(
        output_path,
        index=False,
        encoding="utf-8",
    )

    return (
        table,
        output_path,
    )


# ============================================================
# Source data
# ============================================================

def save_source_data(
    raw,
    tradeoff,
    summary,
):

    raw.to_csv(
        OUTPUT_DIRECTORY
        / "source_raw_results.csv",
        index=False,
        encoding="utf-8",
    )

    tradeoff.to_csv(
        OUTPUT_DIRECTORY
        / "source_tradeoff_results.csv",
        index=False,
        encoding="utf-8",
    )

    summary.to_csv(
        OUTPUT_DIRECTORY
        / "source_strategy_summary.csv",
        index=False,
        encoding="utf-8",
    )


# ============================================================
# Main
# ============================================================

def main():

    print()
    print("=" * 70)

    print(
        "CONTEXT-AWARE ADULIS "
        "FINAL ARTICLE FIGURES V2"
    )

    print("=" * 70)

    raw, tradeoff, summary = (
        load_data()
    )

    figure_1 = (
        create_energy_figure(
            raw
        )
    )

    figure_2 = (
        create_margin_recovery_figure(
            tradeoff
        )
    )

    figure_3 = (
        create_tradeoff_figure(
            summary
        )
    )

    table, table_path = (
        create_compact_table(
            summary
        )
    )

    save_source_data(
        raw,
        tradeoff,
        summary,
    )

    print()
    print(
        "Figure 1:"
    )
    print(
        figure_1
    )

    print()
    print(
        "Figure 2:"
    )
    print(
        figure_2
    )

    print()
    print(
        "Figure 3:"
    )
    print(
        figure_3
    )

    print()
    print(
        "Table 1:"
    )
    print(
        table_path
    )

    print()
    print("=" * 90)

    print(
        "TABLE 1 - MEAN RESULTS FOR C02-C06"
    )

    print("=" * 90)

    print(
        table.to_string(
            index=False
        )
    )

    print()
    print(
        "Final publication figures "
        "generated successfully."
    )


if __name__ == "__main__":

    main()