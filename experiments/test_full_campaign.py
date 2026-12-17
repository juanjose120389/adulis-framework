# -*- coding: utf-8 -*-
"""
Complete ADULIS experimental campaign test.

40 scenarios x 2 control strategies = 80 experiments.

This test validates:

- Experiment catalog
- Experiment IDs
- Campaign definition
- Complete campaign execution
- In-memory results
- JSON storage
- JSON retrieval
- Effective visibility persistence
- Updated safety metrics
"""

import os
import sys
from pathlib import Path


# ============================================================
# Project root
# ============================================================

PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent
)

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(
        0,
        str(PROJECT_ROOT)
    )


# ============================================================
# Stable project working directory
# ============================================================

def ensure_project_working_directory() -> None:
    """
    Force relative experiment-result paths to resolve from the
    project root instead of Spyder's current working directory.

    This guarantees that a relative path such as ``results``
    always resolves to:

        <PROJECT_ROOT>/results
    """

    os.chdir(
        PROJECT_ROOT
    )


# ============================================================
# Imports
# ============================================================

from control.baseline_controller import BaselineController
from control.adulis_controller import ADULISController

from experiments.experiment import Experiment
from experiments.experiment_campaign import ExperimentCampaign
from experiments.experiment_catalog import ExperimentCatalog
from experiments.experiment_config import ExperimentConfig


# ============================================================
# Build ExperimentConfig
# ============================================================

def build_experiment_config(
    scenario,
):
    """
    Convert a ScenarioDefinition into an ExperimentConfig.
    """

    return ExperimentConfig(
        street_length=scenario.street_length,
        street_width=scenario.street_width,

        number_of_streetlights=(
            scenario.number_of_streetlights
        ),

        streetlight_spacing=(
            scenario.streetlight_spacing
        ),

        streetlight_height=(
            scenario.streetlight_height
        ),

        number_of_users=(
            scenario.number_of_users
        ),

        user_speed=(
            scenario.user_speed
        ),

        time_step=(
            scenario.time_step
        ),

        duration=(
            scenario.duration
        ),

        user_initial_margin=(
            scenario.user_initial_margin
        ),

        movement_profile_type=(
            scenario.movement_profile_type
        ),

        environment_name=(
            scenario.environment_name
        ),

        environment_visibility_factor=(
            scenario.environment_visibility_factor
        ),
    )


# ============================================================
# Build campaign
# ============================================================

def build_campaign():
    """
    Build the complete ADULIS experimental campaign.
    """

    catalog = ExperimentCatalog()

    # Validate catalog before execution
    catalog.validate()

    campaign = ExperimentCampaign(
        name=(
            "ADULIS complete experimental campaign"
        )
    )

    for scenario in catalog.get_all():

        config = build_experiment_config(
            scenario
        )

        # ----------------------------------------------------
        # Baseline
        # ----------------------------------------------------

        baseline_controller = (
            BaselineController(
                activation_range=45.0,
                minimum_intensity=0.20,
                maximum_intensity=1.00,
            )
        )

        baseline_experiment = (
            Experiment(
                experiment_id=(
                    f"{scenario.scenario_id}-BL"
                ),

                name=(
                    f"{scenario.name} - Baseline"
                ),

                description=(
                    f"{scenario.description} "
                    "Baseline lighting control."
                ),

                config=config,

                controller=(
                    baseline_controller
                ),
            )
        )

        campaign.add_experiment(
            baseline_experiment
        )

        # ----------------------------------------------------
        # ADULIS
        # ----------------------------------------------------

        adulis_controller = (
            ADULISController(
                minimum_intensity=0.20,
                maximum_intensity=1.00,
                full_intensity_range=15.0,
                activation_range=45.0,
            )
        )

        adulis_experiment = (
            Experiment(
                experiment_id=(
                    f"{scenario.scenario_id}-AD"
                ),

                name=(
                    f"{scenario.name} - ADULIS"
                ),

                description=(
                    f"{scenario.description} "
                    "Adaptive ADULIS lighting control."
                ),

                config=config,

                controller=(
                    adulis_controller
                ),
            )
        )

        campaign.add_experiment(
            adulis_experiment
        )

    return campaign


