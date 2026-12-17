# -*- coding: utf-8 -*-
"""
Predictive-generalization panel for ADULIS ROC study.

Calibration:
    E10-BL
    Predictor P1
    Horizon 10 s
    Frozen threshold 0.5232

Predictive-generalization evaluation panel:
    E01, E04, E08, E09, E14, E15

Reference transfer check:
    E03

Contextual robustness is NOT evaluated here.
E28 is intentionally excluded because environmental visibility
does not enter predictor P1.

Pre-specified generalization criteria:
    TPR >= 0.95
    FPR <= 0.02
    Delta TPR >= -0.05 relative to calibration
    Delta FPR <= +0.02 relative to calibration
"""

import argparse
import csv
from pathlib import Path

from analysis.roc_pilot_analysis import (
    build_observations,
    load_experiment_result,
)
from analysis.roc_operating_point_analysis import (
    evaluate_operating_point,
)


CALIBRATION_SCENARIO = "E10"

REFERENCE_TRANSFER_SCENARIO = "E03"

GENERALIZATION_SCENARIOS = (
    "E01",
    "E04",
    "E08",
    "E09",
    "E14",
    "E15",
)

PREDICTOR = "P1"
PREDICTION_HORIZON = 10.0
FROZEN_THRESHOLD = 0.5232

MIN_TPR = 0.95
MAX_FPR = 0.02
MIN_DELTA_TPR = -0.05
MAX_DELTA_FPR = 0.02


def scenario_result_path(
    project_root,
    scenario_id,
):
    root = Path(project_root)

    return (
        root
        / "results"
        / scenario_id
        / f"{scenario_id}-BL.json"
    )


def evaluate_scenario(
    json_path,
    scenario_id,
    role,
    threshold=FROZEN_THRESHOLD,
    prediction_horizon=PREDICTION_HORIZON,
    service_radius=45.0,
    maximum_distance=100.0,
    context_gamma=40.0,
):
    result = load_experiment_result(
        json_path
    )

    (
        observations,
        skipped_current_demand,
    ) = build_observations(
        experiment_result=result,
        prediction_horizon=prediction_horizon,
        service_radius=service_radius,
        maximum_distance=maximum_distance,
        context_gamma=context_gamma,
    )

    if not observations:
        raise ValueError(
            f"{scenario_id}: no eligible observations."
        )

    labels = [
        row["ground_truth"]
        for row in observations
    ]

    scores = [
        row["score_P1"]
        for row in observations
    ]

    n_positive = sum(labels)
    n_negative = (
        len(labels)
        - n_positive
    )

    if (
        n_positive == 0
        or n_negative == 0
    ):
        raise ValueError(
            f"{scenario_id}: both classes are required. "
            f"positive={n_positive}, "
            f"negative={n_negative}."
        )

    metrics = evaluate_operating_point(
        y_true=labels,
        scores=scores,
        threshold=threshold,
    )

    return {
        "scenario": scenario_id,
        "role": role,
        "predictor": PREDICTOR,
        "prediction_horizon": (
            prediction_horizon
        ),
        "frozen_threshold": threshold,
        "n_observations": len(
            observations
        ),
        "n_positive": n_positive,
        "n_negative": n_negative,
        "skipped_current_demand": (
            skipped_current_demand
        ),
        "tp": metrics["tp"],
        "fp": metrics["fp"],
        "fn": metrics["fn"],
        "tn": metrics["tn"],
        "tpr": metrics["tpr"],
        "fpr": metrics["fpr"],
        "specificity": (
            metrics["specificity"]
        ),
        "precision": (
            metrics["precision"]
        ),
        "activation_rate": (
            metrics["activation_rate"]
        ),
        "youden_j_at_frozen_threshold": (
            metrics["youden_j"]
        ),
        "balanced_accuracy": (
            metrics["balanced_accuracy"]
        ),
    }


def add_reference_fields(
    row,
):
    row[
        "delta_tpr_vs_calibration"
    ] = 0.0

    row[
        "delta_fpr_vs_calibration"
    ] = 0.0

    row[
        "criterion_tpr_ge_0_95"
    ] = (
        row["tpr"]
        >= MIN_TPR
    )

    row[
        "criterion_fpr_le_0_02"
    ] = (
        row["fpr"]
        <= MAX_FPR
    )

    row[
        "criterion_delta_tpr_ge_minus_0_05"
    ] = True

    row[
        "criterion_delta_fpr_le_plus_0_02"
    ] = True

    row[
        "generalization_pass"
    ] = "CALIBRATION"

    return row


