# -*- coding: utf-8 -*-
"""Tests for ROC-to-control replay analysis."""

from analysis.roc_control_replay_analysis import (
    FROZEN_THRESHOLD,
    PREDICTION_HORIZON,
    SERVICE_RADIUS,
    MINIMUM_INTENSITY,
    MAXIMUM_INTENSITY,
    adulis_intensity_from_distance,
    build_base_adulis_intensities,
    apply_roc_anticipation,
    evaluate_intensity_history,
    replay_scenario,
)


class DummyPredictor:
    def __init__(
        self,
        score_value,
    ):
        self.score_value = (
            score_value
        )

    def score(
        self,
        streetlight_position,
        user_states,
        prediction_horizon,
    ):
        return self.score_value


def test_protocol_constants():
    assert abs(
        FROZEN_THRESHOLD
        - 0.5232
    ) < 1e-12

    assert (
        PREDICTION_HORIZON
        == 10.0
    )

    assert SERVICE_RADIUS == 45.0


def test_adulis_intensity_function():
    assert (
        adulis_intensity_from_distance(
            0.0
        )
        == MAXIMUM_INTENSITY
    )

    assert (
        adulis_intensity_from_distance(
            15.0
        )
        == MAXIMUM_INTENSITY
    )

    assert (
        adulis_intensity_from_distance(
            45.0
        )
        == MINIMUM_INTENSITY
    )

    midpoint = (
        adulis_intensity_from_distance(
            30.0
        )
    )

    assert abs(
        midpoint
        - 0.60
    ) < 1e-12


def test_anticipation_only_outside_service_region():
    positions = [
        0.0,
        100.0,
    ]

    current_states = [
        {
            "user_id": "U1",
            "position": 20.0,
            "speed": 1.0,
        }
    ]

    signed_states = [
        {
            "user_id": "U1",
            "position": 20.0,
            "speed": 1.0,
        }
    ]

    base = (
        build_base_adulis_intensities(
            positions,
            current_states,
        )
    )

    predictor = DummyPredictor(
        1.0
    )

    final, decisions = (
        apply_roc_anticipation(
            streetlight_positions=(
                positions
            ),
            current_user_states=(
                current_states
            ),
            signed_user_states=(
                signed_states
            ),
            base_intensities=base,
            predictor=predictor,
        )
    )

    # Light 0 is already inside current service region:
    # anticipation must not overwrite base ADULIS.
    assert abs(
        final[0]
        - base[0]
    ) < 1e-12

    assert not decisions[0][
        "eligible"
    ]

    # Light 1 is outside current service region and
    # receives a positive anticipatory decision.
    assert (
        final[1]
        == MAXIMUM_INTENSITY
    )

    assert decisions[1][
        "eligible"
    ]

    assert decisions[1][
        "activated"
    ]


def test_no_activation_below_threshold():
    positions = [
        100.0,
    ]

    current_states = [
        {
            "user_id": "U1",
            "position": 0.0,
            "speed": 1.0,
        }
    ]

    signed_states = list(
        current_states
    )

    base = (
        build_base_adulis_intensities(
            positions,
            current_states,
        )
    )

    predictor = DummyPredictor(
        FROZEN_THRESHOLD
        - 0.01
    )

    final, decisions = (
        apply_roc_anticipation(
            streetlight_positions=(
                positions
            ),
            current_user_states=(
                current_states
            ),
            signed_user_states=(
                signed_states
            ),
            base_intensities=base,
            predictor=predictor,
        )
    )

    assert abs(
        final[0]
        - MINIMUM_INTENSITY
    ) < 1e-12

    assert not decisions[0][
        "activated"
    ]


