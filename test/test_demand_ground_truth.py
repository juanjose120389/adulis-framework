# -*- coding: utf-8 -*-
"""Validation tests for future-entry lighting-demand ground truth."""

from roc.demand_ground_truth import (
    FutureLightingDemandGroundTruth,
    future_lighting_demand,
)


def build_history():
    times = [
        0.0,
        1.0,
        2.0,
        3.0,
        4.0,
    ]

    user_states = [
        [
            {
                "user_id": 1,
                "position": 60.0,
            }
        ],
        [
            {
                "user_id": 1,
                "position": 55.0,
            }
        ],
        [
            {
                "user_id": 1,
                "position": 49.0,
            }
        ],
        [
            {
                "user_id": 1,
                "position": 45.0,
            }
        ],
        [
            {
                "user_id": 1,
                "position": 40.0,
            }
        ],
    ]

    return (
        times,
        user_states,
    )


def test_original_presence_or_entry_is_preserved():
    times, states = (
        build_history()
    )

    evaluator = (
        FutureLightingDemandGroundTruth(
            service_radius=5.0,
            mode="presence_or_entry",
        )
    )

    assert evaluator.is_demanded(
        current_time=1.0,
        prediction_horizon=0.0,
        streetlight_position=50.0,
        times=times,
        user_states=states,
    )


def test_future_entry_positive():
    times, states = (
        build_history()
    )

    evaluator = (
        FutureLightingDemandGroundTruth(
            service_radius=5.0,
            mode="future_entry",
        )
    )

    assert evaluator.is_demanded(
        current_time=0.0,
        prediction_horizon=1.0,
        streetlight_position=50.0,
        times=times,
        user_states=states,
    )


def test_future_entry_requires_strict_future():
    times, states = (
        build_history()
    )

    evaluator = (
        FutureLightingDemandGroundTruth(
            service_radius=5.0,
            mode="future_entry",
        )
    )

    assert evaluator.is_currently_demanded(
        current_time=1.0,
        streetlight_position=50.0,
        times=times,
        user_states=states,
    )

    assert not evaluator.is_demanded(
        current_time=1.0,
        prediction_horizon=0.0,
        streetlight_position=50.0,
        times=times,
        user_states=states,
    )


def test_future_entry_after_horizon_is_negative():
    times, states = (
        build_history()
    )

    evaluator = (
        FutureLightingDemandGroundTruth(
            service_radius=5.0,
            mode="future_entry",
        )
    )

    assert not evaluator.is_demanded(
        current_time=0.0,
        prediction_horizon=0.5,
        streetlight_position=50.0,
        times=times,
        user_states=states,
    )


def test_multiple_users_any_future_entry():
    times = [
        0.0,
        1.0,
        2.0,
    ]

    states = [
        [
            {
                "user_id": 1,
                "position": 100.0,
            },
            {
                "user_id": 2,
                "position": 0.0,
            },
        ],
        [
            {
                "user_id": 1,
                "position": 90.0,
            },
            {
                "user_id": 2,
                "position": 30.0,
            },
        ],
        [
            {
                "user_id": 1,
                "position": 80.0,
            },
            {
                "user_id": 2,
                "position": 47.0,
            },
        ],
    ]

    evaluator = (
        FutureLightingDemandGroundTruth(
            service_radius=5.0,
            mode="future_entry",
        )
    )

    assert evaluator.is_demanded(
        current_time=0.0,
        prediction_horizon=2.0,
        streetlight_position=50.0,
        times=times,
        user_states=states,
    )


def test_wrapper_mode():
    times, states = (
        build_history()
    )

    assert future_lighting_demand(
        current_time=0.0,
        streetlight_position=50.0,
        times=times,
        user_states=states,
        prediction_horizon=1.0,
        service_radius=5.0,
        mode="future_entry",
    )


def test_invalid_inputs():
    try:
        FutureLightingDemandGroundTruth(
            service_radius=0.0
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "Expected invalid service radius."
        )

    try:
        FutureLightingDemandGroundTruth(
            mode="invalid"
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "Expected invalid mode."
        )


def run_all_tests():
    test_original_presence_or_entry_is_preserved()
    test_future_entry_positive()
    test_future_entry_requires_strict_future()
    test_future_entry_after_horizon_is_negative()
    test_multiple_users_any_future_entry()
    test_wrapper_mode()
    test_invalid_inputs()

    print(
        "All future-entry ground-truth tests passed."
    )


if __name__ == "__main__":
    run_all_tests()
