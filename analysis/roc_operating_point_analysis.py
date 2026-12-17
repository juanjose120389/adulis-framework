# -*- coding: utf-8 -*-
"""
ROC operating-point analysis for ADULIS.

This module extends the validated future-entry ROC pilot by evaluating
how score thresholds translate into binary anticipatory activation
decisions.

IMPORTANT:
This step evaluates prediction/decision behaviour only. It does not yet
claim energy, illumination, or visibility outcomes. Those require replay
through the lighting/control model and are deliberately kept separate.

For each prediction horizon and predictor, the output reports:
threshold, TP, FP, FN, TN, TPR, FPR, specificity, precision,
activation rate, Youden J, and balanced accuracy.
"""

import argparse
import csv
from pathlib import Path

from analysis.roc_pilot_analysis import (
    DEFAULT_HORIZONS,
    build_observations,
    load_experiment_result,
)
from roc.roc_evaluator import ROCEvaluator


DEFAULT_THRESHOLD_STEP = 0.05


def build_thresholds(
    step=DEFAULT_THRESHOLD_STEP,
):
    if step <= 0.0 or step > 1.0:
        raise ValueError(
            "Threshold step must be in (0, 1]."
        )

    values = []
    value = 0.0

    while value < 1.0:
        values.append(
            round(value, 10)
        )
        value += step

    if not values or values[-1] != 1.0:
        values.append(1.0)

    return values


def safe_divide(
    numerator,
    denominator,
):
    if denominator == 0:
        return 0.0

    return numerator / denominator


def evaluate_operating_point(
    y_true,
    scores,
    threshold,
):
    if len(y_true) != len(scores):
        raise ValueError(
            "y_true and scores must have the same length."
        )

    if not y_true:
        raise ValueError(
            "At least one observation is required."
        )

    tp = 0
    fp = 0
    fn = 0
    tn = 0

    for label, score in zip(
        y_true,
        scores,
    ):
        predicted = (
            1
            if score >= threshold
            else 0
        )

        if label == 1 and predicted == 1:
            tp += 1
        elif label == 0 and predicted == 1:
            fp += 1
        elif label == 1 and predicted == 0:
            fn += 1
        elif label == 0 and predicted == 0:
            tn += 1
        else:
            raise ValueError(
                "Ground-truth labels must be binary."
            )

    tpr = safe_divide(
        tp,
        tp + fn,
    )

    specificity = safe_divide(
        tn,
        tn + fp,
    )

    fpr = safe_divide(
        fp,
        fp + tn,
    )

    precision = safe_divide(
        tp,
        tp + fp,
    )

    activation_rate = safe_divide(
        tp + fp,
        len(y_true),
    )

    youden_j = (
        tpr
        + specificity
        - 1.0
    )

    balanced_accuracy = (
        tpr
        + specificity
    ) / 2.0

    return {
        "threshold": threshold,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "tpr": tpr,
        "fpr": fpr,
        "specificity": specificity,
        "precision": precision,
        "activation_rate": activation_rate,
        "youden_j": youden_j,
        "balanced_accuracy": balanced_accuracy,
    }


def evaluate_predictor_thresholds(
    observations,
    predictor_name,
    thresholds,
):
    if predictor_name not in (
        "P0",
        "P1",
        "P2",
    ):
        raise ValueError(
            "predictor_name must be P0, P1, or P2."
        )

    y_true = [
        row["ground_truth"]
        for row in observations
    ]

    scores = [
        row[
            f"score_{predictor_name}"
        ]
        for row in observations
    ]

    rows = []

    for threshold in thresholds:
        result = evaluate_operating_point(
            y_true=y_true,
            scores=scores,
            threshold=threshold,
        )

        result["predictor"] = predictor_name
        result["n_observations"] = len(
            observations
        )
        result["n_positive"] = sum(
            y_true
        )
        result["n_negative"] = (
            len(y_true)
            - sum(y_true)
        )

        rows.append(
            result
        )

    return rows


def find_empirical_best_threshold(
    observations,
    predictor_name,
):
    y_true = [
        row["ground_truth"]
        for row in observations
    ]

    scores = [
        row[
            f"score_{predictor_name}"
        ]
        for row in observations
    ]

    evaluator = ROCEvaluator()

    result = evaluator.evaluate(
        y_true=y_true,
        scores=scores,
    )

    return {
        "auc": result.auc,
        "best_threshold": (
            result.best_threshold
        ),
        "best_youden_j": (
            result.best_youden_j
        ),
    }


