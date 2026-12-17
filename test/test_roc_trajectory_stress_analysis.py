# -*- coding: utf-8 -*-
"""Validation tests for the T01-T12 trajectory-stress experiment."""

from analysis.roc_trajectory_stress_analysis import (
    DURATION_S,
    LAST_VALID_ROC_TIME,
    generate_true_trajectory,
    build_roc_observations,
    build_event_windows,
    infer_signed_user_states,
    analyse_scenario,
)
from experiments.stress_scenario_catalog import (
    STRESS_SCENARIOS,
    get_stress_scenario,
)


TOLERANCE = 1e-9


def assert_close(
    actual,
    expected,
    tolerance=TOLERANCE,
):
    assert abs(
        actual
        - expected
    ) <= tolerance, (
        f"Expected {expected}, got {actual}"
    )


def state_at(
    history,
    time_value,
    user_id,
):
    entry = next(
        item
        for item in history
        if abs(
            item[
                "time"
            ]
            - time_value
        ) <= TOLERANCE
    )

    return next(
        state
        for state in entry[
            "users"
        ]
        if state[
            "user_id"
        ] == user_id
    )


def test_catalog_contains_exactly_t01_t12():
    expected = {
        f"T{number:02d}"
        for number in range(
            1,
            13,
        )
    }

    assert set(
        STRESS_SCENARIOS
    ) == expected


def test_t01_reversal_positions():
    scenario = (
        get_stress_scenario(
            "T01"
        )
    )

    history = (
        generate_true_trajectory(
            scenario
        )
    )

    assert_close(
        state_at(
            history,
            0.0,
            "U1",
        )[
            "position"
        ],
        195.0,
    )

    assert_close(
        state_at(
            history,
            25.0,
            "U1",
        )[
            "position"
        ],
        230.0,
    )

    assert_close(
        state_at(
            history,
            60.0,
            "U1",
        )[
            "position"
        ],
        181.0,
    )


def test_t05_stop_restart_positions():
    scenario = (
        get_stress_scenario(
            "T05"
        )
    )

    history = (
        generate_true_trajectory(
            scenario
        )
    )

    assert_close(
        state_at(
            history,
            20.0,
            "U1",
        )[
            "position"
        ],
        223.0,
    )

    assert_close(
        state_at(
            history,
            25.0,
            "U1",
        )[
            "position"
        ],
        223.0,
    )

    assert_close(
        state_at(
            history,
            60.0,
            "U1",
        )[
            "position"
        ],
        272.0,
    )


def test_t12_opposing_reversal_positions():
    scenario = (
        get_stress_scenario(
            "T12"
        )
    )

    history = (
        generate_true_trajectory(
            scenario
        )
    )

    assert_close(
        state_at(
            history,
            25.0,
            "U2",
        )[
            "position"
        ],
        370.0,
    )

    assert_close(
        state_at(
            history,
            60.0,
            "U2",
        )[
            "position"
        ],
        419.0,
    )


def test_event_timing_is_causal():
    scenario = (
        get_stress_scenario(
            "T01"
        )
    )

    history = (
        generate_true_trajectory(
            scenario
        )
    )

    at_24 = state_at(
        history,
        24.0,
        "U1",
    )

    at_25 = state_at(
        history,
        25.0,
        "U1",
    )

    at_26 = state_at(
        history,
        26.0,
        "U1",
    )

    signed_at_25 = (
        infer_signed_user_states(
            previous_states=[
                at_24
            ],
            current_states=[
                at_25
            ],
            previous_time=24.0,
            current_time=25.0,
        )
    )

    signed_at_26 = (
        infer_signed_user_states(
            previous_states=[
                at_25
            ],
            current_states=[
                at_26
            ],
            previous_time=25.0,
            current_time=26.0,
        )
    )

    assert_close(
        signed_at_25[
            0
        ][
            "speed"
        ],
        1.4,
    )

    assert_close(
        signed_at_26[
            0
        ][
            "speed"
        ],
        -1.4,
    )


