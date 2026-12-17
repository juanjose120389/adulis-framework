# -*- coding: utf-8 -*-
"""
ROC-to-control replay analysis for ADULIS.

Purpose
-------
Translate the previously calibrated predictive operating point into
actual lighting-control decisions and quantify the resulting
energy-service outcomes.

The predictive layer is frozen:

    Predictor: P1 VelocityPredictor
    Horizon: 10 s
    Threshold: 0.5232
    Service radius: 45 m

Control rule
------------
1. Reconstruct the original progressive ADULIS intensity from the
   current user positions.
2. Apply the ROC anticipatory layer ONLY when no user is currently
   within the 45 m service region of the luminaire.
3. If the causal P1 score is >= 0.5232, the luminaire is raised to
   full intensity (1.0).
4. Final intensity is the maximum of the base ADULIS intensity and
   the anticipatory intensity.

This is a post-hoc causal replay over stored trajectories. It does not
use future states to make the control decision.

The script also reconstructs ordinary ADULIS from the same stored
trajectory and compares the reconstructed metrics with the persisted
ADULIS result as an internal consistency check.
"""

import argparse
import csv
import json
from pathlib import Path

from analysis.roc_pilot_analysis import (
    infer_signed_user_states,
)
from model.illumination_reference import (
    DEFAULT_REFERENCE_ILLUMINATION,
)
from roc.predictors import (
    VelocityPredictor,
)


PREDICTION_HORIZON = 10.0
FROZEN_THRESHOLD = 0.5232

SERVICE_RADIUS = 45.0
FULL_INTENSITY_RANGE = 15.0

MINIMUM_INTENSITY = 0.20
MAXIMUM_INTENSITY = 1.00

PREDICTOR_MAXIMUM_DISTANCE = 100.0

NOMINAL_POWER_W = 100.0
BASE_VISIBILITY_M = 100.0
REACTION_TIME_S = 2.0

REFERENCE_ILLUMINATION = (
    DEFAULT_REFERENCE_ILLUMINATION
)

DEFAULT_SCENARIOS = (
    "E10",
    "E03",
    "E01",
    "E04",
    "E08",
    "E09",
    "E14",
    "E15",
)


def load_json(path):
    with Path(path).open(
        "r",
        encoding="utf-8",
    ) as file:
        return json.load(file)


def result_path(
    project_root,
    scenario_id,
    strategy,
):
    return (
        Path(project_root)
        / "results"
        / scenario_id
        / f"{scenario_id}-{strategy}.json"
    )


def reconstruct_streetlight_positions(
    config,
):
    count = int(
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
        for index in range(count)
    ]


def nearest_current_distance(
    streetlight_position,
    user_states,
):
    if not user_states:
        return float("inf")

    return min(
        abs(
            float(
                state["position"]
            )
            - streetlight_position
        )
        for state in user_states
    )


def adulis_intensity_from_distance(
    distance,
):
    if distance <= FULL_INTENSITY_RANGE:
        return MAXIMUM_INTENSITY

    if distance >= SERVICE_RADIUS:
        return MINIMUM_INTENSITY

    fraction = (
        distance
        - FULL_INTENSITY_RANGE
    ) / (
        SERVICE_RADIUS
        - FULL_INTENSITY_RANGE
    )

    return (
        MAXIMUM_INTENSITY
        - (
            MAXIMUM_INTENSITY
            - MINIMUM_INTENSITY
        )
        * fraction
    )


def build_base_adulis_intensities(
    streetlight_positions,
    user_states,
):
    return [
        adulis_intensity_from_distance(
            nearest_current_distance(
                position,
                user_states,
            )
        )
        for position in streetlight_positions
    ]


def is_currently_served(
    streetlight_position,
    user_states,
):
    return (
        nearest_current_distance(
            streetlight_position,
            user_states,
        )
        <= SERVICE_RADIUS
    )


