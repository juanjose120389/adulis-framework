# -*- coding: utf-8 -*-
"""
Fixed-threshold calibration/generalization analysis for ADULIS ROC study.

Protocol
--------
Calibration scenario:
    E10-BL

Predictor:
    P1 - VelocityPredictor

Prediction horizon:
    10 s

Frozen threshold:
    0.5232

Evaluation scenarios:
    E03-BL
    E28-BL

Pre-specified generalization criteria:
    TPR >= 0.95
    FPR <= 0.02
    Delta TPR >= -0.05 relative to calibration
    Delta FPR <= +0.02 relative to calibration

The threshold is NEVER re-optimized in the evaluation scenarios.

This script evaluates prediction/decision generalization only.
It does not calculate energy, illumination, IAVS, or safety outcomes.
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
EVALUATION_SCENARIOS = (
    "E03",
    "E28",
)

PREDICTOR = "P1"
PREDICTION_HORIZON = 10.0
FROZEN_THRESHOLD = 0.5232

MIN_TPR = 0.95
MAX_FPR = 0.02
MIN_DELTA_TPR = -0.05
MAX_DELTA_FPR = 0.02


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

    generalizes = all(
        (
            criterion_tpr,
            criterion_fpr,
            criterion_delta_tpr,
            criterion_delta_fpr,
        )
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
    ] = generalizes

    return evaluation_row


def add_calibration_reference_fields(
    calibration_row,
):
    calibration_row[
        "delta_tpr_vs_calibration"
    ] = 0.0

    calibration_row[
        "delta_fpr_vs_calibration"
    ] = 0.0

    calibration_row[
        "criterion_tpr_ge_0_95"
    ] = (
        calibration_row["tpr"]
        >= MIN_TPR
    )

    calibration_row[
        "criterion_fpr_le_0_02"
    ] = (
        calibration_row["fpr"]
        <= MAX_FPR
    )

    calibration_row[
        "criterion_delta_tpr_ge_minus_0_05"
    ] = True

    calibration_row[
        "criterion_delta_fpr_le_plus_0_02"
    ] = True

    calibration_row[
        "generalization_pass"
    ] = "CALIBRATION"

    return calibration_row


def run_generalization_analysis(
    project_root=".",
    output_directory=(
        "analysis/"
        "roc_generalization_results"
    ),
):
    root = Path(
        project_root
    )

    paths = {
        "E10": (
            root
            / "results"
            / "E10"
            / "E10-BL.json"
        ),
        "E03": (
            root
            / "results"
            / "E03"
            / "E03-BL.json"
        ),
        "E28": (
            root
            / "results"
            / "E28"
            / "E28-BL.json"
        ),
    }

    for scenario, path in paths.items():
        if not path.exists():
            raise FileNotFoundError(
                f"{scenario}: file not found: {path}"
            )

    calibration = evaluate_scenario(
        json_path=paths["E10"],
        scenario_id="E10",
        role="CALIBRATION",
    )

    calibration = (
        add_calibration_reference_fields(
            calibration
        )
    )

    rows = [
        calibration
    ]

    for scenario in EVALUATION_SCENARIOS:
        evaluation = evaluate_scenario(
            json_path=paths[scenario],
            scenario_id=scenario,
            role="EVALUATION",
        )

        evaluation = (
            apply_generalization_criteria(
                calibration_row=calibration,
                evaluation_row=evaluation,
            )
        )

        rows.append(
            evaluation
        )

    output_path = (
        root
        / output_directory
    )

    output_path.mkdir(
        parents=True,
        exist_ok=True,
    )

    csv_path = (
        output_path
        / "calibration_generalization_summary.csv"
    )

    write_csv(
        csv_path,
        rows,
    )

    return (
        rows,
        csv_path,
    )


def write_csv(
    path,
    rows,
):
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
        writer.writerows(
            rows
        )


def print_protocol():
    print()
    print(
        "FIXED-THRESHOLD GENERALIZATION PROTOCOL"
    )
    print(
        "-" * 92
    )
    print(
        "Calibration : E10-BL"
    )
    print(
        "Evaluation  : E03-BL, E28-BL"
    )
    print(
        f"Predictor   : {PREDICTOR}"
    )
    print(
        "Horizon     : "
        f"{PREDICTION_HORIZON:g} s"
    )
    print(
        "Threshold   : "
        f"{FROZEN_THRESHOLD:.4f} "
        "(frozen from E10)"
    )
    print(
        "Criteria    : "
        "TPR >= 0.95; "
        "FPR <= 0.02; "
        "Delta TPR >= -0.05; "
        "Delta FPR <= +0.02"
    )


def print_results(
    rows,
):
    print()
    print(
        "CALIBRATION / GENERALIZATION SUMMARY"
    )
    print(
        "-" * 118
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
            f"{row['role']:<11} "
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


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Apply the frozen E10 ROC operating point "
            "to E03 and E28."
        )
    )

    parser.add_argument(
        "--project-root",
        default=".",
        help=(
            "ADULIS project root. Default: current directory."
        ),
    )

    parser.add_argument(
        "--output",
        default=(
            "analysis/"
            "roc_generalization_results"
        ),
    )

    args = parser.parse_args()

    print_protocol()

    (
        rows,
        csv_path,
    ) = run_generalization_analysis(
        project_root=args.project_root,
        output_directory=args.output,
    )

    print_results(
        rows
    )

    print()
    print(
        "CSV saved to:"
    )
    print(
        csv_path
    )


if __name__ == "__main__":
    main()
