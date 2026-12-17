# -*- coding: utf-8 -*-
"""
Created on Wed Sep  9 10:28:49 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Validate effective visibility integration using experiment E03.

This test executes only:

    E03-BL
    E03-AD

The purpose is to verify that effective visibility is
calculated and stored correctly for each user and each
simulation time step.

This test does not save or overwrite campaign results.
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


LINE = "=" * 120
SUBLINE = "-" * 120


# --------------------------------------------------
# Validate one result
# --------------------------------------------------

def validate_result(result) -> None:
    """
    Validate effective visibility history structure.
    """

    history = result.history

    number_of_steps = len(
        history.times
    )

    # --------------------------------------------------
    # History lengths
    # --------------------------------------------------

    if len(
        history.illumination_history
    ) != number_of_steps:

        raise AssertionError(
            f"{result.experiment_id}: "
            "illumination history length does not "
            "match time history."
        )

    if len(
        history.visibility_history
    ) != number_of_steps:

        raise AssertionError(
            f"{result.experiment_id}: "
            "visibility history length does not "
            "match time history."
        )

    if len(
        history.effective_visibility_history
    ) != number_of_steps:

        raise AssertionError(
            f"{result.experiment_id}: "
            "effective visibility history length "
            "does not match time history."
        )

    # --------------------------------------------------
    # Validate each time step
    # --------------------------------------------------

    for index in range(
        number_of_steps
    ):

        users = (
            history.user_states[index]
        )

        illumination = (
            history.illumination_history[index]
        )

        effective_visibility = (
            history.effective_visibility_history[index]
        )

        if len(
            illumination
        ) != len(
            users
        ):

            raise AssertionError(
                f"{result.experiment_id} "
                f"at t={history.times[index]:.1f}s: "
                "number of illumination values "
                "does not match number of users."
            )

        if len(
            effective_visibility
        ) != len(
            users
        ):

            raise AssertionError(
                f"{result.experiment_id} "
                f"at t={history.times[index]:.1f}s: "
                "number of effective visibility "
                "values does not match number of users."
            )

        environmental_visibility = (
            history.visibility_history[index]
        )

        for value in effective_visibility:

            if value < 0.0:

                raise AssertionError(
                    f"{result.experiment_id}: "
                    "effective visibility cannot "
                    "be negative."
                )

            if (
                value
                > environmental_visibility
                + 1e-9
            ):

                raise AssertionError(
                    f"{result.experiment_id}: "
                    "effective visibility cannot "
                    "exceed environmental visibility."
                )


# --------------------------------------------------
# Print first steps
# --------------------------------------------------

def print_first_steps(
    result,
    number_of_steps: int = 10,
) -> None:
    """
    Print the first simulation steps.
    """

    history = result.history

    print()
    print(LINE)
    print(
        f"{result.experiment_id} "
        f"- FIRST {number_of_steps} STEPS"
    )
    print(LINE)

    print(
        f"{'TIME':>7}"
        f"{'USER':>7}"
        f"{'POSITION':>12}"
        f"{'SPEED':>10}"
        f"{'ENV VIS':>12}"
        f"{'ILLUMINATION':>16}"
        f"{'EFF VIS':>12}"
        f"{'ILL FACTOR':>14}"
    )

    print(SUBLINE)

    reference_illumination = (
        0.00788257
    )

    maximum_steps = min(
        number_of_steps,
        len(
            history.times
        ),
    )

    for time_index in range(
        maximum_steps
    ):

        time = (
            history.times[
                time_index
            ]
        )

        environmental_visibility = (
            history.visibility_history[
                time_index
            ]
        )

        users = (
            history.user_states[
                time_index
            ]
        )

        illumination_levels = (
            history.illumination_history[
                time_index
            ]
        )

        effective_visibility_levels = (
            history.effective_visibility_history[
                time_index
            ]
        )

        for user_index, user in enumerate(
            users
        ):

            illumination = (
                illumination_levels[
                    user_index
                ]
            )

            effective_visibility = (
                effective_visibility_levels[
                    user_index
                ]
            )

            illumination_factor = min(
                1.0,
                (
                    illumination
                    / reference_illumination
                ),
            )

            print(
                f"{time:>7.1f}"
                f"{user.user_id:>7}"
                f"{user.position:>12.2f}"
                f"{user.speed:>10.2f}"
                f"{environmental_visibility:>12.2f}"
                f"{illumination:>16.8f}"
                f"{effective_visibility:>12.2f}"
                f"{illumination_factor:>14.4f}"
            )


# --------------------------------------------------
# Summary
# --------------------------------------------------

def print_summary(
    baseline_result,
    adulis_result,
) -> None:
    """
    Compare Baseline and ADULIS effective visibility.
    """

    baseline_values = [
        value
        for time_step
        in baseline_result.history.effective_visibility_history
        for value
        in time_step
    ]

    adulis_values = [
        value
        for time_step
        in adulis_result.history.effective_visibility_history
        for value
        in time_step
    ]

    if not baseline_values:
        raise AssertionError(
            "Baseline effective visibility "
            "history is empty."
        )

    if not adulis_values:
        raise AssertionError(
            "ADULIS effective visibility "
            "history is empty."
        )

    baseline_average = (
        sum(
            baseline_values
        )
        / len(
            baseline_values
        )
    )

    adulis_average = (
        sum(
            adulis_values
        )
        / len(
            adulis_values
        )
    )

    baseline_minimum = min(
        baseline_values
    )

    adulis_minimum = min(
        adulis_values
    )

    baseline_maximum = max(
        baseline_values
    )

    adulis_maximum = max(
        adulis_values
    )

    print()
    print(LINE)
    print(
        "E03 EFFECTIVE VISIBILITY SUMMARY"
    )
    print(LINE)

    print(
        f"{'VARIABLE':<32}"
        f"{'BASELINE':>16}"
        f"{'ADULIS':>16}"
        f"{'AD - BL':>16}"
    )

    print(SUBLINE)

    print(
        f"{'Average effective visibility':<32}"
        f"{baseline_average:>16.4f}"
        f"{adulis_average:>16.4f}"
        f"{adulis_average - baseline_average:>16.4f}"
    )

    print(
        f"{'Minimum effective visibility':<32}"
        f"{baseline_minimum:>16.4f}"
        f"{adulis_minimum:>16.4f}"
        f"{adulis_minimum - baseline_minimum:>16.4f}"
    )

    print(
        f"{'Maximum effective visibility':<32}"
        f"{baseline_maximum:>16.4f}"
        f"{adulis_maximum:>16.4f}"
        f"{adulis_maximum - baseline_maximum:>16.4f}"
    )


# --------------------------------------------------
# Main
# --------------------------------------------------

def main() -> None:

    print()
    print(LINE)
    print(
        "E03 EFFECTIVE VISIBILITY INTEGRATION TEST"
    )
    print(LINE)

    # --------------------------------------------------
    # Create E03 Baseline and ADULIS
    # --------------------------------------------------

    experiments = (
        create_experiment_pair(
            "E03"
        )
    )

    print()
    print(
        f"Experiments created: "
        f"{len(experiments)}"
    )

    for experiment in experiments:

        print(
            f"  {experiment.experiment_id}"
        )

    # --------------------------------------------------
    # Execute
    # --------------------------------------------------

    runner = (
        ExperimentRunner()
    )

    results = (
        runner.run_all(
            experiments
        )
    )

    if len(results) != 2:

        raise AssertionError(
            "E03 experiment pair must produce "
            "exactly two results."
        )

    baseline_result = (
        runner.get_result(
            "E03-BL"
        )
    )

    adulis_result = (
        runner.get_result(
            "E03-AD"
        )
    )

    if baseline_result is None:

        raise AssertionError(
            "E03-BL result not found."
        )

    if adulis_result is None:

        raise AssertionError(
            "E03-AD result not found."
        )

    # --------------------------------------------------
    # Validate
    # --------------------------------------------------

    validate_result(
        baseline_result
    )

    validate_result(
        adulis_result
    )

    print()
    print(
        "E03-BL effective visibility "
        "structure: PASSED"
    )

    print(
        "E03-AD effective visibility "
        "structure: PASSED"
    )

    # --------------------------------------------------
    # Print data
    # --------------------------------------------------

    print_first_steps(
        baseline_result,
        number_of_steps=10,
    )

    print_first_steps(
        adulis_result,
        number_of_steps=10,
    )

    # --------------------------------------------------
    # Summary
    # --------------------------------------------------

    print_summary(
        baseline_result,
        adulis_result,
    )
    print()
    print(LINE)
    print(
        "E03 SAFETY METRICS"
    )
    print(LINE)
    
    baseline_safety = (
        baseline_result.metrics.safety
    )
    
    adulis_safety = (
        adulis_result.metrics.safety
    )
    
    print(
        f"{'VARIABLE':<32}"
        f"{'BASELINE':>16}"
        f"{'ADULIS':>16}"
        f"{'AD - BL':>16}"
    )
    
    print(SUBLINE)
    
    print(
        f"{'Minimum safety margin':<32}"
        f"{baseline_safety['minimum_safety_margin']:>16.4f}"
        f"{adulis_safety['minimum_safety_margin']:>16.4f}"
        f"{adulis_safety['minimum_safety_margin'] - baseline_safety['minimum_safety_margin']:>16.4f}"
    )
    
    print(
        f"{'Average safety margin':<32}"
        f"{baseline_safety['average_safety_margin']:>16.4f}"
        f"{adulis_safety['average_safety_margin']:>16.4f}"
        f"{adulis_safety['average_safety_margin'] - baseline_safety['average_safety_margin']:>16.4f}"
    )
    
    print(
        f"{'Critical visibility events':<32}"
        f"{baseline_safety['critical_visibility_events']:>16.0f}"
        f"{adulis_safety['critical_visibility_events']:>16.0f}"
        f"{adulis_safety['critical_visibility_events'] - baseline_safety['critical_visibility_events']:>16.0f}"
    )
    # --------------------------------------------------
    # Final validation
    # --------------------------------------------------

    print()
    print(LINE)
    print(
        "VALIDATION"
    )
    print(LINE)

    print(
        "E03 experiment creation: PASSED"
    )

    print(
        "E03 Baseline execution: PASSED"
    )

    print(
        "E03 ADULIS execution: PASSED"
    )

    print(
        "Illumination history: PASSED"
    )

    print(
        "Environmental visibility history: PASSED"
    )

    print(
        "Effective visibility history: PASSED"
    )

    print(
        "User-specific effective visibility: PASSED"
    )

    print()

    print(
        "Test completed successfully."
    )


if __name__ == "__main__":
    main()