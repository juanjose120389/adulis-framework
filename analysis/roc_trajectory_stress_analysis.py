# -*- coding: utf-8 -*-
"""
Trajectory-stress analysis for the ROC-assisted ADULIS controller.

This script evaluates T01-T12 without modifying the original E01-E40
campaign. It keeps the previously calibrated predictive layer frozen:

    Predictor        : P1 VelocityPredictor
    Horizon          : 10 s
    Threshold        : 0.5232
    Service radius   : 45 m

The analysis has three layers:

1. Generate deterministic true trajectories with reversals,
   stop/restart events, and opposing approaches.
2. Evaluate future-entry prediction using only causal information.
3. Replay Baseline, progressive ADULIS, and ROC-ADULIS over the same
   trajectories and quantify energy-service consequences.

A perturbation scheduled at time t is applied after x(t) is observed
and after the ROC decision at t. It therefore affects movement during
[t, t + 1). This intentionally prevents P1 from receiving advance
knowledge of the perturbation.
"""

import argparse
import csv
from pathlib import Path

from experiments.stress_scenario_catalog import (
    DURATION_S,
    TIME_STEP_S,
    PREDICTION_HORIZON_S,
    ROC_THRESHOLD,
    SERVICE_RADIUS_M,
    NUMBER_OF_STREETLIGHTS,
    STREETLIGHT_SPACING_M,
    STREETLIGHT_HEIGHT_M,
    ENVIRONMENT_VISIBILITY_FACTOR,
    get_stress_scenario,
    iter_stress_scenarios,
)
from model.illumination_reference import (
    DEFAULT_REFERENCE_ILLUMINATION,
)
from roc.predictors import (
    VelocityPredictor,
)
from roc.roc_evaluator import (
    ROCEvaluator,
)


MINIMUM_INTENSITY = 0.20
MAXIMUM_INTENSITY = 1.00
FULL_INTENSITY_RANGE_M = 15.0
PREDICTOR_MAXIMUM_DISTANCE_M = 100.0

NOMINAL_POWER_W = 100.0
BASE_VISIBILITY_M = 100.0
REACTION_TIME_S = 2.0

REFERENCE_ILLUMINATION = (
    DEFAULT_REFERENCE_ILLUMINATION
)

LAST_VALID_ROC_TIME = (
    DURATION_S
    - PREDICTION_HORIZON_S
)

# E10 calibration values from the frozen operating-point experiment.
CALIBRATION_TPR = 1.0
CALIBRATION_FPR = (
    4.0
    / 781.0
)

GENERALIZATION_MIN_TPR = 0.95
GENERALIZATION_MAX_FPR = 0.02
GENERALIZATION_MIN_DELTA_TPR = -0.05
GENERALIZATION_MAX_DELTA_FPR = 0.02

ROBUST_MIN_TPR = 0.95
ROBUST_MAX_FPR = 0.02

GRACEFUL_MIN_TPR = 0.90
GRACEFUL_MAX_FPR = 0.05


def streetlight_positions():
    return [
        index
        * STREETLIGHT_SPACING_M
        for index in range(
            NUMBER_OF_STREETLIGHTS
        )
    ]


def _event_lookup(
    scenario,
):
    lookup = {}

    for event in scenario.events:
        key = float(
            event.time
        )

        lookup.setdefault(
            key,
            [],
        ).append(
            event
        )

    return lookup


def generate_true_trajectory(
    scenario,
):
    """
    Generate the exact deterministic trajectory for one stress scenario.

    State convention:
    - history at t stores x(t) and the velocity in force immediately
      before any event scheduled at t;
    - events at t are then applied;
    - the resulting velocity moves the user through [t, t + 1).
    """

    positions = {
        user.user_id: float(
            user.initial_position
        )
        for user in scenario.users
    }

    velocities = {
        user.user_id: float(
            user.initial_velocity
        )
        for user in scenario.users
    }

    events_by_time = (
        _event_lookup(
            scenario
        )
    )

    history = []

    number_of_steps = int(
        round(
            DURATION_S
            / TIME_STEP_S
        )
    )

    for step in range(
        number_of_steps + 1
    ):
        time_value = (
            step
            * TIME_STEP_S
        )

        states = []

        for user in scenario.users:
            states.append(
                {
                    "user_id": (
                        user.user_id
                    ),
                    "position": (
                        positions[
                            user.user_id
                        ]
                    ),
                    "speed": (
                        velocities[
                            user.user_id
                        ]
                    ),
                }
            )

        history.append(
            {
                "time": (
                    time_value
                ),
                "users": states,
            }
        )

        for event in events_by_time.get(
            time_value,
            [],
        ):
            velocities[
                event.user_id
            ] = float(
                event.new_velocity
            )

        if step == number_of_steps:
            break

        for user in scenario.users:
            user_id = (
                user.user_id
            )

            positions[
                user_id
            ] += (
                velocities[
                    user_id
                ]
                * TIME_STEP_S
            )

    return history


