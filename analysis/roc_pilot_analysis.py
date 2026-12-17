# -*- coding: utf-8 -*-
"""
Integrated ROC pilot analysis for ADULIS experiment histories.

The default prediction target is FUTURE ENTRY.

Each streetlight-time observation is included only when no user is
currently inside the fixed service region. A positive case means that
at least one currently outside user enters the service region during the
strictly future interval:

    (t, t + tau]

Predictors:
P0 - instantaneous proximity
P1 - constant-velocity projection
P2 - velocity projection plus environmental context

Signed velocity is inferred causally from consecutive positions:

    v_hat(t) = [x(t) - x(t-dt)] / dt

The first timestamp and final timestamps without a complete future
prediction horizon are excluded.
"""

import argparse
import csv
import json
from pathlib import Path

from roc.demand_ground_truth import (
    FutureLightingDemandGroundTruth,
)
from roc.predictors import (
    ProximityPredictor,
    VelocityPredictor,
    ContextVelocityPredictor,
)
from roc.roc_evaluator import (
    ROCEvaluator,
)


DEFAULT_HORIZONS = (
    1.0,
    2.0,
    3.0,
    5.0,
    10.0,
)


def load_experiment_result(
    json_path,
):
    path = Path(
        json_path
    )

    with path.open(
        "r",
        encoding="utf-8",
    ) as file:
        return json.load(
            file
        )


def reconstruct_streetlight_positions(
    config,
):
    number_of_streetlights = int(
        config[
            "number_of_streetlights"
        ]
    )

    spacing = float(
        config[
            "streetlight_spacing"
        ]
    )

    return [
        index * spacing
        for index in range(
            number_of_streetlights
        )
    ]


def index_user_states(
    states_at_time,
):
    indexed = {}

    for state in states_at_time:
        user_id = state.get(
            "user_id"
        )

        if user_id is None:
            raise ValueError(
                "Every stored user state must "
                "contain 'user_id'."
            )

        indexed[
            user_id
        ] = state

    return indexed


def infer_signed_user_states(
    previous_states,
    current_states,
    previous_time,
    current_time,
):
    delta_time = (
        current_time
        - previous_time
    )

    if delta_time <= 0.0:
        raise ValueError(
            "Simulation timestamps must be strictly increasing."
        )

    previous_by_id = (
        index_user_states(
            previous_states
        )
    )

    signed_states = []

    for current_state in current_states:
        user_id = current_state.get(
            "user_id"
        )

        if user_id is None:
            raise ValueError(
                "Every stored user state must "
                "contain 'user_id'."
            )

        if user_id not in previous_by_id:
            continue

        previous_position = float(
            previous_by_id[
                user_id
            ][
                "position"
            ]
        )

        current_position = float(
            current_state[
                "position"
            ]
        )

        signed_speed = (
            current_position
            - previous_position
        ) / delta_time

        signed_states.append(
            {
                "user_id": (
                    user_id
                ),
                "position": (
                    current_position
                ),
                "speed": (
                    signed_speed
                ),
            }
        )

    return signed_states


def build_observations(
    experiment_result,
    prediction_horizon,
    service_radius=45.0,
    maximum_distance=100.0,
    context_gamma=40.0,
):
    config = experiment_result[
        "config"
    ]

    history = experiment_result[
        "history"
    ]

    times = [
        float(
            value
        )
        for value in history[
            "times"
        ]
    ]

    user_states = history[
        "user_states"
    ]

    if len(
        times
    ) != len(
        user_states
    ):
        raise ValueError(
            "History times and user_states "
            "must have the same length."
        )

    if len(
        times
    ) < 2:
        raise ValueError(
            "At least two timestamps are required "
            "to infer signed user velocity."
        )

    streetlight_positions = (
        reconstruct_streetlight_positions(
            config
        )
    )

    environment_visibility_factor = float(
        config.get(
            "environment_visibility_factor",
            1.0,
        )
    )

    ground_truth = (
        FutureLightingDemandGroundTruth(
            service_radius=service_radius,
            mode="future_entry",
        )
    )

    p0 = ProximityPredictor(
        maximum_distance=maximum_distance
    )

    p1 = VelocityPredictor(
        maximum_distance=maximum_distance
    )

    p2 = ContextVelocityPredictor(
        base_prediction_range=(
            maximum_distance
        ),
        gamma=context_gamma,
    )

    final_time = times[
        -1
    ]

    observations = []
    skipped_current_demand = 0

    for time_index in range(
        1,
        len(
            times
        ),
    ):
        current_time = times[
            time_index
        ]

        if (
            current_time
            + prediction_horizon
            > final_time
        ):
            continue

        previous_time = times[
            time_index - 1
        ]

        signed_states = (
            infer_signed_user_states(
                previous_states=(
                    user_states[
                        time_index - 1
                    ]
                ),
                current_states=(
                    user_states[
                        time_index
                    ]
                ),
                previous_time=(
                    previous_time
                ),
                current_time=(
                    current_time
                ),
            )
        )

        for (
            streetlight_index,
            streetlight_position,
        ) in enumerate(
            streetlight_positions
        ):
            already_demanded = (
                ground_truth
                .is_currently_demanded(
                    current_time=(
                        current_time
                    ),
                    streetlight_position=(
                        streetlight_position
                    ),
                    times=times,
                    user_states=user_states,
                )
            )

            if already_demanded:
                skipped_current_demand += 1
                continue

            label = (
                ground_truth.is_demanded(
                    current_time=(
                        current_time
                    ),
                    prediction_horizon=(
                        prediction_horizon
                    ),
                    streetlight_position=(
                        streetlight_position
                    ),
                    times=times,
                    user_states=user_states,
                )
            )

            score_p0 = p0.score(
                streetlight_position=(
                    streetlight_position
                ),
                user_states=(
                    signed_states
                ),
                prediction_horizon=(
                    prediction_horizon
                ),
                environment_visibility_factor=(
                    environment_visibility_factor
                ),
            )

            score_p1 = p1.score(
                streetlight_position=(
                    streetlight_position
                ),
                user_states=(
                    signed_states
                ),
                prediction_horizon=(
                    prediction_horizon
                ),
                environment_visibility_factor=(
                    environment_visibility_factor
                ),
            )

            score_p2 = p2.score(
                streetlight_position=(
                    streetlight_position
                ),
                user_states=(
                    signed_states
                ),
                prediction_horizon=(
                    prediction_horizon
                ),
                environment_visibility_factor=(
                    environment_visibility_factor
                ),
            )

            observations.append(
                {
                    "time": (
                        current_time
                    ),
                    "streetlight_index": (
                        streetlight_index
                    ),
                    "streetlight_position": (
                        streetlight_position
                    ),
                    "prediction_horizon": (
                        prediction_horizon
                    ),
                    "ground_truth": (
                        1 if label else 0
                    ),
                    "score_P0": (
                        score_p0
                    ),
                    "score_P1": (
                        score_p1
                    ),
                    "score_P2": (
                        score_p2
                    ),
                }
            )

    return (
        observations,
        skipped_current_demand,
    )


