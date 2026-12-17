# -*- coding: utf-8 -*-
"""Validation tests for future-entry ROC pilot analysis."""

from analysis.roc_pilot_analysis import (
    infer_signed_user_states,
    build_observations,
    evaluate_observations,
)


def test_signed_velocity_inference():
    previous = [
        {
            "user_id": 1,
            "position": 10.0,
            "speed": 2.0,
        },
        {
            "user_id": 2,
            "position": 90.0,
            "speed": 3.0,
        },
    ]

    current = [
        {
            "user_id": 1,
            "position": 12.0,
            "speed": 2.0,
        },
        {
            "user_id": 2,
            "position": 87.0,
            "speed": 3.0,
        },
    ]

    signed = infer_signed_user_states(
        previous_states=previous,
        current_states=current,
        previous_time=0.0,
        current_time=1.0,
    )

    by_id = {
        row["user_id"]: row
        for row in signed
    }

    assert abs(
        by_id[1]["speed"] - 2.0
    ) < 1e-12

    assert abs(
        by_id[2]["speed"] + 3.0
    ) < 1e-12


def build_synthetic_result():
    times = [
        0.0,
        1.0,
        2.0,
        3.0,
        4.0,
        5.0,
        6.0,
    ]

    positions = [
        -30.0,
        -20.0,
        -10.0,
        0.0,
        10.0,
        20.0,
        30.0,
    ]

    user_states = []

    for position in positions:
        user_states.append(
            [
                {
                    "user_id": 1,
                    "position": position,
                    "speed": 10.0,
                }
            ]
        )

    return {
        "experiment_id": "PILOT-FUTURE-ENTRY",
        "config": {
            "number_of_streetlights": 3,
            "streetlight_spacing": 30.0,
            "environment_visibility_factor": 1.0,
        },
        "history": {
            "times": times,
            "user_states": user_states,
        },
    }


def test_active_demand_is_excluded():
    result = (
        build_synthetic_result()
    )

    (
        observations,
        skipped,
    ) = build_observations(
        experiment_result=result,
        prediction_horizon=2.0,
        service_radius=5.0,
        maximum_distance=100.0,
        context_gamma=40.0,
    )

    active_pair_exists = any(
        row["time"] == 3.0
        and row["streetlight_position"] == 0.0
        for row in observations
    )

    assert not active_pair_exists
    assert skipped > 0


def test_future_entry_labels_exist():
    result = (
        build_synthetic_result()
    )

    (
        observations,
        _,
    ) = build_observations(
        experiment_result=result,
        prediction_horizon=2.0,
        service_radius=5.0,
        maximum_distance=100.0,
        context_gamma=40.0,
    )

    labels = [
        row["ground_truth"]
        for row in observations
    ]

    assert 1 in labels
    assert 0 in labels


def test_integrated_future_entry_roc():
    result = (
        build_synthetic_result()
    )

    (
        observations,
        _,
    ) = build_observations(
        experiment_result=result,
        prediction_horizon=2.0,
        service_radius=5.0,
        maximum_distance=100.0,
        context_gamma=40.0,
    )

    evaluation = (
        evaluate_observations(
            observations
        )
    )

    assert len(
        evaluation
    ) == 3

    assert {
        row[
            "predictor"
        ]
        for row in evaluation
    } == {
        "P0",
        "P1",
        "P2",
    }

    assert all(
        0.0
        <= row[
            "auc"
        ]
        <= 1.0
        for row in evaluation
    )


def run_all_tests():
    test_signed_velocity_inference()
    test_active_demand_is_excluded()
    test_future_entry_labels_exist()
    test_integrated_future_entry_roc()

    print(
        "All future-entry ROC pilot validation tests passed."
    )


if __name__ == "__main__":
    run_all_tests()