def index_states(
    states,
):
    return {
        state[
            "user_id"
        ]: state
        for state in states
    }


def infer_signed_user_states(
    previous_states,
    current_states,
    previous_time,
    current_time,
):
    delta_time = (
        float(
            current_time
        )
        - float(
            previous_time
        )
    )

    if delta_time <= 0.0:
        raise ValueError(
            "Timestamps must be strictly increasing."
        )

    previous_by_id = (
        index_states(
            previous_states
        )
    )

    signed_states = []

    for current_state in current_states:
        user_id = current_state[
            "user_id"
        ]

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

        signed_velocity = (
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
                    signed_velocity
                ),
            }
        )

    return signed_states


def nearest_current_distance(
    light_position,
    user_states,
):
    if not user_states:
        return float(
            "inf"
        )

    return min(
        abs(
            float(
                state[
                    "position"
                ]
            )
            - light_position
        )
        for state in user_states
    )


def is_currently_served(
    light_position,
    user_states,
):
    return (
        nearest_current_distance(
            light_position,
            user_states,
        )
        <= SERVICE_RADIUS_M
    )


def future_entry_label(
    history,
    current_index,
    light_position,
):
    """
    Future-entry ground truth.

    Returns None when the luminaire is already serving at least one
    user at the current time. Otherwise, returns 1 if at least one user
    enters the <=45 m service region during the strictly future
    interval (t, t + tau], and 0 otherwise.

    The trajectory uses discrete 1 s simulation states; no interpolation
    is performed.
    """

    current_states = history[
        current_index
    ][
        "users"
    ]

    if is_currently_served(
        light_position,
        current_states,
    ):
        return None

    current_time = float(
        history[
            current_index
        ][
            "time"
        ]
    )

    horizon_end = (
        current_time
        + PREDICTION_HORIZON_S
    )

    for future_entry in history[
        current_index + 1:
    ]:
        future_time = float(
            future_entry[
                "time"
            ]
        )

        if future_time > horizon_end:
            break

        for user_state in future_entry[
            "users"
        ]:
            if abs(
                float(
                    user_state[
                        "position"
                    ]
                )
                - light_position
            ) <= SERVICE_RADIUS_M:
                return 1

    return 0


def classify_prediction(
    prediction,
    label,
):
    if prediction == 1 and label == 1:
        return "TP"

    if prediction == 1 and label == 0:
        return "FP"

    if prediction == 0 and label == 1:
        return "FN"

    return "TN"


def build_roc_observations(
    history,
):
    predictor = VelocityPredictor(
        maximum_distance=(
            PREDICTOR_MAXIMUM_DISTANCE_M
        )
    )

    lights = (
        streetlight_positions()
    )

    observations = []

    for current_index in range(
        1,
        len(
            history
        ),
    ):
        current_time = float(
            history[
                current_index
            ][
                "time"
            ]
        )

        if (
            current_time
            + PREDICTION_HORIZON_S
            > DURATION_S
        ):
            continue

        previous_entry = history[
            current_index - 1
        ]

        current_entry = history[
            current_index
        ]

        signed_states = (
            infer_signed_user_states(
                previous_states=(
                    previous_entry[
                        "users"
                    ]
                ),
                current_states=(
                    current_entry[
                        "users"
                    ]
                ),
                previous_time=(
                    previous_entry[
                        "time"
                    ]
                ),
                current_time=(
                    current_entry[
                        "time"
                    ]
                ),
            )
        )

        for light_index, light_position in enumerate(
            lights
        ):
            if is_currently_served(
                light_position,
                current_entry[
                    "users"
                ],
            ):
                continue

            score = predictor.score(
                streetlight_position=(
                    light_position
                ),
                user_states=(
                    signed_states
                ),
                prediction_horizon=(
                    PREDICTION_HORIZON_S
                ),
            )

            prediction = int(
                score
                >= ROC_THRESHOLD
            )

            label = future_entry_label(
                history=history,
                current_index=(
                    current_index
                ),
                light_position=(
                    light_position
                ),
            )

            if label is None:
                continue

            observations.append(
                {
                    "time": (
                        current_time
                    ),
                    "light_index": (
                        light_index
                    ),
                    "light_position": (
                        light_position
                    ),
                    "score": (
                        score
                    ),
                    "prediction": (
                        prediction
                    ),
                    "label": (
                        label
                    ),
                    "outcome": (
                        classify_prediction(
                            prediction,
                            label,
                        )
                    ),
                }
            )

    return observations