def evaluate_observations(
    observations,
):
    if not observations:
        raise ValueError(
            "No eligible future-entry observations were generated."
        )

    y_true = [
        row[
            "ground_truth"
        ]
        for row in observations
    ]

    n_positive = sum(
        y_true
    )

    n_negative = (
        len(
            y_true
        )
        - n_positive
    )

    if (
        n_positive == 0
        or n_negative == 0
    ):
        raise ValueError(
            "Future-entry ROC evaluation requires "
            "both positive and negative observations. "
            f"Found positive={n_positive}, "
            f"negative={n_negative}."
        )

    evaluator = (
        ROCEvaluator()
    )

    results = []

    for predictor_name in (
        "P0",
        "P1",
        "P2",
    ):
        scores = [
            row[
                f"score_{predictor_name}"
            ]
            for row in observations
        ]

        roc_result = (
            evaluator.evaluate(
                y_true=(
                    y_true
                ),
                scores=(
                    scores
                ),
            )
        )

        results.append(
            {
                "predictor": (
                    predictor_name
                ),
                "n_observations": (
                    len(
                        observations
                    )
                ),
                "n_positive": (
                    n_positive
                ),
                "n_negative": (
                    n_negative
                ),
                "auc": (
                    roc_result.auc
                ),
                "best_threshold": (
                    roc_result.best_threshold
                ),
                "best_youden_j": (
                    roc_result.best_youden_j
                ),
            }
        )

    return results


def run_pilot(
    json_path,
    output_directory,
    horizons=DEFAULT_HORIZONS,
    service_radius=45.0,
    maximum_distance=100.0,
    context_gamma=40.0,
):
    experiment_result = (
        load_experiment_result(
            json_path
        )
    )

    output_path = Path(
        output_directory
    )

    output_path.mkdir(
        parents=True,
        exist_ok=True,
    )

    summary_rows = []

    for horizon in horizons:
        (
            observations,
            skipped_current_demand,
        ) = build_observations(
            experiment_result=(
                experiment_result
            ),
            prediction_horizon=(
                float(
                    horizon
                )
            ),
            service_radius=(
                service_radius
            ),
            maximum_distance=(
                maximum_distance
            ),
            context_gamma=(
                context_gamma
            ),
        )

        evaluation_rows = (
            evaluate_observations(
                observations
            )
        )

        for row in evaluation_rows:
            row[
                "prediction_horizon"
            ] = float(
                horizon
            )

            row[
                "skipped_current_demand"
            ] = (
                skipped_current_demand
            )

            summary_rows.append(
                row
            )

        observation_file = (
            output_path
            / (
                "roc_future_entry_"
                f"tau_{float(horizon):g}.csv"
            )
        )

        write_csv(
            observation_file,
            observations,
        )

    summary_file = (
        output_path
        / "roc_future_entry_summary.csv"
    )

    write_csv(
        summary_file,
        summary_rows,
    )

    return summary_rows


def write_csv(
    path,
    rows,
):
    if not rows:
        return

    with Path(
        path
    ).open(
        "w",
        encoding="utf-8",
        newline="",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(
                rows[
                    0
                ].keys()
            ),
        )

        writer.writeheader()

        writer.writerows(
            rows
        )


def print_summary(
    summary_rows,
):
    print()

    print(
        "ROC FUTURE-ENTRY PILOT SUMMARY"
    )

    print(
        "-" * 92
    )

    for row in summary_rows:
        print(
            "tau="
            f"{row['prediction_horizon']:>4g}s "
            f"{row['predictor']} "
            f"AUC={row['auc']:.6f} "
            "J="
            f"{row['best_youden_j']:.6f} "
            "threshold="
            f"{row['best_threshold']:.6f} "
            "n="
            f"{row['n_observations']} "
            "positive="
            f"{row['n_positive']} "
            "negative="
            f"{row['n_negative']} "
            "skipped-active="
            f"{row['skipped_current_demand']}"
        )


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Run the ADULIS future-entry "
            "ROC pilot analysis."
        )
    )

    parser.add_argument(
        "json_path",
        help=(
            "Path to one stored ExperimentResult "
            "JSON file."
        ),
    )

    parser.add_argument(
        "--output",
        default=(
            "analysis/"
            "roc_future_entry_results"
        ),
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

    args = (
        parser.parse_args()
    )

    summary_rows = run_pilot(
        json_path=(
            args.json_path
        ),
        output_directory=(
            args.output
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