def apply_roc_anticipation(
    streetlight_positions,
    current_user_states,
    signed_user_states,
    base_intensities,
    predictor,
):
    final_intensities = list(
        base_intensities
    )

    decisions = []

    for index, position in enumerate(
        streetlight_positions
    ):
        if is_currently_served(
            position,
            current_user_states,
        ):
            decisions.append(
                {
                    "streetlight_index": index,
                    "score": None,
                    "eligible": False,
                    "activated": False,
                }
            )
            continue

        score = predictor.score(
            streetlight_position=position,
            user_states=signed_user_states,
            prediction_horizon=(
                PREDICTION_HORIZON
            ),
        )

        activated = (
            score
            >= FROZEN_THRESHOLD
        )

        if activated:
            final_intensities[index] = max(
                final_intensities[index],
                MAXIMUM_INTENSITY,
            )

        decisions.append(
            {
                "streetlight_index": index,
                "score": score,
                "eligible": True,
                "activated": activated,
            }
        )

    return (
        final_intensities,
        decisions,
    )


def illumination_for_user(
    user_position,
    streetlight_positions,
    intensities,
    streetlight_height,
):
    total = 0.0

    for position, intensity in zip(
        streetlight_positions,
        intensities,
    ):
        horizontal_distance = (
            user_position
            - position
        )

        total += (
            intensity
            / (
                horizontal_distance
                * horizontal_distance
                + streetlight_height
                * streetlight_height
            )
        )

    return total


def evaluate_intensity_history(
    times,
    user_states_history,
    intensity_history,
    config,
):
    streetlight_positions = (
        reconstruct_streetlight_positions(
            config
        )
    )

    streetlight_height = float(
        config[
            "streetlight_height"
        ]
    )

    environment_factor = float(
        config[
            "environment_visibility_factor"
        ]
    )

    environmental_visibility = (
        BASE_VISIBILITY_M
        * environment_factor
    )

    illumination_values = []
    effective_visibility_values = []
    safety_margins = []

    critical_events = 0

    for time_index, user_states in enumerate(
        user_states_history
    ):
        intensities = (
            intensity_history[
                time_index
            ]
        )

        for user_state in user_states:
            position = float(
                user_state[
                    "position"
                ]
            )

            illumination = (
                illumination_for_user(
                    user_position=position,
                    streetlight_positions=(
                        streetlight_positions
                    ),
                    intensities=intensities,
                    streetlight_height=(
                        streetlight_height
                    ),
                )
            )

            illumination_values.append(
                illumination
            )

            illumination_factor = min(
                1.0,
                illumination
                / REFERENCE_ILLUMINATION,
            )

            effective_visibility = (
                environmental_visibility
                * illumination_factor
            )

            effective_visibility_values.append(
                effective_visibility
            )

            speed = abs(
                float(
                    user_state[
                        "speed"
                    ]
                )
            )

            reaction_distance = (
                speed
                * REACTION_TIME_S
            )

            margin = (
                effective_visibility
                - reaction_distance
            )

            safety_margins.append(
                margin
            )

            if margin < 0.0:
                critical_events += 1

    if not illumination_values:
        raise ValueError(
            "No user-time observations."
        )

    attainment_count = sum(
        1
        for value in illumination_values
        if value
        >= REFERENCE_ILLUMINATION
    )

    attainment_percentage = (
        attainment_count
        / len(illumination_values)
        * 100.0
    )

    average_safety_margin = (
        sum(safety_margins)
        / len(safety_margins)
    )

    critical_event_percentage = (
        critical_events
        / len(safety_margins)
        * 100.0
    )

    total_energy_Wh = 0.0

    for index in range(
        len(times) - 1
    ):
        delta_time = (
            float(
                times[index + 1]
            )
            - float(
                times[index]
            )
        )

        power_W = (
            NOMINAL_POWER_W
            * sum(
                intensity_history[
                    index
                ]
            )
        )

        total_energy_Wh += (
            power_W
            * delta_time
            / 3600.0
        )

    flattened_intensities = [
        intensity
        for time_step in (
            intensity_history
        )
        for intensity in time_step
    ]

    average_intensity = (
        sum(flattened_intensities)
        / len(flattened_intensities)
    )

    # The persisted ADULIS metric defines average power from
    # the arithmetic mean intensity across all recorded states,
    # not as total_energy / elapsed_time. Energy remains
    # interval-integrated using the 60 intervals t=0..59.
    #
    # This distinction is intentional because a 60 s simulation
    # contains 61 recorded states (t=0 through t=60) but only
    # 60 energy intervals.
    number_of_streetlights = int(
        config[
            "number_of_streetlights"
        ]
    )

    average_power_W = (
        NOMINAL_POWER_W
        * number_of_streetlights
        * average_intensity
    )

    return {
        "total_energy_Wh": (
            total_energy_Wh
        ),
        "average_power_W": (
            average_power_W
        ),
        "average_intensity": (
            average_intensity
        ),
        "reference_attainment_percentage": (
            attainment_percentage
        ),
        "average_visibility_reaction_margin_m": (
            average_safety_margin
        ),
        "critical_margin_events": (
            critical_events
        ),
        "critical_margin_event_percentage": (
            critical_event_percentage
        ),
        "user_time_observations": (
            len(safety_margins)
        ),
    }


