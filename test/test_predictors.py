# -*- coding: utf-8 -*-
"""Validation tests for ROC predictors."""

from roc.predictors import (
    ProximityPredictor,
    VelocityPredictor,
    ContextVelocityPredictor,
)


def user(position, speed):
    return {
        "user_id": 1,
        "position": position,
        "speed": speed,
    }


def run_all_tests():
    p0 = ProximityPredictor(maximum_distance=100.0)

    assert abs(
        p0.score(
            streetlight_position=50.0,
            user_states=[user(50.0, 1.4)],
        ) - 1.0
    ) < 1e-12

    assert abs(
        p0.score(
            streetlight_position=100.0,
            user_states=[user(50.0, 1.4)],
        ) - 0.5
    ) < 1e-12

    assert p0.score(
        streetlight_position=150.0,
        user_states=[user(0.0, 1.4)],
    ) == 0.0

    assert abs(
        p0.score(
            streetlight_position=100.0,
            user_states=[
                user(0.0, 1.4),
                user(80.0, 1.0),
            ],
        ) - 0.8
    ) < 1e-12

    p1 = VelocityPredictor(maximum_distance=100.0)

    current_score = p1.score(
        streetlight_position=50.0,
        user_states=[user(0.0, 10.0)],
        prediction_horizon=0.0,
    )

    future_score = p1.score(
        streetlight_position=50.0,
        user_states=[user(0.0, 10.0)],
        prediction_horizon=3.0,
    )

    assert abs(current_score - 0.5) < 1e-12
    assert abs(future_score - 0.8) < 1e-12
    assert future_score > current_score

    p2 = ContextVelocityPredictor(
        base_prediction_range=100.0,
        gamma=40.0,
    )

    normal_score = p2.score(
        streetlight_position=50.0,
        user_states=[user(10.0, 2.0)],
        prediction_horizon=5.0,
        environment_visibility_factor=1.0,
    )

    p1_score = p1.score(
        streetlight_position=50.0,
        user_states=[user(10.0, 2.0)],
        prediction_horizon=5.0,
    )

    assert abs(normal_score - p1_score) < 1e-12

    assert abs(
        p2.calculate_prediction_range(1.0) - 100.0
    ) < 1e-12

    assert abs(
        p2.calculate_prediction_range(0.6) - 116.0
    ) < 1e-12

    degraded = p2.score(
        streetlight_position=80.0,
        user_states=[user(0.0, 0.0)],
        prediction_horizon=0.0,
        environment_visibility_factor=0.6,
    )

    normal = p2.score(
        streetlight_position=80.0,
        user_states=[user(0.0, 0.0)],
        prediction_horizon=0.0,
        environment_visibility_factor=1.0,
    )

    assert degraded > normal

    assert p0.score(
        streetlight_position=0.0,
        user_states=[],
    ) == 0.0

    assert p1.score(
        streetlight_position=0.0,
        user_states=[],
        prediction_horizon=5.0,
    ) == 0.0

    assert p2.score(
        streetlight_position=0.0,
        user_states=[],
        prediction_horizon=5.0,
        environment_visibility_factor=0.8,
    ) == 0.0

    try:
        p1.score(
            streetlight_position=0.0,
            user_states=[user(0.0, 1.0)],
            prediction_horizon=-1.0,
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "Expected ValueError for negative horizon."
        )

    try:
        p2.score(
            streetlight_position=0.0,
            user_states=[user(0.0, 1.0)],
            prediction_horizon=1.0,
            environment_visibility_factor=0.0,
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "Expected ValueError for invalid environment factor."
        )

    print("All ROC predictor validation tests passed.")


if __name__ == "__main__":
    run_all_tests()