# ============================================================
# Validate campaign definition
# ============================================================

def validate_campaign_definition(
    campaign,
):
    """
    Validate the complete experimental definition.
    """

    expected_scenarios = 40
    expected_experiments = 80

    # --------------------------------------------------------
    # Number of experiments
    # --------------------------------------------------------

    if len(campaign) != expected_experiments:

        raise AssertionError(
            f"Expected {expected_experiments} "
            f"experiments, found {len(campaign)}."
        )

    # --------------------------------------------------------
    # Expected IDs
    # --------------------------------------------------------

    expected_ids = set()

    for number in range(
        1,
        41,
    ):

        scenario_id = (
            f"E{number:02d}"
        )

        expected_ids.add(
            f"{scenario_id}-BL"
        )

        expected_ids.add(
            f"{scenario_id}-AD"
        )

    # --------------------------------------------------------
    # Actual IDs
    # --------------------------------------------------------

    actual_ids = {
        experiment.experiment_id
        for experiment
        in campaign.experiments
    }

    missing_ids = (
        expected_ids
        - actual_ids
    )

    unexpected_ids = (
        actual_ids
        - expected_ids
    )

    if missing_ids:

        raise AssertionError(
            "Missing experiment IDs: "
            + ", ".join(
                sorted(
                    missing_ids
                )
            )
        )

    if unexpected_ids:

        raise AssertionError(
            "Unexpected experiment IDs: "
            + ", ".join(
                sorted(
                    unexpected_ids
                )
            )
        )

    # --------------------------------------------------------
    # Scenario count
    # --------------------------------------------------------

    scenario_ids = {
        experiment.experiment_id[:3]
        for experiment
        in campaign.experiments
    }

    if (
        len(scenario_ids)
        != expected_scenarios
    ):

        raise AssertionError(
            f"Expected {expected_scenarios} scenarios, "
            f"found {len(scenario_ids)}."
        )


# ============================================================
# Validate in-memory results
# ============================================================

def validate_memory_results(
    results,
):
    """
    Validate the 80 results generated in memory.
    """

    expected_ids = set()

    for number in range(
        1,
        41,
    ):

        scenario_id = (
            f"E{number:02d}"
        )

        expected_ids.add(
            f"{scenario_id}-BL"
        )

        expected_ids.add(
            f"{scenario_id}-AD"
        )

    actual_ids = {
        result.experiment_id
        for result in results
    }

    if len(results) != 80:

        raise AssertionError(
            f"Expected 80 results, "
            f"found {len(results)}."
        )

    missing = (
        expected_ids
        - actual_ids
    )

    if missing:

        raise AssertionError(
            "Missing in-memory results: "
            + ", ".join(
                sorted(
                    missing
                )
            )
        )


# ============================================================
# Validate effective visibility in memory
# ============================================================

def validate_memory_effective_visibility(
    results,
):
    """
    Validate effective visibility history in all
    in-memory experiment results.
    """

    for result in results:

        history = result.history

        effective_visibility = (
            history.effective_visibility_history
        )

        if not effective_visibility:

            raise AssertionError(
                f"{result.experiment_id}: "
                "effective_visibility_history is empty."
            )

        if (
            len(effective_visibility)
            != len(history.times)
        ):

            raise AssertionError(
                f"{result.experiment_id}: "
                "effective visibility history length "
                "does not match time history."
            )

        if (
            len(history.user_states)
            != len(history.times)
        ):

            raise AssertionError(
                f"{result.experiment_id}: "
                "user state history length "
                "does not match time history."
            )

        for time_index in range(
            len(history.times)
        ):

            visibility_levels = (
                effective_visibility[
                    time_index
                ]
            )

            users = (
                history.user_states[
                    time_index
                ]
            )

            if (
                len(visibility_levels)
                != len(users)
            ):

                raise AssertionError(
                    f"{result.experiment_id}: "
                    "effective visibility values "
                    "do not match number of users "
                    f"at time index {time_index}."
                )

            environmental_visibility = (
                history.visibility_history[
                    time_index
                ]
            )

            for value in visibility_levels:

                if value < 0.0:

                    raise AssertionError(
                        f"{result.experiment_id}: "
                        "effective visibility "
                        "cannot be negative."
                    )

                if (
                    value
                    > environmental_visibility
                    + 1e-9
                ):

                    raise AssertionError(
                        f"{result.experiment_id}: "
                        "effective visibility "
                        "cannot exceed environmental "
                        "visibility."
                    )