def apply_generalization_criteria(
    calibration_row,
    evaluation_row,
):
    delta_tpr = (
        evaluation_row["tpr"]
        - calibration_row["tpr"]
    )

    delta_fpr = (
        evaluation_row["fpr"]
        - calibration_row["fpr"]
    )

    criterion_tpr = (
        evaluation_row["tpr"]
        >= MIN_TPR
    )

    criterion_fpr = (
        evaluation_row["fpr"]
        <= MAX_FPR
    )

    criterion_delta_tpr = (
        delta_tpr
        >= MIN_DELTA_TPR
    )

    criterion_delta_fpr = (
        delta_fpr
        <= MAX_DELTA_FPR
    )

    evaluation_row[
        "delta_tpr_vs_calibration"
    ] = delta_tpr

    evaluation_row[
        "delta_fpr_vs_calibration"
    ] = delta_fpr

    evaluation_row[
        "criterion_tpr_ge_0_95"
    ] = criterion_tpr

    evaluation_row[
        "criterion_fpr_le_0_02"
    ] = criterion_fpr

    evaluation_row[
        "criterion_delta_tpr_ge_minus_0_05"
    ] = criterion_delta_tpr

    evaluation_row[
        "criterion_delta_fpr_le_plus_0_02"
    ] = criterion_delta_fpr

    evaluation_row[
        "generalization_pass"
    ] = all(
        (
            criterion_tpr,
            criterion_fpr,
            criterion_delta_tpr,
            criterion_delta_fpr,
        )
    )

    return evaluation_row


def summarize_panel(
    rows,
):
    evaluation_rows = [
        row
        for row in rows
        if row["role"] == "GENERALIZATION"
    ]

    if not evaluation_rows:
        return {
            "n_generalization_scenarios": 0,
            "n_pass": 0,
            "pass_rate": 0.0,
            "min_tpr": 0.0,
            "max_fpr": 0.0,
            "mean_tpr": 0.0,
            "mean_fpr": 0.0,
            "all_pass": False,
        }

    n_pass = sum(
        1
        for row in evaluation_rows
        if row["generalization_pass"]
    )

    return {
        "n_generalization_scenarios": (
            len(evaluation_rows)
        ),
        "n_pass": n_pass,
        "pass_rate": (
            n_pass
            / len(evaluation_rows)
        ),
        "min_tpr": min(
            row["tpr"]
            for row in evaluation_rows
        ),
        "max_fpr": max(
            row["fpr"]
            for row in evaluation_rows
        ),
        "mean_tpr": sum(
            row["tpr"]
            for row in evaluation_rows
        ) / len(evaluation_rows),
        "mean_fpr": sum(
            row["fpr"]
            for row in evaluation_rows
        ) / len(evaluation_rows),
        "all_pass": (
            n_pass
            == len(evaluation_rows)
        ),
    }


def write_csv(
    path,
    rows,
):
    if not rows:
        return

    with Path(path).open(
        "w",
        encoding="utf-8",
        newline="",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(
                rows[0].keys()
            ),
        )

        writer.writeheader()
        writer.writerows(rows)


def run_predictive_generalization_panel(
    project_root=".",
    output_directory=(
        "analysis/"
        "roc_predictive_generalization_results"
    ),
):
    scenario_ids = (
        (
            CALIBRATION_SCENARIO,
        )
        + (
            REFERENCE_TRANSFER_SCENARIO,
        )
        + GENERALIZATION_SCENARIOS
    )

    paths = {
        scenario_id: (
            scenario_result_path(
                project_root,
                scenario_id,
            )
        )
        for scenario_id in scenario_ids
    }

    for scenario_id, path in paths.items():
        if not path.exists():
            raise FileNotFoundError(
                f"{scenario_id}: file not found: {path}"
            )

    calibration = evaluate_scenario(
        json_path=paths[
            CALIBRATION_SCENARIO
        ],
        scenario_id=(
            CALIBRATION_SCENARIO
        ),
        role="CALIBRATION",
    )

    calibration = add_reference_fields(
        calibration
    )

    rows = [
        calibration
    ]

    reference_transfer = evaluate_scenario(
        json_path=paths[
            REFERENCE_TRANSFER_SCENARIO
        ],
        scenario_id=(
            REFERENCE_TRANSFER_SCENARIO
        ),
        role="REFERENCE_TRANSFER",
    )

    reference_transfer = (
        apply_generalization_criteria(
            calibration,
            reference_transfer,
        )
    )

    rows.append(
        reference_transfer
    )

    for scenario_id in (
        GENERALIZATION_SCENARIOS
    ):
        evaluation = evaluate_scenario(
            json_path=paths[
                scenario_id
            ],
            scenario_id=scenario_id,
            role="GENERALIZATION",
        )

        evaluation = (
            apply_generalization_criteria(
                calibration,
                evaluation,
            )
        )

        rows.append(
            evaluation
        )

    summary = summarize_panel(
        rows
    )

    output_path = (
        Path(project_root)
        / output_directory
    )

    output_path.mkdir(
        parents=True,
        exist_ok=True,
    )

    detail_path = (
        output_path
        / "predictive_generalization_summary.csv"
    )

    panel_path = (
        output_path
        / "predictive_generalization_panel_summary.csv"
    )

    write_csv(
        detail_path,
        rows,
    )

    write_csv(
        panel_path,
        [
            summary
        ],
    )

    return (
        rows,
        summary,
        detail_path,
        panel_path,
    )