def replay_scenario(
    baseline_result,
):
    config = baseline_result[
        "config"
    ]

    history = baseline_result[
        "history"
    ]

    times = history[
        "times"
    ]

    user_states_history = history[
        "user_states"
    ]

    streetlight_positions = (
        reconstruct_streetlight_positions(
            config
        )
    )

    predictor = VelocityPredictor(
        maximum_distance=(
            PREDICTOR_MAXIMUM_DISTANCE
        )
    )

    adulis_history = []
    roc_history = []

    eligible_decisions = 0
    anticipatory_activations = 0

    for time_index, current_states in enumerate(
        user_states_history
    ):
        base_intensities = (
            build_base_adulis_intensities(
                streetlight_positions,
                current_states,
            )
        )

        adulis_history.append(
            base_intensities
        )

        # The ROC evaluation only includes observations for
        # which the complete prediction horizon is observable.
        # Apply the same right-censoring rule in the control
        # replay so every anticipatory action can be assigned a
        # TP/FP outcome within the stored simulation window.
        current_time = float(
            times[
                time_index
            ]
        )

        final_time = float(
            times[-1]
        )

        if (
            time_index == 0
            or current_time
            + PREDICTION_HORIZON
            > final_time
        ):
            roc_history.append(
                list(
                    base_intensities
                )
            )
            continue

        signed_states = (
            infer_signed_user_states(
                previous_states=(
                    user_states_history[
                        time_index - 1
                    ]
                ),
                current_states=(
                    current_states
                ),
                previous_time=float(
                    times[
                        time_index - 1
                    ]
                ),
                current_time=float(
                    times[
                        time_index
                    ]
                ),
            )
        )

        (
            roc_intensities,
            decisions,
        ) = apply_roc_anticipation(
            streetlight_positions=(
                streetlight_positions
            ),
            current_user_states=(
                current_states
            ),
            signed_user_states=(
                signed_states
            ),
            base_intensities=(
                base_intensities
            ),
            predictor=predictor,
        )

        roc_history.append(
            roc_intensities
        )

        eligible_decisions += sum(
            1
            for decision in decisions
            if decision[
                "eligible"
            ]
        )

        anticipatory_activations += sum(
            1
            for decision in decisions
            if decision[
                "activated"
            ]
        )

    adulis_metrics = (
        evaluate_intensity_history(
            times=times,
            user_states_history=(
                user_states_history
            ),
            intensity_history=(
                adulis_history
            ),
            config=config,
        )
    )

    roc_metrics = (
        evaluate_intensity_history(
            times=times,
            user_states_history=(
                user_states_history
            ),
            intensity_history=(
                roc_history
            ),
            config=config,
        )
    )

    roc_metrics[
        "eligible_anticipation_decisions"
    ] = eligible_decisions

    roc_metrics[
        "anticipatory_activations"
    ] = anticipatory_activations

    roc_metrics[
        "anticipatory_activation_rate"
    ] = (
        anticipatory_activations
        / eligible_decisions
        if eligible_decisions > 0
        else 0.0
    )

    roc_metrics[
        "replay_horizon_censored"
    ] = True

    roc_metrics[
        "last_eligible_decision_time"
    ] = (
        float(times[-1])
        - PREDICTION_HORIZON
    )

    return {
        "adulis_replay": (
            adulis_metrics
        ),
        "roc_adulis": (
            roc_metrics
        ),
    }