def test_roc_time_censoring():
    scenario = (
        get_stress_scenario(
            "T01"
        )
    )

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

    times = [
        observation[
            "time"
        ]
        for observation in observations
    ]

    assert min(
        times
    ) >= 1.0

    assert max(
        times
    ) <= LAST_VALID_ROC_TIME

    assert (
        LAST_VALID_ROC_TIME
        == 50.0
    )


def test_event_windows_are_exact():
    t05 = get_stress_scenario(
        "T05"
    )

    windows = (
        build_event_windows(
            t05
        )
    )

    assert len(
        windows
    ) == 2

    assert_close(
        windows[
            0
        ][
            "start_time"
        ],
        20.0,
    )

    assert_close(
        windows[
            0
        ][
            "end_time"
        ],
        30.0,
    )

    assert_close(
        windows[
            1
        ][
            "start_time"
        ],
        25.0,
    )

    assert_close(
        windows[
            1
        ][
            "end_time"
        ],
        35.0,
    )


def test_t09_opposite_directions_are_preserved():
    scenario = (
        get_stress_scenario(
            "T09"
        )
    )

    history = (
        generate_true_trajectory(
            scenario
        )
    )

    u1_0 = state_at(
        history,
        0.0,
        "U1",
    )

    u1_60 = state_at(
        history,
        60.0,
        "U1",
    )

    u2_0 = state_at(
        history,
        0.0,
        "U2",
    )

    u2_60 = state_at(
        history,
        60.0,
        "U2",
    )

    assert (
        u1_60[
            "position"
        ]
        > u1_0[
            "position"
        ]
    )

    assert (
        u2_60[
            "position"
        ]
        < u2_0[
            "position"
        ]
    )


def test_all_trajectories_avoid_spatial_edges():
    for scenario_id in sorted(
        STRESS_SCENARIOS
    ):
        history = (
            generate_true_trajectory(
                get_stress_scenario(
                    scenario_id
                )
            )
        )

        positions = [
            state[
                "position"
            ]
            for entry in history
            for state in entry[
                "users"
            ]
        ]

        assert min(
            positions
        ) >= 100.0

        assert max(
            positions
        ) <= 500.0


def test_ant_equals_tp_plus_fp_for_all_scenarios():
    for scenario_id in sorted(
        STRESS_SCENARIOS
    ):
        result = (
            analyse_scenario(
                get_stress_scenario(
                    scenario_id
                )
            )
        )

        predictive = result[
            "predictive"
        ]

        replay = result[
            "replay"
        ]

        assert (
            replay[
                "anticipatory_activations"
            ]
            == predictive[
                "TP"
            ]
            + predictive[
                "FP"
            ]
        )


def test_no_replay_activation_after_t50():
    for scenario_id in sorted(
        STRESS_SCENARIOS
    ):
        result = (
            analyse_scenario(
                get_stress_scenario(
                    scenario_id
                )
            )
        )

        activation_times = [
            record[
                "time"
            ]
            for record in result[
                "replay"
            ][
                "activation_records"
            ]
        ]

        if activation_times:
            assert max(
                activation_times
            ) <= 50.0


def test_history_has_61_states():
    scenario = (
        get_stress_scenario(
            "T03"
        )
    )

    history = (
        generate_true_trajectory(
            scenario
        )
    )

    assert len(
        history
    ) == 61

    assert_close(
        history[
            0
        ][
            "time"
        ],
        0.0,
    )

    assert_close(
        history[
            -1
        ][
            "time"
        ],
        DURATION_S,
    )


def run_all_tests():
    test_catalog_contains_exactly_t01_t12()
    test_t01_reversal_positions()
    test_t05_stop_restart_positions()
    test_t12_opposing_reversal_positions()
    test_event_timing_is_causal()
    test_roc_time_censoring()
    test_event_windows_are_exact()
    test_t09_opposite_directions_are_preserved()
    test_all_trajectories_avoid_spatial_edges()
    test_ant_equals_tp_plus_fp_for_all_scenarios()
    test_no_replay_activation_after_t50()
    test_history_has_61_states()

    print(
        "All ROC trajectory-stress validation tests passed."
    )


if __name__ == "__main__":
    run_all_tests()