def _safe_divide(
    numerator,
    denominator,
):
    if denominator == 0:
        return None

    return (
        numerator
        / denominator
    )


def predictive_metrics(
    observations,
):
    counts = {
        "TP": 0,
        "FP": 0,
        "FN": 0,
        "TN": 0,
    }

    for observation in observations:
        counts[
            observation[
                "outcome"
            ]
        ] += 1

    tp = counts[
        "TP"
    ]
    fp = counts[
        "FP"
    ]
    fn = counts[
        "FN"
    ]
    tn = counts[
        "TN"
    ]

    tpr = _safe_divide(
        tp,
        tp + fn,
    )

    fpr = _safe_divide(
        fp,
        fp + tn,
    )

    precision = _safe_divide(
        tp,
        tp + fp,
    )

    activation_rate = _safe_divide(
        tp + fp,
        len(
            observations
        ),
    )

    labels = [
        observation[
            "label"
        ]
        for observation in observations
    ]

    scores = [
        observation[
            "score"
        ]
        for observation in observations
    ]

    auc = None

    if (
        labels
        and 0 in labels
        and 1 in labels
    ):
        evaluator = (
            ROCEvaluator()
        )

        auc = evaluator.evaluate(
            labels,
            scores,
        ).auc

    delta_tpr = (
        None
        if tpr is None
        else tpr
        - CALIBRATION_TPR
    )

    delta_fpr = (
        None
        if fpr is None
        else fpr
        - CALIBRATION_FPR
    )

    generalization_pass = (
        tpr is not None
        and fpr is not None
        and tpr
        >= GENERALIZATION_MIN_TPR
        and fpr
        <= GENERALIZATION_MAX_FPR
        and delta_tpr
        >= GENERALIZATION_MIN_DELTA_TPR
        and delta_fpr
        <= GENERALIZATION_MAX_DELTA_FPR
    )

    return {
        "auc": auc,
        "TP": tp,
        "FP": fp,
        "FN": fn,
        "TN": tn,
        "TPR": tpr,
        "FPR": fpr,
        "precision": precision,
        "activation_rate": (
            activation_rate
        ),
        "delta_TPR_vs_E10": (
            delta_tpr
        ),
        "delta_FPR_vs_E10": (
            delta_fpr
        ),
        "generalization_pass": (
            generalization_pass
        ),
    }


def adulis_intensity_from_distance(
    distance,
):
    if distance <= FULL_INTENSITY_RANGE_M:
        return MAXIMUM_INTENSITY

    if distance >= SERVICE_RADIUS_M:
        return MINIMUM_INTENSITY

    fraction = (
        distance
        - FULL_INTENSITY_RANGE_M
    ) / (
        SERVICE_RADIUS_M
        - FULL_INTENSITY_RANGE_M
    )

    return (
        MAXIMUM_INTENSITY
        - (
            MAXIMUM_INTENSITY
            - MINIMUM_INTENSITY
        )
        * fraction
    )


def baseline_intensities(
    current_states,
):
    values = []

    for light_position in (
        streetlight_positions()
    ):
        distance = (
            nearest_current_distance(
                light_position,
                current_states,
            )
        )

        if distance <= SERVICE_RADIUS_M:
            values.append(
                MAXIMUM_INTENSITY
            )
        else:
            values.append(
                MINIMUM_INTENSITY
            )

    return values