def extract_persisted_metrics(
    result,
):
    metrics = result[
        "metrics"
    ]

    observations = sum(
        len(states)
        for states in result[
            "history"
        ][
            "user_states"
        ]
    )

    critical_events = float(
        metrics[
            "safety"
        ][
            "critical_visibility_events"
        ]
    )

    return {
        "total_energy_Wh": float(
            metrics[
                "energy"
            ][
                "total_energy_Wh"
            ]
        ),
        "average_power_W": float(
            metrics[
                "energy"
            ][
                "average_power_W"
            ]
        ),
        "average_intensity": float(
            metrics[
                "control"
            ][
                "average_intensity"
            ]
        ),
        "reference_attainment_percentage": float(
            metrics[
                "illumination"
            ][
                "reference_compliance_percentage"
            ]
        ),
        "average_visibility_reaction_margin_m": float(
            metrics[
                "safety"
            ][
                "average_safety_margin"
            ]
        ),
        "critical_margin_events": (
            critical_events
        ),
        "critical_margin_event_percentage": (
            critical_events
            / observations
            * 100.0
            if observations > 0
            else 0.0
        ),
        "user_time_observations": (
            observations
        ),
    }


def validate_adulis_replay(
    replay_metrics,
    persisted_metrics,
    tolerance=1e-8,
):
    metric_names = (
        "total_energy_Wh",
        "average_power_W",
        "average_intensity",
        "reference_attainment_percentage",
        "average_visibility_reaction_margin_m",
        "critical_margin_events",
        "critical_margin_event_percentage",
    )

    differences = {}

    for name in metric_names:
        difference = (
            replay_metrics[name]
            - persisted_metrics[name]
        )

        differences[
            name
        ] = difference

        if abs(
            difference
        ) > tolerance:
            raise AssertionError(
                "ADULIS replay mismatch for "
                f"{name}: "
                f"replay={replay_metrics[name]}, "
                f"stored={persisted_metrics[name]}, "
                f"diff={difference}"
            )

    return differences


def percentage_change(
    new_value,
    reference_value,
):
    if reference_value == 0.0:
        return 0.0

    return (
        new_value
        - reference_value
    ) / reference_value * 100.0