def test_energy_uses_intervals_not_states():
    times = [
        0.0,
        1.0,
        2.0,
    ]

    users = [
        [
            {
                "user_id": "U1",
                "position": 0.0,
                "speed": 0.0,
            }
        ],
        [
            {
                "user_id": "U1",
                "position": 0.0,
                "speed": 0.0,
            }
        ],
        [
            {
                "user_id": "U1",
                "position": 0.0,
                "speed": 0.0,
            }
        ],
    ]

    intensities = [
        [1.0],
        [1.0],
        [1.0],
    ]

    config = {
        "number_of_streetlights": 1,
        "streetlight_spacing": 30.0,
        "streetlight_height": 8.0,
        "environment_visibility_factor": 1.0,
    }

    metrics = (
        evaluate_intensity_history(
            times=times,
            user_states_history=users,
            intensity_history=intensities,
            config=config,
        )
    )

    expected_energy = (
        100.0
        * 2.0
        / 3600.0
    )

    assert abs(
        metrics[
            "total_energy_Wh"
        ]
        - expected_energy
    ) < 1e-12



def test_average_power_uses_recorded_state_mean():
    times = [
        0.0,
        1.0,
        2.0,
    ]

    users = [
        [
            {
                "user_id": "U1",
                "position": 0.0,
                "speed": 0.0,
            }
        ],
        [
            {
                "user_id": "U1",
                "position": 0.0,
                "speed": 0.0,
            }
        ],
        [
            {
                "user_id": "U1",
                "position": 0.0,
                "speed": 0.0,
            }
        ],
    ]

    # Three recorded states, two energy intervals.
    intensities = [
        [1.0],
        [1.0],
        [0.2],
    ]

    config = {
        "number_of_streetlights": 1,
        "streetlight_spacing": 30.0,
        "streetlight_height": 8.0,
        "environment_visibility_factor": 1.0,
    }

    metrics = (
        evaluate_intensity_history(
            times=times,
            user_states_history=users,
            intensity_history=intensities,
            config=config,
        )
    )

    expected_average_intensity = (
        1.0 + 1.0 + 0.2
    ) / 3.0

    expected_average_power = (
        100.0
        * expected_average_intensity
    )

    assert abs(
        metrics[
            "average_power_W"
        ]
        - expected_average_power
    ) < 1e-12

    # Energy still uses only intervals t0->t1 and t1->t2.
    expected_energy = (
        100.0
        * (1.0 + 1.0)
        / 3600.0
    )

    assert abs(
        metrics[
            "total_energy_Wh"
        ]
        - expected_energy
    ) < 1e-12


def test_replay_stops_new_anticipation_after_horizon_boundary():
    # One light, one user always outside the current service region.
    # With times 0..12 and tau=10, causal ROC decisions can only be
    # made at t=1 and t=2. t=0 is excluded because velocity cannot
    # yet be inferred; t>2 is right-censored.
    times = [
        float(value)
        for value in range(13)
    ]

    user_states = []

    for time_value in times:
        user_states.append(
            [
                {
                    "user_id": "U1",
                    "position": -100.0 + 50.0 * time_value,
                    "speed": 50.0,
                }
            ]
        )

    baseline_result = {
        "config": {
            "number_of_streetlights": 1,
            "streetlight_spacing": 30.0,
            "streetlight_height": 8.0,
            "environment_visibility_factor": 1.0,
        },
        "history": {
            "times": times,
            "user_states": user_states,
        },
    }

    replay = replay_scenario(
        baseline_result
    )

    roc_metrics = replay[
        "roc_adulis"
    ]

    assert roc_metrics[
        "replay_horizon_censored"
    ]

    assert abs(
        roc_metrics[
            "last_eligible_decision_time"
        ]
        - 2.0
    ) < 1e-12

    # The exact number of positive activations depends on P1,
    # but no eligible decisions may exist after t=2.
    # With one luminaire, there can be at most two eligible
    # prediction decisions in this synthetic trajectory.
    assert (
        roc_metrics[
            "eligible_anticipation_decisions"
        ]
        <= 2
    )

def run_all_tests():
    test_protocol_constants()
    test_adulis_intensity_function()
    test_anticipation_only_outside_service_region()
    test_no_activation_below_threshold()
    test_energy_uses_intervals_not_states()
    test_average_power_uses_recorded_state_mean()
    test_replay_stops_new_anticipation_after_horizon_boundary()

    print(
        "All ROC control-replay tests passed."
    )


if __name__ == "__main__":
    run_all_tests()
