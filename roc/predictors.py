# -*- coding: utf-8 -*-
"""Prediction models for ROC-based evaluation of ADULIS."""

def _clamp(value, minimum=0.0, maximum=1.0):
    return max(minimum, min(maximum, value))


def _get_value(user_state, field_name):
    if isinstance(user_state, dict):
        if field_name not in user_state:
            raise ValueError(
                f"User-state dictionary has no '{field_name}' field."
            )
        return float(user_state[field_name])

    if hasattr(user_state, field_name):
        return float(getattr(user_state, field_name))

    raise TypeError(
        "User state must be a dictionary or object "
        "containing position and speed."
    )


class ProximityPredictor:
    """P0: score based only on current user proximity."""

    def __init__(self, maximum_distance=100.0):
        if maximum_distance <= 0.0:
            raise ValueError(
                "maximum_distance must be greater than zero."
            )
        self.maximum_distance = maximum_distance

    def score(
        self,
        streetlight_position,
        user_states,
        prediction_horizon=0.0,
        environment_visibility_factor=1.0,
    ):
        if not user_states:
            return 0.0

        nearest_distance = min(
            abs(
                _get_value(user_state, "position")
                - streetlight_position
            )
            for user_state in user_states
        )

        return _clamp(
            1.0 - nearest_distance / self.maximum_distance
        )


class VelocityPredictor:
    """P1: score based on projected future user position."""

    def __init__(self, maximum_distance=100.0):
        if maximum_distance <= 0.0:
            raise ValueError(
                "maximum_distance must be greater than zero."
            )
        self.maximum_distance = maximum_distance

    def score(
        self,
        streetlight_position,
        user_states,
        prediction_horizon,
        environment_visibility_factor=1.0,
    ):
        if prediction_horizon < 0.0:
            raise ValueError(
                "prediction_horizon cannot be negative."
            )

        if not user_states:
            return 0.0

        nearest_predicted_distance = min(
            abs(
                (
                    _get_value(user_state, "position")
                    + _get_value(user_state, "speed")
                    * prediction_horizon
                )
                - streetlight_position
            )
            for user_state in user_states
        )

        return _clamp(
            1.0
            - nearest_predicted_distance
            / self.maximum_distance
        )


class ContextVelocityPredictor:
    """P2: velocity-aware predictor with environmental context."""

    def __init__(
        self,
        base_prediction_range=100.0,
        gamma=40.0,
    ):
        if base_prediction_range <= 0.0:
            raise ValueError(
                "base_prediction_range must be greater than zero."
            )
        if gamma < 0.0:
            raise ValueError(
                "gamma cannot be negative."
            )

        self.base_prediction_range = base_prediction_range
        self.gamma = gamma

    def calculate_prediction_range(
        self,
        environment_visibility_factor,
    ):
        self._validate_environment_factor(
            environment_visibility_factor
        )

        return (
            self.base_prediction_range
            + self.gamma
            * (1.0 - environment_visibility_factor)
        )

    def score(
        self,
        streetlight_position,
        user_states,
        prediction_horizon,
        environment_visibility_factor,
    ):
        if prediction_horizon < 0.0:
            raise ValueError(
                "prediction_horizon cannot be negative."
            )

        self._validate_environment_factor(
            environment_visibility_factor
        )

        if not user_states:
            return 0.0

        prediction_range = self.calculate_prediction_range(
            environment_visibility_factor
        )

        nearest_predicted_distance = min(
            abs(
                (
                    _get_value(user_state, "position")
                    + _get_value(user_state, "speed")
                    * prediction_horizon
                )
                - streetlight_position
            )
            for user_state in user_states
        )

        return _clamp(
            1.0
            - nearest_predicted_distance
            / prediction_range
        )

    @staticmethod
    def _validate_environment_factor(
        environment_visibility_factor,
    ):
        if not (
            0.0 < environment_visibility_factor <= 1.0
        ):
            raise ValueError(
                "environment_visibility_factor "
                "must be in the interval (0, 1]."
            )