# ============================================================
# Validate safety metrics in memory
# ============================================================

def validate_memory_safety_metrics(
    results,
):
    """
    Validate updated safety metrics in all
    in-memory results.
    """

    required_metrics = (
        "minimum_safety_margin",
        "average_safety_margin",
        "critical_visibility_events",
    )

    for result in results:

        safety = (
            result.metrics.safety
        )

        if not safety:

            raise AssertionError(
                f"{result.experiment_id}: "
                "safety metrics are empty."
            )

        for metric_name in required_metrics:

            if metric_name not in safety:

                raise AssertionError(
                    f"{result.experiment_id}: "
                    f"{metric_name} not found "
                    "in safety metrics."
                )


# ============================================================
# Validate stored results
# ============================================================

def validate_stored_results(
    campaign,
):
    """
    Validate that all 80 JSON results exist.
    """

    expected_ids = set()

    for number in range(
        1,
        41,
    ):

        scenario_id = (
            f"E{number:02d}"
        )

        expected_ids.add(
            f"{scenario_id}-BL"
        )

        expected_ids.add(
            f"{scenario_id}-AD"
        )

    stored_ids = set(
        campaign.stored_experiment_ids()
    )

    missing = (
        expected_ids
        - stored_ids
    )

    if missing:

        print(
            "\nMissing stored results:"
        )

        for experiment_id in sorted(
            missing
        ):

            print(
                f"  {experiment_id}"
            )

        raise AssertionError(
            f"{len(missing)} stored results "
            "are missing."
        )

    unexpected = (
        stored_ids
        - expected_ids
    )

    if unexpected:

        raise AssertionError(
            "Unexpected stored results: "
            + ", ".join(
                sorted(
                    unexpected
                )
            )
        )


# ============================================================
# Validate JSON retrieval
# ============================================================

def validate_result_retrieval(
    campaign,
):
    """
    Validate that every stored JSON result can be loaded.
    """

    expected_ids = []

    for number in range(
        1,
        41,
    ):

        scenario_id = (
            f"E{number:02d}"
        )

        expected_ids.append(
            f"{scenario_id}-BL"
        )

        expected_ids.append(
            f"{scenario_id}-AD"
        )

    for experiment_id in expected_ids:

        result = (
            campaign.load_stored_result(
                experiment_id
            )
        )

        if result is None:

            raise AssertionError(
                f"Could not load result: "
                f"{experiment_id}"
            )

        stored_id = result.get(
            "experiment_id"
        )

        if (
            stored_id
            != experiment_id
        ):

            raise AssertionError(
                f"Invalid stored ID. "
                f"Expected {experiment_id}, "
                f"found {stored_id}."
            )


# ============================================================
# Validate stored effective visibility
# ============================================================

def validate_stored_effective_visibility(
    campaign,
):
    """
    Validate effective visibility history
    in all stored JSON results.
    """

    for number in range(
        1,
        41,
    ):

        scenario_id = (
            f"E{number:02d}"
        )

        for strategy in (
            "BL",
            "AD",
        ):

            experiment_id = (
                f"{scenario_id}-{strategy}"
            )

            data = (
                campaign.load_stored_result(
                    experiment_id
                )
            )

            history = data.get(
                "history",
                {},
            )

            if (
                "effective_visibility_history"
                not in history
            ):

                raise AssertionError(
                    f"{experiment_id}: "
                    "effective_visibility_history "
                    "not found in JSON."
                )

            effective_visibility = (
                history[
                    "effective_visibility_history"
                ]
            )

            times = history.get(
                "times",
                [],
            )

            if not effective_visibility:

                raise AssertionError(
                    f"{experiment_id}: "
                    "stored effective visibility "
                    "history is empty."
                )

            if (
                len(effective_visibility)
                != len(times)
            ):

                raise AssertionError(
                    f"{experiment_id}: "
                    "stored effective visibility "
                    "history length does not "
                    "match time history."
                )


