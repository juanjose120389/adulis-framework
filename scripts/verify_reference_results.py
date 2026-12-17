"""Verify regenerated compact outputs against the published references."""

from __future__ import annotations

import csv
import math
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
ABSOLUTE_TOLERANCE = 1e-12

PAIRS = (
    (
        "Communication raw results",
        PROJECT_ROOT / "reference_results/communication/confirmatory_raw.csv",
        PROJECT_ROOT / "analysis/communication_confirmatory_results/confirmatory_raw.csv",
    ),
    (
        "ROC operating points",
        PROJECT_ROOT / "reference_results/roc_operating_point/roc_operating_point_summary.csv",
        PROJECT_ROOT / "analysis/roc_operating_point_results/roc_operating_point_summary.csv",
    ),
    (
        "ROC calibration and transfer",
        PROJECT_ROOT / "reference_results/roc_generalization/calibration_generalization_summary.csv",
        PROJECT_ROOT / "analysis/roc_generalization_results/calibration_generalization_summary.csv",
    ),
    (
        "ROC predictive generalization",
        PROJECT_ROOT / "reference_results/roc_predictive_generalization/predictive_generalization_summary.csv",
        PROJECT_ROOT / "analysis/roc_predictive_generalization_results/predictive_generalization_summary.csv",
    ),
    (
        "ROC-to-control replay",
        PROJECT_ROOT / "reference_results/roc_control_replay/roc_control_replay_summary.csv",
        PROJECT_ROOT / "analysis/roc_control_replay_results/roc_control_replay_summary.csv",
    ),
    (
        "ROC trajectory stress",
        PROJECT_ROOT / "reference_results/roc_trajectory_stress/trajectory_stress_summary.csv",
        PROJECT_ROOT / "analysis/roc_trajectory_stress_results/trajectory_stress_summary.csv",
    ),
)


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def equal_value(left: str, right: str) -> bool:
    if left == right:
        return True
    try:
        return math.isclose(
            float(left),
            float(right),
            rel_tol=0.0,
            abs_tol=ABSOLUTE_TOLERANCE,
        )
    except (TypeError, ValueError):
        return False


def compare(reference: Path, generated: Path) -> tuple[bool, str]:
    if not generated.exists():
        return False, f"missing generated file: {generated.relative_to(PROJECT_ROOT)}"

    expected = rows(reference)
    observed = rows(generated)
    if len(expected) != len(observed):
        return False, f"row count differs: {len(expected)} != {len(observed)}"
    if expected and observed and expected[0].keys() != observed[0].keys():
        return False, "columns differ"

    for row_number, (left, right) in enumerate(zip(expected, observed), start=2):
        for column in left:
            if not equal_value(left[column], right[column]):
                return False, f"row {row_number}, column {column} differs"
    return True, "match"


def main() -> None:
    failures = []
    for label, reference, generated in PAIRS:
        passed, detail = compare(reference, generated)
        print(f"{'PASS' if passed else 'FAIL'}: {label} ({detail})")
        if not passed:
            failures.append(label)

    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