def adulis_intensities(
    current_states,
):
    return [
        adulis_intensity_from_distance(
            nearest_current_distance(
                light_position,
                current_states,
            )
        )
        for light_position in (
            streetlight_positions()
        )
    ]


def illumination_for_user(
    user_position,
    intensities,
):
    total = 0.0

    for light_position, intensity in zip(
        streetlight_positions(),
        intensities,
    ):
        horizontal_distance = (
            user_position
            - light_position
        )

        total += (
            intensity
            / (
                horizontal_distance
                * horizontal_distance
                + STREETLIGHT_HEIGHT_M
                * STREETLIGHT_HEIGHT_M
            )
        )

    return total


def evaluate_intensity_history(
    history,
    intensity_history,
):
    illumination_values = []
    safety_margins = []
    critical_events = 0

    environmental_visibility = (
        BASE_VISIBILITY_M
        * ENVIRONMENT_VISIBILITY_FACTOR
    )

    for entry, intensities in zip(
        history,
        intensity_history,
    ):
        for user_state in entry[
            "users"
        ]:
            illumination = (
                illumination_for_user(
                    user_position=float(
                        user_state[
                            "position"
                        ]
                    ),
                    intensities=(
                        intensities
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

            iavs = (
                environmental_visibility
                * illumination_factor
            )

            reaction_distance = (
                abs(
                    float(
                        user_state[
                            "speed"
                        ]
                    )
                )
                * REACTION_TIME_S
            )

            margin = (
                iavs
                - reaction_distance
            )

            safety_margins.append(
                margin
            )

            if margin < 0.0:
                critical_events += 1

    attainment_count = sum(
        value
        >= REFERENCE_ILLUMINATION
        for value in illumination_values
    )

    attainment_percentage = (
        attainment_count
        / len(
            illumination_values
        )
        * 100.0
    )

    average_margin = (
        sum(
            safety_margins
        )
        / len(
            safety_margins
        )
    )

    critical_percentage = (
        critical_events
        / len(
            safety_margins
        )
        * 100.0
    )

    total_energy_Wh = 0.0

    for index in range(
        len(
            history
        ) - 1
    ):
        delta_time = (
            float(
                history[
                    index + 1
                ][
                    "time"
                ]
            )
            - float(
                history[
                    index
                ][
                    "time"
                ]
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

    flattened = [
        intensity
        for values in intensity_history
        for intensity in values
    ]

    average_intensity = (
        sum(
            flattened
        )
        / len(
            flattened
        )
    )

    average_power_W = (
        NOMINAL_POWER_W
        * NUMBER_OF_STREETLIGHTS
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
            average_margin
        ),
        "critical_margin_events": (
            critical_events
        ),
        "critical_margin_event_percentage": (
            critical_percentage
        ),
    }


def replay_controls(
    history,
):
    predictor = VelocityPredictor(
        maximum_distance=(
            PREDICTOR_MAXIMUM_DISTANCE_M
        )
    )

    lights = (
        streetlight_positions()
    )

    bl_history = []
    ad_history = []
    roc_history = []

    activation_records = []
    eligible_decisions = 0

    for current_index, current_entry in enumerate(
        history
    ):
        current_time = float(
            current_entry[
                "time"
            ]
        )

        current_states = (
            current_entry[
                "users"
            ]
        )

        bl_values = (
            baseline_intensities(
                current_states
            )
        )

        ad_values = (
            adulis_intensities(
                current_states
            )
        )

        roc_values = list(
            ad_values
        )

        bl_history.append(
            bl_values
        )

        ad_history.append(
            ad_values
        )

        if (
            current_index == 0
            or current_time
            + PREDICTION_HORIZON_S
            > DURATION_S
        ):
            roc_history.append(
                roc_values
            )
            continue

        previous_entry = history[
            current_index - 1
        ]

        signed_states = (
            infer_signed_user_states(
                previous_states=(
                    previous_entry[
                        "users"
                    ]
                ),
                current_states=(
                    current_states
                ),
                previous_time=(
                    previous_entry[
                        "time"
                    ]
                ),
                current_time=(
                    current_time
                ),
            )
        )

        for light_index, light_position in enumerate(
            lights
        ):
            if is_currently_served(
                light_position,
                current_states,
            ):
                continue

            eligible_decisions += 1

            score = predictor.score(
                streetlight_position=(
                    light_position
                ),
                user_states=(
                    signed_states
                ),
                prediction_horizon=(
                    PREDICTION_HORIZON_S
                ),
            )

            if (
                score
                >= ROC_THRESHOLD
            ):
                roc_values[
                    light_index
                ] = max(
                    roc_values[
                        light_index
                    ],
                    MAXIMUM_INTENSITY,
                )

                activation_records.append(
                    {
                        "time": (
                            current_time
                        ),
                        "light_index": (
                            light_index
                        ),
                        "score": (
                            score
                        ),
                    }
                )

        roc_history.append(
            roc_values
        )

    return {
        "baseline_history": (
            bl_history
        ),
        "adulis_history": (
            ad_history
        ),
        "roc_adulis_history": (
            roc_history
        ),
        "eligible_decisions": (
            eligible_decisions
        ),
        "activation_records": (
            activation_records
        ),
        "anticipatory_activations": (
            len(
                activation_records
            )
        ),
    }


def build_event_windows(
    scenario,
):
    windows = []

    for event in scenario.events:
        start_time = float(
            event.time
        )

        end_time = min(
            start_time
            + PREDICTION_HORIZON_S,
            LAST_VALID_ROC_TIME,
        )

        windows.append(
            {
                "scenario_id": (
                    scenario.scenario_id
                ),
                "event_id": (
                    event.event_id
                ),
                "event_type": (
                    event.event_type
                ),
                "user_id": (
                    event.user_id
                ),
                "start_time": (
                    start_time
                ),
                "end_time": (
                    end_time
                ),
            }
        )

    return windows


def observations_in_window(
    observations,
    start_time,
    end_time,
):
    return [
        observation
        for observation in observations
        if (
            start_time
            <= float(
                observation[
                    "time"
                ]
            )
            <= end_time
        )
    ]


def next_event_time_for_user(
    scenario,
    event,
):
    future_times = [
        float(
            candidate.time
        )
        for candidate in scenario.events
        if (
            candidate.user_id
            == event.user_id
            and candidate.time
            > event.time
        )
    ]

    if not future_times:
        return None

    return min(
        future_times
    )


def compute_recovery_time(
    observations,
    scenario,
    event,
):
    """
    Scenario-level prediction recovery.

    Recovery is the first start time of three consecutive eligible
    timestamps at which every eligible luminaire decision is correctly
    classified. To avoid attributing recovery across a second
    perturbation of the same user, the search stops immediately before
    that user's next event. Otherwise it ends at t=50 s.
    """

    start_time = int(
        event.time
    )

    next_event_time = (
        next_event_time_for_user(
            scenario,
            event,
        )
    )

    search_end = int(
        LAST_VALID_ROC_TIME
    )

    if (
        next_event_time
        is not None
    ):
        search_end = min(
            search_end,
            int(
                next_event_time
            ) - 1,
        )

    by_time = {}

    for observation in observations:
        time_value = int(
            round(
                float(
                    observation[
                        "time"
                    ]
                )
            )
        )

        by_time.setdefault(
            time_value,
            [],
        ).append(
            observation
        )

    consecutive = 0
    first_in_streak = None

    for time_value in range(
        start_time,
        search_end + 1,
    ):
        current = by_time.get(
            time_value,
            [],
        )

        if not current:
            consecutive = 0
            first_in_streak = None
            continue

        all_correct = all(
            observation[
                "prediction"
            ]
            == observation[
                "label"
            ]
            for observation in current
        )

        if all_correct:
            if consecutive == 0:
                first_in_streak = (
                    time_value
                )

            consecutive += 1

            if consecutive >= 3:
                return (
                    float(
                        first_in_streak
                    )
                    - float(
                        event.time
                    )
                )
        else:
            consecutive = 0
            first_in_streak = None

    return None


def event_window_rows(
    scenario,
    observations,
):
    rows = []

    event_by_id = {
        event.event_id: event
        for event in scenario.events
    }

    for window in build_event_windows(
        scenario
    ):
        selected = (
            observations_in_window(
                observations,
                window[
                    "start_time"
                ],
                window[
                    "end_time"
                ],
            )
        )

        metrics = (
            predictive_metrics(
                selected
            )
            if selected
            else {
                "auc": None,
                "TP": 0,
                "FP": 0,
                "FN": 0,
                "TN": 0,
                "TPR": None,
                "FPR": None,
                "precision": None,
                "activation_rate": None,
                "delta_TPR_vs_E10": None,
                "delta_FPR_vs_E10": None,
                "generalization_pass": False,
            }
        )

        event = event_by_id[
            window[
                "event_id"
            ]
        ]

        rows.append(
            {
                **window,
                "observations": (
                    len(
                        selected
                    )
                ),
                "TP": metrics[
                    "TP"
                ],
                "FP": metrics[
                    "FP"
                ],
                "FN": metrics[
                    "FN"
                ],
                "TN": metrics[
                    "TN"
                ],
                "TPR": metrics[
                    "TPR"
                ],
                "FPR": metrics[
                    "FPR"
                ],
                "precision": metrics[
                    "precision"
                ],
                "recovery_time_s": (
                    compute_recovery_time(
                        observations=(
                            observations
                        ),
                        scenario=(
                            scenario
                        ),
                        event=(
                            event
                        ),
                    )
                ),
            }
        )

    return rows


def classify_robustness(
    predictive,
    bl_metrics,
    roc_metrics,
):
    tpr = predictive[
        "TPR"
    ]

    fpr = predictive[
        "FPR"
    ]

    if (
        tpr is not None
        and fpr is not None
        and tpr
        >= ROBUST_MIN_TPR
        and fpr
        <= ROBUST_MAX_FPR
    ):
        return "ROBUST"

    if (
        tpr is not None
        and fpr is not None
        and tpr
        >= GRACEFUL_MIN_TPR
        and fpr
        <= GRACEFUL_MAX_FPR
        and roc_metrics[
            "total_energy_Wh"
        ]
        < bl_metrics[
            "total_energy_Wh"
        ]
    ):
        return "GRACEFUL_DEGRADATION"

    return "SEVERE_DEGRADATION"


def percent_change(
    new_value,
    reference_value,
):
    if reference_value == 0.0:
        return None

    return (
        (
            new_value
            - reference_value
        )
        / reference_value
        * 100.0
    )


def analyse_scenario(
    scenario,
):
    history = (
        generate_true_trajectory(
            scenario
        )
    )

    observations = (
        build_roc_observations(
            history
        )
    )

    predictive = (
        predictive_metrics(
            observations
        )
    )

    replay = (
        replay_controls(
            history
        )
    )

    if (
        replay[
            "eligible_decisions"
        ]
        != len(
            observations
        )
    ):
        raise AssertionError(
            f"{scenario.scenario_id}: ROC and replay eligibility differ."
        )

    positive_decisions = (
        predictive[
            "TP"
        ]
        + predictive[
            "FP"
        ]
    )

    if (
        replay[
            "anticipatory_activations"
        ]
        != positive_decisions
    ):
        raise AssertionError(
            f"{scenario.scenario_id}: ANT != TP + FP."
        )

    bl_metrics = (
        evaluate_intensity_history(
            history,
            replay[
                "baseline_history"
            ],
        )
    )

    ad_metrics = (
        evaluate_intensity_history(
            history,
            replay[
                "adulis_history"
            ],
        )
    )

    roc_metrics = (
        evaluate_intensity_history(
            history,
            replay[
                "roc_adulis_history"
            ],
        )
    )

    robustness = (
        classify_robustness(
            predictive,
            bl_metrics,
            roc_metrics,
        )
    )

    summary = {
        "scenario_id": (
            scenario.scenario_id
        ),
        "description": (
            scenario.description
        ),
        "users": (
            len(
                scenario.users
            )
        ),
        "events": (
            len(
                scenario.events
            )
        ),
        "auc": predictive[
            "auc"
        ],
        "TP": predictive[
            "TP"
        ],
        "FP": predictive[
            "FP"
        ],
        "FN": predictive[
            "FN"
        ],
        "TN": predictive[
            "TN"
        ],
        "TPR": predictive[
            "TPR"
        ],
        "FPR": predictive[
            "FPR"
        ],
        "precision": predictive[
            "precision"
        ],
        "activation_rate": predictive[
            "activation_rate"
        ],
        "delta_TPR_vs_E10": predictive[
            "delta_TPR_vs_E10"
        ],
        "delta_FPR_vs_E10": predictive[
            "delta_FPR_vs_E10"
        ],
        "generalization_pass": predictive[
            "generalization_pass"
        ],
        "anticipatory_activations": replay[
            "anticipatory_activations"
        ],
        "eligible_decisions": replay[
            "eligible_decisions"
        ],
        "bl_energy_Wh": bl_metrics[
            "total_energy_Wh"
        ],
        "ad_energy_Wh": ad_metrics[
            "total_energy_Wh"
        ],
        "roc_energy_Wh": roc_metrics[
            "total_energy_Wh"
        ],
        "roc_vs_bl_energy_percent": (
            percent_change(
                roc_metrics[
                    "total_energy_Wh"
                ],
                bl_metrics[
                    "total_energy_Wh"
                ],
            )
        ),
        "roc_vs_ad_energy_percent": (
            percent_change(
                roc_metrics[
                    "total_energy_Wh"
                ],
                ad_metrics[
                    "total_energy_Wh"
                ],
            )
        ),
        "bl_attainment_percent": bl_metrics[
            "reference_attainment_percentage"
        ],
        "ad_attainment_percent": ad_metrics[
            "reference_attainment_percentage"
        ],
        "roc_attainment_percent": roc_metrics[
            "reference_attainment_percentage"
        ],
        "delta_attainment_pp": (
            roc_metrics[
                "reference_attainment_percentage"
            ]
            - ad_metrics[
                "reference_attainment_percentage"
            ]
        ),
        "ad_margin_m": ad_metrics[
            "average_visibility_reaction_margin_m"
        ],
        "roc_margin_m": roc_metrics[
            "average_visibility_reaction_margin_m"
        ],
        "delta_margin_m": (
            roc_metrics[
                "average_visibility_reaction_margin_m"
            ]
            - ad_metrics[
                "average_visibility_reaction_margin_m"
            ]
        ),
        "ad_critical_percent": ad_metrics[
            "critical_margin_event_percentage"
        ],
        "roc_critical_percent": roc_metrics[
            "critical_margin_event_percentage"
        ],
        "delta_critical_pp": (
            roc_metrics[
                "critical_margin_event_percentage"
            ]
            - ad_metrics[
                "critical_margin_event_percentage"
            ]
        ),
        "robustness": (
            robustness
        ),
    }

    return {
        "scenario": scenario,
        "history": history,
        "observations": observations,
        "predictive": predictive,
        "replay": replay,
        "baseline_metrics": bl_metrics,
        "adulis_metrics": ad_metrics,
        "roc_adulis_metrics": roc_metrics,
        "summary": summary,
        "event_windows": (
            event_window_rows(
                scenario,
                observations,
            )
        ),
    }


def _csv_value(
    value,
):
    if value is None:
        return ""

    return value


def write_csv(
    path,
    rows,
):
    path = Path(
        path
    )

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    if not rows:
        path.write_text(
            "",
            encoding="utf-8",
        )
        return

    fieldnames = list(
        rows[
            0
        ].keys()
    )

    with path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=(
                fieldnames
            ),
        )

        writer.writeheader()

        for row in rows:
            writer.writerow(
                {
                    key: _csv_value(
                        value
                    )
                    for key, value in row.items()
                }
            )


def observation_rows(
    scenario_id,
    observations,
):
    return [
        {
            "scenario_id": (
                scenario_id
            ),
            **observation,
        }
        for observation in observations
    ]


def print_protocol():
    print()
    print(
        "ROC TRAJECTORY-STRESS PROTOCOL"
    )
    print(
        "-" * 110
    )
    print(
        "Predictor            : P1 VelocityPredictor"
    )
    print(
        "Prediction horizon   : 10 s"
    )
    print(
        "Frozen threshold     : 0.5232"
    )
    print(
        "Service radius       : 45 m"
    )
    print(
        "Decision causality   : x(t-1) and x(t) only"
    )
    print(
        "Perturbation timing  : event at t affects [t, t+1)"
    )
    print(
        "Horizon censoring    : ROC decisions only when t + tau <= 60"
    )
    print(
        "Trajectory catalogue : T01-T12, separate from E01-E40"
    )
    print()


def print_summary(
    summaries,
):
    print(
        "ROC TRAJECTORY-STRESS RESULTS"
    )
    print(
        "-" * 170
    )

    header = (
        f"{'ID':<5}"
        f"{'AUC':>9}"
        f"{'TP':>7}"
        f"{'FP':>7}"
        f"{'FN':>7}"
        f"{'TPR':>9}"
        f"{'FPR':>9}"
        f"{'ANT':>8}"
        f"{'ROC-AD %':>11}"
        f"{'ROC-BL %':>11}"
        f"{'dATT pp':>11}"
        f"{'dM m':>9}"
        f"{'dCrit pp':>11}"
        f"{'CLASS':>24}"
    )

    print(
        header
    )
    print(
        "-" * 170
    )

    for row in summaries:
        auc = row[
            "auc"
        ]

        tpr = row[
            "TPR"
        ]

        fpr = row[
            "FPR"
        ]

        print(
            f"{row['scenario_id']:<5}"
            f"{(auc if auc is not None else float('nan')):>9.4f}"
            f"{row['TP']:>7d}"
            f"{row['FP']:>7d}"
            f"{row['FN']:>7d}"
            f"{(tpr if tpr is not None else float('nan')):>9.4f}"
            f"{(fpr if fpr is not None else float('nan')):>9.4f}"
            f"{row['anticipatory_activations']:>8d}"
            f"{row['roc_vs_ad_energy_percent']:>11.2f}"
            f"{row['roc_vs_bl_energy_percent']:>11.2f}"
            f"{row['delta_attainment_pp']:>11.2f}"
            f"{row['delta_margin_m']:>9.2f}"
            f"{row['delta_critical_pp']:>11.2f}"
            f"{row['robustness']:>24}"
        )

    print()


def run_analysis(
    scenario_ids=None,
    output_dir=(
        "analysis/"
        "roc_trajectory_stress_results"
    ),
):
    if scenario_ids:
        scenarios = [
            get_stress_scenario(
                scenario_id
            )
            for scenario_id in scenario_ids
        ]
    else:
        scenarios = list(
            iter_stress_scenarios()
        )

    results = [
        analyse_scenario(
            scenario
        )
        for scenario in scenarios
    ]

    summaries = [
        result[
            "summary"
        ]
        for result in results
    ]

    event_rows = [
        row
        for result in results
        for row in result[
            "event_windows"
        ]
    ]

    observations = [
        row
        for result in results
        for row in observation_rows(
            result[
                "scenario"
            ].scenario_id,
            result[
                "observations"
            ],
        )
    ]

    output_path = Path(
        output_dir
    )

    write_csv(
        output_path
        / "trajectory_stress_summary.csv",
        summaries,
    )

    write_csv(
        output_path
        / "trajectory_stress_event_windows.csv",
        event_rows,
    )

    write_csv(
        output_path
        / "trajectory_stress_observations.csv",
        observations,
    )

    print_protocol()

    print_summary(
        summaries
    )

    print(
        "CSV files saved to:"
    )
    print(
        output_path
        / "trajectory_stress_summary.csv"
    )
    print(
        output_path
        / "trajectory_stress_event_windows.csv"
    )
    print(
        output_path
        / "trajectory_stress_observations.csv"
    )

    return results


def parse_args():
    parser = argparse.ArgumentParser(
        description=(
            "Run T01-T12 ROC trajectory-stress experiments."
        )
    )

    parser.add_argument(
        "--scenarios",
        nargs="*",
        default=None,
        help=(
            "Optional scenario ids, e.g. T01 T05 T12. "
            "Default: all T01-T12."
        ),
    )

    parser.add_argument(
        "--output-dir",
        default=(
            "analysis/"
            "roc_trajectory_stress_results"
        ),
    )

    return parser.parse_args()


if __name__ == "__main__":
    arguments = (
        parse_args()
    )

    run_analysis(
        scenario_ids=(
            arguments.scenarios
        ),
        output_dir=(
            arguments.output_dir
        ),
    )
