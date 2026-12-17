# -*- coding: utf-8 -*-
"""
Controller-independent ground truth for street-lighting demand.

Two demand definitions are supported:

1. presence_or_entry
   Positive when at least one user is inside the service region at any
   recorded instant in [t, t + tau].

2. future_entry
   Positive only when at least one user that is outside the service
   region at time t enters it during the strictly future interval
   (t, t + tau].

The second definition is intended for prediction/anticipation studies.
Observations for which service demand is already active at time t should
normally be excluded before ROC evaluation.

Distances are expressed in metres and times in seconds.
"""


class FutureLightingDemandGroundTruth:
    """
    Generate controller-independent street-lighting-demand labels.
    """

    VALID_MODES = (
        "presence_or_entry",
        "future_entry",
    )

    def __init__(
        self,
        service_radius: float = 45.0,
        mode: str = "presence_or_entry",
    ):
        if service_radius <= 0.0:
            raise ValueError(
                "service_radius must be greater than zero."
            )

        if mode not in self.VALID_MODES:
            raise ValueError(
                "mode must be 'presence_or_entry' "
                "or 'future_entry'."
            )

        self.service_radius = service_radius
        self.mode = mode

    def is_currently_demanded(
        self,
        current_time: float,
        streetlight_position: float,
        times,
        user_states,
    ) -> bool:
        """
        Return True when at least one user is already inside the service
        region at the exact current simulation time.
        """

        self._validate_history(
            times,
            user_states,
        )

        current_index = self._find_time_index(
            current_time,
            times,
        )

        if current_index is None:
            raise ValueError(
                "current_time must match a stored simulation timestamp."
            )

        return self._any_user_inside(
            states_at_time=user_states[
                current_index
            ],
            streetlight_position=streetlight_position,
        )

    def is_demanded(
        self,
        current_time: float,
        prediction_horizon: float,
        streetlight_position: float,
        times,
        user_states,
    ) -> bool:
        """
        Evaluate demand according to the configured mode.
        """

        if prediction_horizon < 0.0:
            raise ValueError(
                "prediction_horizon cannot be negative."
            )

        self._validate_history(
            times,
            user_states,
        )

        current_index = self._find_time_index(
            current_time,
            times,
        )

        if current_index is None:
            raise ValueError(
                "current_time must match a stored simulation timestamp."
            )

        interval_end = (
            current_time
            + prediction_horizon
        )

        if self.mode == "presence_or_entry":
            return self._presence_or_entry(
                current_index=current_index,
                interval_end=interval_end,
                streetlight_position=streetlight_position,
                times=times,
                user_states=user_states,
            )

        return self._future_entry(
            current_index=current_index,
            current_time=current_time,
            interval_end=interval_end,
            streetlight_position=streetlight_position,
            times=times,
            user_states=user_states,
        )

    def label_all_streetlights(
        self,
        current_time: float,
        prediction_horizon: float,
        streetlight_positions,
        times,
        user_states,
    ) -> list[int]:
        labels = []

        for streetlight_position in streetlight_positions:
            demanded = self.is_demanded(
                current_time=current_time,
                prediction_horizon=prediction_horizon,
                streetlight_position=streetlight_position,
                times=times,
                user_states=user_states,
            )

            labels.append(
                1 if demanded else 0
            )

        return labels

    def _presence_or_entry(
        self,
        current_index,
        interval_end,
        streetlight_position,
        times,
        user_states,
    ) -> bool:

        for index in range(
            current_index,
            len(times),
        ):
            time_value = float(
                times[index]
            )

            if time_value > interval_end:
                break

            if self._any_user_inside(
                states_at_time=user_states[
                    index
                ],
                streetlight_position=streetlight_position,
            ):
                return True

        return False

    def _future_entry(
        self,
        current_index,
        current_time,
        interval_end,
        streetlight_position,
        times,
        user_states,
    ) -> bool:
        """
        Strictly future-entry definition.

        A user contributes a positive case only when that same user is
        outside the service region at time t and is observed inside it at
        some stored instant t' satisfying t < t' <= t + tau.
        """

        current_by_id = (
            self._index_states_by_user(
                user_states[
                    current_index
                ]
            )
        )

        initially_outside = set()

        for user_id, user_state in (
            current_by_id.items()
        ):
            user_position = (
                self._get_user_position(
                    user_state
                )
            )

            distance = abs(
                user_position
                - streetlight_position
            )

            if distance > self.service_radius:
                initially_outside.add(
                    user_id
                )

        if not initially_outside:
            return False

        for index in range(
            current_index + 1,
            len(times),
        ):
            time_value = float(
                times[index]
            )

            if time_value <= current_time:
                continue

            if time_value > interval_end:
                break

            future_by_id = (
                self._index_states_by_user(
                    user_states[
                        index
                    ]
                )
            )

            for user_id in initially_outside:
                if user_id not in future_by_id:
                    continue

                user_position = (
                    self._get_user_position(
                        future_by_id[
                            user_id
                        ]
                    )
                )

                distance = abs(
                    user_position
                    - streetlight_position
                )

                if distance <= self.service_radius:
                    return True

        return False

    def _any_user_inside(
        self,
        states_at_time,
        streetlight_position,
    ) -> bool:

        for user_state in states_at_time:
            user_position = (
                self._get_user_position(
                    user_state
                )
            )

            distance = abs(
                user_position
                - streetlight_position
            )

            if distance <= self.service_radius:
                return True

        return False

    @staticmethod
    def _index_states_by_user(
        states_at_time,
    ):
        indexed = {}

        for index, user_state in enumerate(
            states_at_time
        ):
            user_id = (
                FutureLightingDemandGroundTruth
                ._get_user_id(
                    user_state,
                    fallback=index,
                )
            )

            indexed[
                user_id
            ] = user_state

        return indexed

    @staticmethod
    def _get_user_id(
        user_state,
        fallback=None,
    ):
        if isinstance(
            user_state,
            dict,
        ):
            return user_state.get(
                "user_id",
                fallback,
            )

        if hasattr(
            user_state,
            "user_id",
        ):
            return user_state.user_id

        return fallback

    @staticmethod
    def _find_time_index(
        current_time,
        times,
    ):
        tolerance = 1e-9

        for index, time_value in enumerate(
            times
        ):
            if abs(
                float(
                    time_value
                )
                - float(
                    current_time
                )
            ) <= tolerance:
                return index

        return None

    @staticmethod
    def _validate_history(
        times,
        user_states,
    ):
        if len(
            times
        ) != len(
            user_states
        ):
            raise ValueError(
                "times and user_states must have the same length."
            )

    @staticmethod
    def _get_user_position(
        user_state,
    ) -> float:
        if isinstance(
            user_state,
            dict,
        ):
            if "position" not in user_state:
                raise ValueError(
                    "User-state dictionary has no "
                    "'position' field."
                )

            return float(
                user_state[
                    "position"
                ]
            )

        if hasattr(
            user_state,
            "position",
        ):
            return float(
                user_state.position
            )

        raise TypeError(
            "User state must be a dictionary with a "
            "'position' field or an object with a "
            "'position' attribute."
        )


def future_lighting_demand(
    current_time: float,
    streetlight_position: float,
    times,
    user_states,
    prediction_horizon: float,
    service_radius: float = 45.0,
    mode: str = "presence_or_entry",
) -> bool:

    evaluator = (
        FutureLightingDemandGroundTruth(
            service_radius=service_radius,
            mode=mode,
        )
    )

    return evaluator.is_demanded(
        current_time=current_time,
        prediction_horizon=prediction_horizon,
        streetlight_position=streetlight_position,
        times=times,
        user_states=user_states,
    )
