# -*- coding: utf-8 -*-
"""Tests for the predictive-generalization panel."""

from analysis.roc_predictive_generalization_analysis import (
    CALIBRATION_SCENARIO,
    REFERENCE_TRANSFER_SCENARIO,
    GENERALIZATION_SCENARIOS,
    FROZEN_THRESHOLD,
    summarize_panel,
)


def test_protocol_selection():
    assert CALIBRATION_SCENARIO == "E10"
    assert REFERENCE_TRANSFER_SCENARIO == "E03"

    assert GENERALIZATION_SCENARIOS == (
        "E01",
        "E04",
        "E08",
        "E09",
        "E14",
        "E15",
    )

    assert abs(
        FROZEN_THRESHOLD
        - 0.5232
    ) < 1e-12


def test_panel_summary_all_pass():
    rows = [
        {
            "role": "CALIBRATION",
            "tpr": 1.0,
            "fpr": 0.005,
            "generalization_pass": (
                "CALIBRATION"
            ),
        },
        {
            "role": "REFERENCE_TRANSFER",
            "tpr": 1.0,
            "fpr": 0.005,
            "generalization_pass": True,
        },
        {
            "role": "GENERALIZATION",
            "tpr": 1.0,
            "fpr": 0.01,
            "generalization_pass": True,
        },
        {
            "role": "GENERALIZATION",
            "tpr": 0.98,
            "fpr": 0.015,
            "generalization_pass": True,
        },
    ]

    summary = summarize_panel(
        rows
    )

    assert (
        summary[
            "n_generalization_scenarios"
        ]
        == 2
    )

    assert summary["n_pass"] == 2
    assert summary["all_pass"]
    assert abs(
        summary["pass_rate"]
        - 1.0
    ) < 1e-12

    assert abs(
        summary["min_tpr"]
        - 0.98
    ) < 1e-12

    assert abs(
        summary["max_fpr"]
        - 0.015
    ) < 1e-12


def test_panel_summary_one_fail():
    rows = [
        {
            "role": "GENERALIZATION",
            "tpr": 1.0,
            "fpr": 0.01,
            "generalization_pass": True,
        },
        {
            "role": "GENERALIZATION",
            "tpr": 0.90,
            "fpr": 0.03,
            "generalization_pass": False,
        },
    ]

    summary = summarize_panel(
        rows
    )

    assert summary["n_pass"] == 1
    assert not summary["all_pass"]

    assert abs(
        summary["pass_rate"]
        - 0.5
    ) < 1e-12


def run_all_tests():
    test_protocol_selection()
    test_panel_summary_all_pass()
    test_panel_summary_one_fail()

    print(
        "All predictive-generalization panel tests passed."
    )


if __name__ == "__main__":
    run_all_tests()
