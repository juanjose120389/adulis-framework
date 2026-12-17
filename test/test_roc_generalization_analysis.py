# -*- coding: utf-8 -*-
"""Tests for fixed-threshold ROC generalization analysis."""

from analysis.roc_generalization_analysis import (
    FROZEN_THRESHOLD,
    MIN_TPR,
    MAX_FPR,
    MIN_DELTA_TPR,
    MAX_DELTA_FPR,
    apply_generalization_criteria,
    add_calibration_reference_fields,
)


def calibration_row():
    return {
        "tpr": 1.0,
        "fpr": 0.005,
    }


def test_protocol_constants():
    assert abs(
        FROZEN_THRESHOLD
        - 0.5232
    ) < 1e-12

    assert MIN_TPR == 0.95
    assert MAX_FPR == 0.02
    assert MIN_DELTA_TPR == -0.05
    assert MAX_DELTA_FPR == 0.02


def test_generalization_pass():
    calibration = calibration_row()

    evaluation = {
        "tpr": 0.98,
        "fpr": 0.015,
    }

    result = apply_generalization_criteria(
        calibration,
        evaluation,
    )

    assert result[
        "generalization_pass"
    ]

    assert abs(
        result[
            "delta_tpr_vs_calibration"
        ]
        + 0.02
    ) < 1e-12

    assert abs(
        result[
            "delta_fpr_vs_calibration"
        ]
        - 0.01
    ) < 1e-12


def test_generalization_fails_absolute_tpr():
    calibration = calibration_row()

    evaluation = {
        "tpr": 0.94,
        "fpr": 0.010,
    }

    result = apply_generalization_criteria(
        calibration,
        evaluation,
    )

    assert not result[
        "generalization_pass"
    ]


def test_generalization_fails_absolute_fpr():
    calibration = calibration_row()

    evaluation = {
        "tpr": 1.0,
        "fpr": 0.021,
    }

    result = apply_generalization_criteria(
        calibration,
        evaluation,
    )

    assert not result[
        "generalization_pass"
    ]


def test_generalization_fails_delta_fpr():
    calibration = {
        "tpr": 1.0,
        "fpr": 0.0,
    }

    evaluation = {
        "tpr": 1.0,
        "fpr": 0.021,
    }

    result = apply_generalization_criteria(
        calibration,
        evaluation,
    )

    assert not result[
        "criterion_delta_fpr_le_plus_0_02"
    ]


def test_calibration_reference():
    row = {
        "tpr": 1.0,
        "fpr": 0.005,
    }

    result = (
        add_calibration_reference_fields(
            row
        )
    )

    assert result[
        "delta_tpr_vs_calibration"
    ] == 0.0

    assert result[
        "delta_fpr_vs_calibration"
    ] == 0.0

    assert result[
        "generalization_pass"
    ] == "CALIBRATION"


def run_all_tests():
    test_protocol_constants()
    test_generalization_pass()
    test_generalization_fails_absolute_tpr()
    test_generalization_fails_absolute_fpr()
    test_generalization_fails_delta_fpr()
    test_calibration_reference()

    print(
        "All fixed-threshold generalization tests passed."
    )


if __name__ == "__main__":
    run_all_tests()