def run_operating_point_analysis(
    json_path,
    output_directory,
    horizons=DEFAULT_HORIZONS,
    predictors=("P0", "P1", "P2"),
    threshold_step=DEFAULT_THRESHOLD_STEP,
    service_radius=45.0,
    maximum_distance=100.0,
    context_gamma=40.0,
):
    experiment_result = (
        load_experiment_result(
            json_path
        )
    )

    experiment_id = (
        experiment_result.get(
            "experiment_id",
            Path(json_path).stem,
        )
    )

    output_path = Path(
        output_directory
    )

    output_path.mkdir(
        parents=True,
        exist_ok=True,
    )

    thresholds = build_thresholds(
        threshold_step
    )

    all_rows = []
    summary_rows = []

    for horizon in horizons:
        (
            observations,
            skipped_current_demand,
        ) = build_observations(
            experiment_result=(
                experiment_result
            ),
            prediction_horizon=float(
                horizon
            ),
            service_radius=service_radius,
            maximum_distance=maximum_distance,
            context_gamma=context_gamma,
        )

        labels = [
            row["ground_truth"]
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
            print(
                "Skipping "
                f"tau={horizon:g}s: "
                "both classes are required "
                f"(positive={n_positive}, "
                f"negative={n_negative})."
            )
            continue

        for predictor_name in predictors:
            threshold_rows = (
                evaluate_predictor_thresholds(
                    observations=observations,
                    predictor_name=predictor_name,
                    thresholds=thresholds,
                )
            )

            best = (
                find_empirical_best_threshold(
                    observations=observations,
                    predictor_name=predictor_name,
                )
            )

            best_operating_point = (
                evaluate_operating_point(
                    y_true=labels,
                    scores=[
                        row[
                            f"score_{predictor_name}"
                        ]
                        for row in observations
                    ],
                    threshold=(
                        best[
                            "best_threshold"
                        ]
                    ),
                )
            )

            for row in threshold_rows:
                row["experiment_id"] = (
                    experiment_id
                )
                row["prediction_horizon"] = (
                    float(horizon)
                )
                all_rows.append(row)

            summary_rows.append(
                {
                    "experiment_id": (
                        experiment_id
                    ),
                    "prediction_horizon": (
                        float(horizon)
                    ),
                    "predictor": (
                        predictor_name
                    ),
                    "n_observations": (
                        len(observations)
                    ),
                    "n_positive": (
                        n_positive
                    ),
                    "n_negative": (
                        n_negative
                    ),
                    "skipped_current_demand": (
                        skipped_current_demand
                    ),
                    "auc": (
                        best["auc"]
                    ),
                    "best_threshold": (
                        best[
                            "best_threshold"
                        ]
                    ),
                    "best_youden_j": (
                        best[
                            "best_youden_j"
                        ]
                    ),
                    "best_tpr": (
                        best_operating_point[
                            "tpr"
                        ]
                    ),
                    "best_fpr": (
                        best_operating_point[
                            "fpr"
                        ]
                    ),
                    "best_specificity": (
                        best_operating_point[
                            "specificity"
                        ]
                    ),
                    "best_precision": (
                        best_operating_point[
                            "precision"
                        ]
                    ),
                    "best_activation_rate": (
                        best_operating_point[
                            "activation_rate"
                        ]
                    ),
                    "best_tp": (
                        best_operating_point[
                            "tp"
                        ]
                    ),
                    "best_fp": (
                        best_operating_point[
                            "fp"
                        ]
                    ),
                    "best_fn": (
                        best_operating_point[
                            "fn"
                        ]
                    ),
                    "best_tn": (
                        best_operating_point[
                            "tn"
                        ]
                    ),
                }
            )

    write_csv(
        output_path
        / "roc_operating_points.csv",
        all_rows,
    )

    write_csv(
        output_path
        / "roc_operating_point_summary.csv",
        summary_rows,
    )

    return (
        all_rows,
        summary_rows,
    )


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


def print_summary(
    summary_rows,
):
    print()
    print(
        "ROC OPERATING-POINT SUMMARY"
    )
    print(
        "-" * 108
    )

    for row in summary_rows:
        print(
            f"tau={row['prediction_horizon']:>4g}s "
            f"{row['predictor']} "
            f"AUC={row['auc']:.6f} "
            f"theta*={row['best_threshold']:.6f} "
            f"TPR={row['best_tpr']:.6f} "
            f"FPR={row['best_fpr']:.6f} "
            f"activation="
            f"{row['best_activation_rate']:.6f} "
            f"TP={row['best_tp']} "
            f"FP={row['best_fp']} "
            f"FN={row['best_fn']} "
            f"TN={row['best_tn']}"
        )


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Evaluate ROC-derived operating points "
            "for one stored ADULIS experiment."
        )
    )

    parser.add_argument(
        "json_path",
        help=(
            "Path to one stored ExperimentResult JSON."
        ),
    )

    parser.add_argument(
        "--output",
        default=(
            "analysis/"
            "roc_operating_point_results"
        ),
    )

    parser.add_argument(
        "--threshold-step",
        type=float,
        default=DEFAULT_THRESHOLD_STEP,
    )

    parser.add_argument(
        "--service-radius",
        type=float,
        default=45.0,
    )

    parser.add_argument(
        "--maximum-distance",
        type=float,
        default=100.0,
    )

    parser.add_argument(
        "--context-gamma",
        type=float,
        default=40.0,
    )

    args = parser.parse_args()

    (
        _,
        summary_rows,
    ) = run_operating_point_analysis(
        json_path=args.json_path,
        output_directory=args.output,
        threshold_step=(
            args.threshold_step
        ),
        service_radius=(
            args.service_radius
        ),
        maximum_distance=(
            args.maximum_distance
        ),
        context_gamma=(
            args.context_gamma
        ),
    )

    print_summary(
        summary_rows
    )


if __name__ == "__main__":
    main()
