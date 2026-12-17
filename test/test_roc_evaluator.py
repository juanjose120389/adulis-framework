# -*- coding: utf-8 -*-
"""Validation tests for ROC evaluator."""

from roc.roc_evaluator import ROCEvaluator


def test_manual_confusion_matrix():
    evaluator = ROCEvaluator()

    y_true = [1, 1, 0, 0]
    scores = [0.9, 0.4, 0.8, 0.1]

    point = evaluator.evaluate_threshold(
        y_true=y_true,
        scores=scores,
        threshold=0.5,
    )

    assert point.true_positive == 1
    assert point.false_positive == 1
    assert point.false_negative == 1
    assert point.true_negative == 1

    assert abs(
        point.sensitivity - 0.5
    ) < 1e-12

    assert abs(
        point.specificity - 0.5
    ) < 1e-12

    assert abs(
        point.false_positive_rate - 0.5
    ) < 1e-12

    assert abs(
        point.false_negative_rate - 0.5
    ) < 1e-12

    assert abs(
        point.youden_j - 0.0
    ) < 1e-12


def test_perfect_classifier_auc():
    evaluator = ROCEvaluator()

    result = evaluator.evaluate(
        y_true=[1, 1, 0, 0],
        scores=[0.9, 0.8, 0.2, 0.1],
    )

    assert abs(
        result.auc - 1.0
    ) < 1e-12

    assert abs(
        result.best_youden_j - 1.0
    ) < 1e-12


def test_reversed_classifier_auc():
    evaluator = ROCEvaluator()

    result = evaluator.evaluate(
        y_true=[1, 1, 0, 0],
        scores=[0.1, 0.2, 0.8, 0.9],
    )

    assert abs(
        result.auc - 0.0
    ) < 1e-12


def test_known_auc_example():
    evaluator = ROCEvaluator()

    result = evaluator.evaluate(
        y_true=[0, 0, 1, 1],
        scores=[0.1, 0.4, 0.35, 0.8],
    )

    assert abs(
        result.auc - 0.75
    ) < 1e-12


def test_youden_threshold():
    evaluator = ROCEvaluator()

    result = evaluator.evaluate(
        y_true=[1, 1, 0, 0],
        scores=[0.9, 0.8, 0.4, 0.1],
    )

    assert abs(
        result.best_threshold - 0.8
    ) < 1e-12

    assert abs(
        result.best_youden_j - 1.0
    ) < 1e-12


def test_custom_thresholds():
    evaluator = ROCEvaluator()

    result = evaluator.evaluate(
        y_true=[1, 0, 1, 0],
        scores=[0.9, 0.8, 0.7, 0.1],
        thresholds=[
            1.0,
            0.5,
            0.0,
        ],
    )

    assert len(
        result.points
    ) == 3


def test_invalid_inputs():
    evaluator = ROCEvaluator()

    invalid_cases = [
        (
            [],
            [],
        ),
        (
            [1, 0],
            [0.9],
        ),
        (
            [1, 2, 0],
            [0.9, 0.5, 0.1],
        ),
        (
            [1, 0],
            [1.2, 0.1],
        ),
        (
            [1, 1],
            [0.9, 0.8],
        ),
    ]

    for labels, scores in invalid_cases:
        try:
            evaluator.evaluate(
                y_true=labels,
                scores=scores,
            )
        except ValueError:
            pass
        else:
            raise AssertionError(
                "Expected ValueError for invalid ROC input."
            )


def run_all_tests():
    test_manual_confusion_matrix()
    test_perfect_classifier_auc()
    test_reversed_classifier_auc()
    test_known_auc_example()
    test_youden_threshold()
    test_custom_thresholds()
    test_invalid_inputs()

    print(
        "All ROC evaluator validation tests passed."
    )


if __name__ == "__main__":
    run_all_tests()