def print_protocol():
    print()
    print(
        "PREDICTIVE GENERALIZATION PROTOCOL"
    )
    print(
        "-" * 100
    )

    print(
        "Calibration        : E10-BL"
    )

    print(
        "Reference transfer : E03-BL"
    )

    print(
        "Generalization     : "
        + ", ".join(
            GENERALIZATION_SCENARIOS
        )
    )

    print(
        f"Predictor          : {PREDICTOR}"
    )

    print(
        "Horizon            : "
        f"{PREDICTION_HORIZON:g} s"
    )

    print(
        "Threshold          : "
        f"{FROZEN_THRESHOLD:.4f} "
        "(frozen from E10)"
    )

    print(
        "Criteria           : "
        "TPR >= 0.95; "
        "FPR <= 0.02; "
        "Delta TPR >= -0.05; "
        "Delta FPR <= +0.02"
    )

    print(
        "Direction          : "
        "not independently varied in E01-E40"
    )

    print(
        "Environment        : "
        "excluded from predictive generalization"
    )


def print_results(
    rows,
    summary,
):
    print()
    print(
        "PREDICTIVE GENERALIZATION RESULTS"
    )
    print(
        "-" * 130
    )

    for row in rows:
        if row["role"] == "CALIBRATION":
            status = "REFERENCE"
        else:
            status = (
                "PASS"
                if row[
                    "generalization_pass"
                ]
                else "FAIL"
            )

        print(
            f"{row['scenario']} "
            f"{row['role']:<18} "
            f"theta={row['frozen_threshold']:.4f} "
            f"TPR={row['tpr']:.6f} "
            f"FPR={row['fpr']:.6f} "
            f"Precision={row['precision']:.6f} "
            f"Activation={row['activation_rate']:.6f} "
            f"TP={row['tp']} "
            f"FP={row['fp']} "
            f"FN={row['fn']} "
            f"TN={row['tn']} "
            f"dTPR={row['delta_tpr_vs_calibration']:+.6f} "
            f"dFPR={row['delta_fpr_vs_calibration']:+.6f} "
            f"{status}"
        )

    print()
    print(
        "PANEL SUMMARY"
    )
    print(
        "-" * 100
    )

    print(
        "Generalization scenarios : "
        f"{summary['n_generalization_scenarios']}"
    )

    print(
        "Passed                   : "
        f"{summary['n_pass']}"
    )

    print(
        "Pass rate                : "
        f"{summary['pass_rate']:.2%}"
    )

    print(
        "Minimum TPR              : "
        f"{summary['min_tpr']:.6f}"
    )

    print(
        "Maximum FPR              : "
        f"{summary['max_fpr']:.6f}"
    )

    print(
        "Mean TPR                 : "
        f"{summary['mean_tpr']:.6f}"
    )

    print(
        "Mean FPR                 : "
        f"{summary['mean_fpr']:.6f}"
    )

    print(
        "All scenarios pass       : "
        f"{summary['all_pass']}"
    )


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Evaluate the frozen E10 operating point "
            "across the predictive-generalization panel."
        )
    )

    parser.add_argument(
        "--project-root",
        default=".",
    )

    parser.add_argument(
        "--output",
        default=(
            "analysis/"
            "roc_predictive_generalization_results"
        ),
    )

    args = parser.parse_args()

    print_protocol()

    (
        rows,
        summary,
        detail_path,
        panel_path,
    ) = run_predictive_generalization_panel(
        project_root=args.project_root,
        output_directory=args.output,
    )

    print_results(
        rows,
        summary,
    )

    print()
    print(
        "Detailed CSV:"
    )
    print(
        detail_path
    )

    print(
        "Panel CSV:"
    )
    print(
        panel_path
    )


if __name__ == "__main__":
    main()
