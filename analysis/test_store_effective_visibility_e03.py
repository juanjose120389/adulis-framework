# -*- coding: utf-8 -*-
"""
Created on Wed Sep  9 10:36:36 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Validate storage of effective visibility and safety metrics
using experiment E03.

This test:

1. Executes E03-BL and E03-AD.
2. Saves both results to JSON.
3. Loads the stored JSON files.
4. Verifies effective visibility history.
5. Verifies safety metrics.
"""

import sys
from pathlib import Path


# --------------------------------------------------
# Project root
# --------------------------------------------------

PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent
)

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(
        0,
        str(PROJECT_ROOT)
    )


from experiments.experiment_factory import (
    create_experiment_pair,
)

from experiments.experiment_runner import (
    ExperimentRunner,
)

from experiments.experiment_result_store import (
    ExperimentResultStore,
)


LINE = "=" * 110
SUBLINE = "-" * 110


def validate_stored_result(
    experiment_id: str,
    data: dict,
) -> None:
    """
    Validate stored JSON structure.
    """

    # --------------------------------------------------
    # Main sections
    # --------------------------------------------------

    if "history" not in data:
        raise AssertionError(
            f"{experiment_id}: "
            "history section not found."
        )

    if "metrics" not in data:
        raise AssertionError(
            f"{experiment_id}: "
            "metrics section not found."
        )

    history = data["history"]
    metrics = data["metrics"]

    # --------------------------------------------------
    # Effective visibility
    # --------------------------------------------------

    if (
        "effective_visibility_history"
        not in history
    ):
        raise AssertionError(
            f"{experiment_id}: "
            "effective_visibility_history "
            "not found in stored JSON."
        )

    effective_visibility = (
        history[
            "effective_visibility_history"
        ]
    )

    if not effective_visibility:
        raise AssertionError(
            f"{experiment_id}: "
            "stored effective visibility "
            "history is empty."
        )

    # --------------------------------------------------
    # History consistency
    # --------------------------------------------------

    times = history["times"]

    if (
        len(effective_visibility)
        != len(times)
    ):
        raise AssertionError(
            f"{experiment_id}: "
            "effective visibility history "
            "length does not match times."
        )

    # --------------------------------------------------
    # Safety metrics
    # --------------------------------------------------

    if "safety" not in metrics:
        raise AssertionError(
            f"{experiment_id}: "
            "safety metrics not found."
        )

    safety = metrics["safety"]

    required_safety_metrics = [
        "minimum_safety_margin",
        "average_safety_margin",
        "critical_visibility_events",
    ]

    for metric_name in required_safety_metrics:

        if metric_name not in safety:
            raise AssertionError(
                f"{experiment_id}: "
                f"{metric_name} not found."
            )


def print_result(
    experiment_id: str,
    data: dict,
) -> None:
    """
    Print stored effective visibility and safety summary.
    """

    history = data["history"]
    metrics = data["metrics"]

    effective_values = [
        value
        for time_step in history[
            "effective_visibility_history"
        ]
        for value in time_step
    ]

    average_effective_visibility = (
        sum(effective_values)
        / len(effective_values)
    )

    minimum_effective_visibility = min(
        effective_values
    )

    maximum_effective_visibility = max(
        effective_values
    )

    safety = metrics["safety"]

    print()
    print(LINE)
    print(
        f"{experiment_id} STORED RESULT"
    )
    print(LINE)

    print(
        f"Stored time steps: "
        f"{len(history['times'])}"
    )

    print(
        f"Effective visibility samples: "
        f"{len(effective_values)}"
    )

    print(
        f"Average effective visibility: "
        f"{average_effective_visibility:.4f} m"
    )

    print(
        f"Minimum effective visibility: "
        f"{minimum_effective_visibility:.4f} m"
    )

    print(
        f"Maximum effective visibility: "
        f"{maximum_effective_visibility:.4f} m"
    )

    print()
    print("Safety metrics")
    print(SUBLINE)

    print(
        f"Minimum safety margin: "
        f"{safety['minimum_safety_margin']:.4f} m"
    )

    print(
        f"Average safety margin: "
        f"{safety['average_safety_margin']:.4f} m"
    )

    print(
        f"Critical visibility events: "
        f"{safety['critical_visibility_events']:.0f}"
    )


def main() -> None:

    print()
    print(LINE)
    print(
        "E03 RESULT STORAGE VALIDATION"
    )
    print(LINE)

    # --------------------------------------------------
    # Create experiments
    # --------------------------------------------------

    experiments = (
        create_experiment_pair(
            "E03"
        )
    )

    runner = (
        ExperimentRunner()
    )

    store = (
        ExperimentResultStore(
            root_directory="results"
        )
    )

    # --------------------------------------------------
    # Execute and save
    # --------------------------------------------------

    results = runner.run_all(
        experiments
    )

    print()
    print("Experiments executed.")

    for result in results:

        output_path = store.save(
            result
        )

        print(
            f"Saved: {output_path}"
        )

    # --------------------------------------------------
    # Load from JSON
    # --------------------------------------------------

    baseline_data = store.load(
        "E03-BL"
    )

    adulis_data = store.load(
        "E03-AD"
    )

    # --------------------------------------------------
    # Validate
    # --------------------------------------------------

    validate_stored_result(
        "E03-BL",
        baseline_data,
    )

    validate_stored_result(
        "E03-AD",
        adulis_data,
    )

    # --------------------------------------------------
    # Print
    # --------------------------------------------------

    print_result(
        "E03-BL",
        baseline_data,
    )

    print_result(
        "E03-AD",
        adulis_data,
    )

    # --------------------------------------------------
    # Final validation
    # --------------------------------------------------

    print()
    print(LINE)
    print("VALIDATION")
    print(LINE)

    print(
        "E03-BL JSON save/load: PASSED"
    )

    print(
        "E03-AD JSON save/load: PASSED"
    )

    print(
        "Effective visibility persistence: PASSED"
    )

    print(
        "Safety metrics persistence: PASSED"
    )

    print()
    print(
        "Storage validation completed successfully."
    )


if __name__ == "__main__":
    main()