# ============================================================
# Validate stored safety metrics
# ============================================================

def validate_stored_safety_metrics(
    campaign,
):
    """
    Validate updated safety metrics
    in all stored JSON results.
    """

    required_metrics = (
        "minimum_safety_margin",
        "average_safety_margin",
        "critical_visibility_events",
    )

    for number in range(
        1,
        41,
    ):

        scenario_id = (
            f"E{number:02d}"
        )

        for strategy in (
            "BL",
            "AD",
        ):

            experiment_id = (
                f"{scenario_id}-{strategy}"
            )

            data = (
                campaign.load_stored_result(
                    experiment_id
                )
            )

            metrics = data.get(
                "metrics",
                {},
            )

            safety = metrics.get(
                "safety",
                {},
            )

            if not safety:

                raise AssertionError(
                    f"{experiment_id}: "
                    "stored safety metrics "
                    "are empty."
                )

            for metric_name in required_metrics:

                if metric_name not in safety:

                    raise AssertionError(
                        f"{experiment_id}: "
                        f"{metric_name} not found "
                        "in stored safety metrics."
                    )


# ============================================================
# Print safety summary
# ============================================================

def print_safety_summary(
    campaign,
):
    """
    Print a compact Baseline vs ADULIS
    safety summary for all scenarios.
    """

    print()
    print("=" * 100)
    print("SAFETY SUMMARY")
    print("=" * 100)

    print(
        f"{'ID':<6}"
        f"{'BL AVG MARGIN':>16}"
        f"{'AD AVG MARGIN':>16}"
        f"{'DIFF':>12}"
        f"{'BL CRIT':>12}"
        f"{'AD CRIT':>12}"
        f"{'DIFF':>10}"
    )

    print("-" * 100)

    for number in range(
        1,
        41,
    ):

        scenario_id = (
            f"E{number:02d}"
        )

        baseline = (
            campaign.load_stored_result(
                f"{scenario_id}-BL"
            )
        )

        adulis = (
            campaign.load_stored_result(
                f"{scenario_id}-AD"
            )
        )

        baseline_safety = (
            baseline["metrics"]["safety"]
        )

        adulis_safety = (
            adulis["metrics"]["safety"]
        )

        baseline_margin = (
            baseline_safety[
                "average_safety_margin"
            ]
        )

        adulis_margin = (
            adulis_safety[
                "average_safety_margin"
            ]
        )

        baseline_critical = (
            baseline_safety[
                "critical_visibility_events"
            ]
        )

        adulis_critical = (
            adulis_safety[
                "critical_visibility_events"
            ]
        )

        print(
            f"{scenario_id:<6}"
            f"{baseline_margin:>16.4f}"
            f"{adulis_margin:>16.4f}"
            f"{adulis_margin - baseline_margin:>12.4f}"
            f"{baseline_critical:>12.0f}"
            f"{adulis_critical:>12.0f}"
            f"{adulis_critical - baseline_critical:>10.0f}"
        )


# ============================================================
# Main
# ============================================================