def build_comparison_row(
    scenario_id,
    baseline_metrics,
    adulis_metrics,
    roc_metrics,
):
    return {
        "scenario": scenario_id,

        "bl_energy_Wh": (
            baseline_metrics[
                "total_energy_Wh"
            ]
        ),
        "ad_energy_Wh": (
            adulis_metrics[
                "total_energy_Wh"
            ]
        ),
        "roc_energy_Wh": (
            roc_metrics[
                "total_energy_Wh"
            ]
        ),

        "roc_vs_bl_energy_change_pct": (
            percentage_change(
                roc_metrics[
                    "total_energy_Wh"
                ],
                baseline_metrics[
                    "total_energy_Wh"
                ],
            )
        ),
        "roc_vs_ad_energy_change_pct": (
            percentage_change(
                roc_metrics[
                    "total_energy_Wh"
                ],
                adulis_metrics[
                    "total_energy_Wh"
                ],
            )
        ),

        "bl_attainment_pct": (
            baseline_metrics[
                "reference_attainment_percentage"
            ]
        ),
        "ad_attainment_pct": (
            adulis_metrics[
                "reference_attainment_percentage"
            ]
        ),
        "roc_attainment_pct": (
            roc_metrics[
                "reference_attainment_percentage"
            ]
        ),

        "roc_minus_bl_attainment_pp": (
            roc_metrics[
                "reference_attainment_percentage"
            ]
            - baseline_metrics[
                "reference_attainment_percentage"
            ]
        ),
        "roc_minus_ad_attainment_pp": (
            roc_metrics[
                "reference_attainment_percentage"
            ]
            - adulis_metrics[
                "reference_attainment_percentage"
            ]
        ),

        "bl_margin_m": (
            baseline_metrics[
                "average_visibility_reaction_margin_m"
            ]
        ),
        "ad_margin_m": (
            adulis_metrics[
                "average_visibility_reaction_margin_m"
            ]
        ),
        "roc_margin_m": (
            roc_metrics[
                "average_visibility_reaction_margin_m"
            ]
        ),

        "roc_minus_bl_margin_m": (
            roc_metrics[
                "average_visibility_reaction_margin_m"
            ]
            - baseline_metrics[
                "average_visibility_reaction_margin_m"
            ]
        ),
        "roc_minus_ad_margin_m": (
            roc_metrics[
                "average_visibility_reaction_margin_m"
            ]
            - adulis_metrics[
                "average_visibility_reaction_margin_m"
            ]
        ),

        "bl_critical_pct": (
            baseline_metrics[
                "critical_margin_event_percentage"
            ]
        ),
        "ad_critical_pct": (
            adulis_metrics[
                "critical_margin_event_percentage"
            ]
        ),
        "roc_critical_pct": (
            roc_metrics[
                "critical_margin_event_percentage"
            ]
        ),

        "roc_minus_bl_critical_pp": (
            roc_metrics[
                "critical_margin_event_percentage"
            ]
            - baseline_metrics[
                "critical_margin_event_percentage"
            ]
        ),
        "roc_minus_ad_critical_pp": (
            roc_metrics[
                "critical_margin_event_percentage"
            ]
            - adulis_metrics[
                "critical_margin_event_percentage"
            ]
        ),

        "eligible_anticipation_decisions": (
            roc_metrics[
                "eligible_anticipation_decisions"
            ]
        ),
        "anticipatory_activations": (
            roc_metrics[
                "anticipatory_activations"
            ]
        ),
        "anticipatory_activation_rate": (
            roc_metrics[
                "anticipatory_activation_rate"
            ]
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
        writer.writerows(
            rows
        )


def run_replay_panel(
    project_root=".",
    scenarios=DEFAULT_SCENARIOS,
    output_directory=(
        "analysis/"
        "roc_control_replay_results"
    ),
):
    rows = []

    for scenario_id in scenarios:
        baseline_path = result_path(
            project_root,
            scenario_id,
            "BL",
        )

        adulis_path = result_path(
            project_root,
            scenario_id,
            "AD",
        )

        if not baseline_path.exists():
            raise FileNotFoundError(
                baseline_path
            )

        if not adulis_path.exists():
            raise FileNotFoundError(
                adulis_path
            )

        baseline_result = load_json(
            baseline_path
        )

        persisted_adulis_result = load_json(
            adulis_path
        )

        replay = replay_scenario(
            baseline_result
        )

        baseline_metrics = (
            extract_persisted_metrics(
                baseline_result
            )
        )

        persisted_adulis_metrics = (
            extract_persisted_metrics(
                persisted_adulis_result
            )
        )

        replay_adulis_metrics = (
            replay[
                "adulis_replay"
            ]
        )

        validate_adulis_replay(
            replay_metrics=(
                replay_adulis_metrics
            ),
            persisted_metrics=(
                persisted_adulis_metrics
            ),
        )

        row = build_comparison_row(
            scenario_id=scenario_id,
            baseline_metrics=(
                baseline_metrics
            ),
            adulis_metrics=(
                persisted_adulis_metrics
            ),
            roc_metrics=(
                replay[
                    "roc_adulis"
                ]
            ),
        )

        rows.append(
            row
        )

    output_path = (
        Path(project_root)
        / output_directory
    )

    output_path.mkdir(
        parents=True,
        exist_ok=True,
    )

    csv_path = (
        output_path
        / "roc_control_replay_summary.csv"
    )

    write_csv(
        csv_path,
        rows,
    )

    return (
        rows,
        csv_path,
    )


def print_protocol():
    print()
    print(
        "ROC-TO-CONTROL REPLAY PROTOCOL"
    )
    print(
        "-" * 110
    )

    print(
        "Base controller      : Progressive ADULIS"
    )

    print(
        "Predictor            : P1 VelocityPredictor"
    )

    print(
        "Prediction horizon   : "
        f"{PREDICTION_HORIZON:g} s"
    )

    print(
        "Frozen threshold     : "
        f"{FROZEN_THRESHOLD:.4f}"
    )

    print(
        "Service radius       : "
        f"{SERVICE_RADIUS:g} m"
    )

    print(
        "Anticipatory action  : "
        "full intensity only outside current 45 m service region"
    )

    print(
        "Decision causality   : "
        "current and previous states only"
    )

    print(
        "Horizon censoring    : "
        "new ROC actions only when t + tau <= final_time"
    )

    print(
        "Replay validation    : "
        "reconstructed ADULIS must match stored ADULIS metrics"
    )


def print_results(
    rows,
):
    print()
    print(
        "ROC CONTROL REPLAY RESULTS"
    )
    print(
        "-" * 150
    )

    header = (
        f"{'ID':<5}"
        f"{'BL E':>10}"
        f"{'AD E':>10}"
        f"{'ROC E':>10}"
        f"{'ROC-BL %':>11}"
        f"{'ROC-AD %':>11}"
        f"{'BL ATT':>10}"
        f"{'AD ATT':>10}"
        f"{'ROC ATT':>10}"
        f"{'ROC-AD pp':>11}"
        f"{'AD M':>10}"
        f"{'ROC M':>10}"
        f"{'dM':>9}"
        f"{'AD C%':>10}"
        f"{'ROC C%':>10}"
        f"{'dC pp':>9}"
        f"{'ANT':>8}"
    )

    print(
        header
    )
    print(
        "-" * 150
    )

    for row in rows:
        print(
            f"{row['scenario']:<5}"
            f"{row['bl_energy_Wh']:>10.4f}"
            f"{row['ad_energy_Wh']:>10.4f}"
            f"{row['roc_energy_Wh']:>10.4f}"
            f"{row['roc_vs_bl_energy_change_pct']:>11.2f}"
            f"{row['roc_vs_ad_energy_change_pct']:>11.2f}"
            f"{row['bl_attainment_pct']:>10.2f}"
            f"{row['ad_attainment_pct']:>10.2f}"
            f"{row['roc_attainment_pct']:>10.2f}"
            f"{row['roc_minus_ad_attainment_pp']:>11.2f}"
            f"{row['ad_margin_m']:>10.2f}"
            f"{row['roc_margin_m']:>10.2f}"
            f"{row['roc_minus_ad_margin_m']:>9.2f}"
            f"{row['ad_critical_pct']:>10.2f}"
            f"{row['roc_critical_pct']:>10.2f}"
            f"{row['roc_minus_ad_critical_pp']:>9.2f}"
            f"{row['anticipatory_activations']:>8}"
        )


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Replay the frozen ROC operating point "
            "as an anticipatory layer over ADULIS."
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
            "roc_control_replay_results"
        ),
    )

    parser.add_argument(
        "--scenarios",
        nargs="*",
        default=list(
            DEFAULT_SCENARIOS
        ),
    )

    args = parser.parse_args()

    print_protocol()

    (
        rows,
        csv_path,
    ) = run_replay_panel(
        project_root=args.project_root,
        scenarios=tuple(
            args.scenarios
        ),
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
