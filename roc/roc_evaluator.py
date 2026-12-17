# -*- coding: utf-8 -*-
"""
ROC evaluation utilities for ADULIS prediction experiments.

The evaluator operates on controller-independent ground-truth labels
and continuous prediction scores. It calculates confusion-matrix
metrics across score thresholds, trapezoidal ROC AUC, and the
threshold maximizing Youden's J statistic.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ROCPoint:
    threshold: float
    true_positive: int
    false_positive: int
    false_negative: int
    true_negative: int
    sensitivity: float
    specificity: float
    false_positive_rate: float
    false_negative_rate: float
    youden_j: float


@dataclass(frozen=True)
class ROCResult:
    points: list
    auc: float
    best_threshold: float
    best_youden_j: float


class ROCEvaluator:
    """
    Evaluate continuous prediction scores against binary labels.

    Labels must contain only 0 and 1. Scores must lie in [0, 1].
    """

    def evaluate(
        self,
        y_true,
        scores,
        thresholds=None,
    ) -> ROCResult:

        labels = list(y_true)
        score_values = list(scores)

        self._validate_inputs(
            labels,
            score_values,
        )

        if thresholds is None:
            threshold_values = self._default_thresholds(
                score_values
            )
        else:
            threshold_values = sorted(
                {
                    float(value)
                    for value in thresholds
                },
                reverse=True,
            )
            self._validate_thresholds(
                threshold_values
            )

        points = [
            self.evaluate_threshold(
                labels,
                score_values,
                threshold,
            )
            for threshold in threshold_values
        ]

        auc = self.calculate_auc(points)

        best_point = max(
            points,
            key=lambda point: (
                point.youden_j,
                point.sensitivity,
                point.specificity,
                point.threshold,
            ),
        )

        return ROCResult(
            points=points,
            auc=auc,
            best_threshold=best_point.threshold,
            best_youden_j=best_point.youden_j,
        )

    def evaluate_threshold(
        self,
        y_true,
        scores,
        threshold: float,
    ) -> ROCPoint:

        labels = list(y_true)
        score_values = list(scores)

        self._validate_inputs(
            labels,
            score_values,
        )

        threshold = float(threshold)

        if not 0.0 <= threshold <= 1.0:
            raise ValueError(
                "threshold must be in the interval [0, 1]."
            )

        true_positive = 0
        false_positive = 0
        false_negative = 0
        true_negative = 0

        for label, score in zip(
            labels,
            score_values,
        ):
            predicted = (
                1 if score >= threshold else 0
            )

            if label == 1 and predicted == 1:
                true_positive += 1

            elif label == 0 and predicted == 1:
                false_positive += 1

            elif label == 1 and predicted == 0:
                false_negative += 1

            else:
                true_negative += 1

        sensitivity = self._safe_divide(
            true_positive,
            true_positive + false_negative,
        )

        specificity = self._safe_divide(
            true_negative,
            true_negative + false_positive,
        )

        false_positive_rate = self._safe_divide(
            false_positive,
            false_positive + true_negative,
        )

        false_negative_rate = self._safe_divide(
            false_negative,
            false_negative + true_positive,
        )

        youden_j = (
            sensitivity
            - false_positive_rate
        )

        return ROCPoint(
            threshold=threshold,
            true_positive=true_positive,
            false_positive=false_positive,
            false_negative=false_negative,
            true_negative=true_negative,
            sensitivity=sensitivity,
            specificity=specificity,
            false_positive_rate=false_positive_rate,
            false_negative_rate=false_negative_rate,
            youden_j=youden_j,
        )

    @staticmethod
    def calculate_auc(
        points,
    ) -> float:
        """
        Calculate ROC AUC using trapezoidal integration.

        Duplicate FPR values are allowed. Points are sorted by FPR and
        then sensitivity before integration.
        """

        ordered = sorted(
            points,
            key=lambda point: (
                point.false_positive_rate,
                point.sensitivity,
            ),
        )

        auc = 0.0

        for left, right in zip(
            ordered[:-1],
            ordered[1:],
        ):
            width = (
                right.false_positive_rate
                - left.false_positive_rate
            )

            average_height = (
                left.sensitivity
                + right.sensitivity
            ) / 2.0

            auc += (
                width
                * average_height
            )

        return auc

    @staticmethod
    def _default_thresholds(
        scores,
    ):
        """
        Build exact empirical ROC thresholds.

        1.0 is always included. Zero is included so the final operating
        point predicts all observations as positive.
        """

        return sorted(
            {
                1.0,
                0.0,
                *[
                    float(score)
                    for score in scores
                ],
            },
            reverse=True,
        )

    @staticmethod
    def _safe_divide(
        numerator,
        denominator,
    ):
        if denominator == 0:
            return 0.0

        return (
            numerator
            / denominator
        )

    @staticmethod
    def _validate_inputs(
        labels,
        scores,
    ):
        if not labels:
            raise ValueError(
                "y_true and scores cannot be empty."
            )

        if len(labels) != len(scores):
            raise ValueError(
                "y_true and scores must have the same length."
            )

        if any(
            label not in (0, 1)
            for label in labels
        ):
            raise ValueError(
                "y_true must contain only binary labels 0 and 1."
            )

        if any(
            not 0.0 <= float(score) <= 1.0
            for score in scores
        ):
            raise ValueError(
                "scores must be in the interval [0, 1]."
            )

        if 0 not in labels or 1 not in labels:
            raise ValueError(
                "ROC evaluation requires at least one "
                "positive and one negative observation."
            )

    @staticmethod
    def _validate_thresholds(
        thresholds,
    ):
        if not thresholds:
            raise ValueError(
                "thresholds cannot be empty."
            )

        if any(
            not 0.0 <= threshold <= 1.0
            for threshold in thresholds
        ):
            raise ValueError(
                "thresholds must be in the interval [0, 1]."
            )
