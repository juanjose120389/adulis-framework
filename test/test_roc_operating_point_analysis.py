# -*- coding: utf-8 -*-
"""Validation tests for ROC operating-point analysis."""

from analysis.roc_operating_point_analysis import (
    build_thresholds,
    evaluate_operating_point,
    evaluate_predictor_thresholds,
)


def test_threshold_grid():
    thresholds = build_thresholds(
        0.25
    )

    assert thresholds == [
        0.0,
        0.25,
        0.5,
        0.75,
        1.0,
    ]


def test_manual_confusion_matrix():
    y_true = [
        1,
        1,
        0,
        0,
    ]

    scores = [
        0.9,
        0.4,
        0.8,
        0.1,
    ]

    result = evaluate_operating_point(
        y_true=y_true,
        scores=scores,
        threshold=0.5,
    )

    assert result["tp"] == 1
    assert result["fp"] == 1
    assert result["fn"] == 1
    assert result["tn"] == 1

    assert abs(
        result["tpr"] - 0.5
    ) < 1e-12

    assert abs(
        result["fpr"] - 0.5
    ) < 1e-12

    assert abs(
        result["activation_rate"]
        - 0.5
    ) < 1e-12


def test_predictor_threshold_table():
    observations = [
        {
            "ground_truth": 1,
            "score_P0": 0.9,
            "score_P1": 0.8,
            "score_P2": 0.7,
        },
        {
            "ground_truth": 0,
            "score_P0": 0.2,
            "score_P1": 0.3,
            "score_P2": 0.4,
        },
    ]

    rows = evaluate_predictor_thresholds(
        observations=observations,
        predictor_name="P1",
        thresholds=[
            0.0,
            0.5,
            1.0,
        ],
    )

    assert len(rows) == 3

    middle = rows[1]

    assert middle["tp"] == 1
    assert middle["fp"] == 0
    assert middle["fn"] == 0
    assert middle["tn"] == 1

    assert abs(
        middle["youden_j"]
        - 1.0
    ) < 1e-12


def test_invalid_threshold_step():
    try:
        build_thresholds(
            0.0
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "Expected invalid threshold step."
        )


def run_all_tests():
    test_threshold_grid()
    test_manual_confusion_matrix()
    test_predictor_threshold_table()
    test_invalid_threshold_step()

    print(
        "All ROC operating-point validation tests passed."
    )


if __name__ == "__main__":
    run_all_tests()