def main():

    ensure_project_working_directory()

    print(
        f"\nProject root: {PROJECT_ROOT}"
    )

    print(
        f"Working directory: {Path.cwd()}"
    )

    print(
        f"Results directory: {PROJECT_ROOT / 'results'}"
    )

    print(
        "\n"
        + "=" * 70
    )

    print(
        "ADULIS COMPLETE EXPERIMENTAL CAMPAIGN"
    )

    print(
        "=" * 70
    )

    # --------------------------------------------------------
    # Build
    # --------------------------------------------------------

    campaign = build_campaign()

    print(
        f"\nCampaign: "
        f"{campaign.name}"
    )

    print(
        f"Experiments defined: "
        f"{len(campaign)}"
    )

    # --------------------------------------------------------
    # Definition validation
    # --------------------------------------------------------

    print(
        "\nValidating campaign definition..."
    )

    validate_campaign_definition(
        campaign
    )

    print(
        "Campaign definition: PASSED"
    )

    # --------------------------------------------------------
    # Execute
    # --------------------------------------------------------

    print(
        "\n"
        + "=" * 70
    )

    print(
        "COMPLETE CAMPAIGN EXECUTION"
    )

    print(
        "=" * 70
    )

    print(
        "\n40 scenarios"
    )

    print(
        "x"
    )

    print(
        "2 control strategies"
    )

    print(
        "="
    )

    print(
        "80 experiment executions"
    )

    results = (
        campaign.run(
            save_results=True
        )
    )

    # --------------------------------------------------------
    # Memory validation
    # --------------------------------------------------------

    print(
        "\n"
        + "=" * 70
    )

    print(
        "IN-MEMORY VALIDATION"
    )

    print(
        "=" * 70
    )

    validate_memory_results(
        results
    )

    print(
        "80 results generated: PASSED"
    )

    validate_memory_effective_visibility(
        results
    )

    print(
        "80 effective visibility histories: PASSED"
    )

    validate_memory_safety_metrics(
        results
    )

    print(
        "80 safety metric sets: PASSED"
    )

    # --------------------------------------------------------
    # Storage validation
    # --------------------------------------------------------

    print(
        "\n"
        + "=" * 70
    )

    print(
        "JSON STORAGE VALIDATION"
    )

    print(
        "=" * 70
    )

    validate_stored_results(
        campaign
    )

    print(
        "80 JSON results stored: PASSED"
    )

    # --------------------------------------------------------
    # Retrieval validation
    # --------------------------------------------------------

    print(
        "\n"
        + "=" * 70
    )

    print(
        "JSON RETRIEVAL VALIDATION"
    )

    print(
        "=" * 70
    )

    validate_result_retrieval(
        campaign
    )

    print(
        "80 JSON results retrieved: PASSED"
    )

    # --------------------------------------------------------
    # New stored-data validation
    # --------------------------------------------------------

    print(
        "\n"
        + "=" * 70
    )

    print(
        "EFFECTIVE VISIBILITY VALIDATION"
    )

    print(
        "=" * 70
    )

    validate_stored_effective_visibility(
        campaign
    )

    print(
        "80 stored effective visibility histories: PASSED"
    )

    print(
        "\n"
        + "=" * 70
    )

    print(
        "SAFETY METRICS VALIDATION"
    )

    print(
        "=" * 70
    )

    validate_stored_safety_metrics(
        campaign
    )

    print(
        "80 stored safety metric sets: PASSED"
    )

    # --------------------------------------------------------
    # Safety summary
    # --------------------------------------------------------

    print_safety_summary(
        campaign
    )

    # --------------------------------------------------------
    # Final
    # --------------------------------------------------------

    print(
        "\n"
        + "=" * 70
    )

    print(
        "COMPLETE CAMPAIGN VALIDATION"
    )

    print(
        "=" * 70
    )

    print(
        "\n40 scenarios"
    )

    print(
        "x"
    )

    print(
        "2 control strategies"
    )

    print(
        "="
    )

    print(
        "80 experiment executions"
    )

    print(
        "\nValidation:"
    )

    print(
        "  Catalog: PASSED"
    )

    print(
        "  Experiment IDs: PASSED"
    )

    print(
        "  Campaign definition: PASSED"
    )

    print(
        "  Campaign execution: PASSED"
    )

    print(
        "  In-memory results: PASSED"
    )

    print(
        "  Effective visibility in memory: PASSED"
    )

    print(
        "  Safety metrics in memory: PASSED"
    )

    print(
        "  JSON storage: PASSED"
    )

    print(
        "  JSON retrieval: PASSED"
    )

    print(
        "  Effective visibility persistence: PASSED"
    )

    print(
        "  Updated safety persistence: PASSED"
    )

    print(
        "\nTest completed successfully."
    )


if __name__ == "__main__":
    main()