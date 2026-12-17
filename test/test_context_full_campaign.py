# -*- coding: utf-8 -*-
"""
Created on Thu Sep 10 09:29:38 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Complete Context-Aware ADULIS experimental campaign test.

6 environmental scenarios x 5 control strategies
= 30 experiments.

Strategies:

- BL
- AD
- CTX20
- CTX40
- CTX60

Results are stored independently in:

    results_context/

This test validates:

- Context experiment catalog
- Experiment IDs
- Campaign definition
- Complete campaign execution
- In-memory results
- JSON storage
- JSON retrieval
- Effective visibility persistence
- Safety metrics
- C01 equivalence between AD and all CTX strategies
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
        str(PROJECT_ROOT),
    )


# ============================================================
# Stable project working directory
# ============================================================

def ensure_project_working_directory() -> None:
    """
    Force relative result paths to resolve from the
    project root.
    """

    os.chdir(
        PROJECT_ROOT
    )


# ============================================================
# Imports
# ============================================================

from control.baseline_controller import (
    BaselineController,
)

from control.adulis_controller import (
    ADULISController,
)

from control.context_aware_adulis_controller import (
    ContextAwareADULISController,
)

from experiments.experiment import (
    Experiment,
)

from experiments.experiment_campaign import (
    ExperimentCampaign,
)

from experiments.experiment_config import (
    ExperimentConfig,
)

from experiments.experiment_result_store import (
    ExperimentResultStore,
)

from experiments.context_experiment_catalog import (
    ContextExperimentCatalog,
)


# ============================================================
# Constants
# ============================================================

STRATEGY_IDS = (
    "BL",
    "AD",
    "CTX20",
    "CTX40",
    "CTX60",
)

EXPECTED_SCENARIOS = 6
EXPECTED_STRATEGIES = 5
EXPECTED_EXPERIMENTS = 30


# ============================================================
# Build ExperimentConfig
# ============================================================

def build_experiment_config(
    scenario,
):
    """
    Convert a ContextScenarioDefinition
    into an ExperimentConfig.
    """

    return ExperimentConfig(
        street_length=(
            scenario.street_length
        ),

        street_width=(
            scenario.street_width
        ),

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
# Build controller
# ============================================================

def build_controller(
    scenario,
    strategy,
):
    """
    Build the controller associated with one
    experimental strategy.
    """

    if strategy.controller_type == "baseline":

        return BaselineController(
            activation_range=45.0,
            minimum_intensity=0.20,
            maximum_intensity=1.00,
        )

    if strategy.controller_type == "adulis":

        return ADULISController(
            minimum_intensity=0.20,
            maximum_intensity=1.00,
            full_intensity_range=15.0,
            activation_range=45.0,
        )

    if strategy.controller_type == "context":

        return ContextAwareADULISController(
            environment_visibility_factor=(
                scenario.environment_visibility_factor
            ),
            gamma=strategy.gamma,
            minimum_intensity=0.20,
            maximum_intensity=1.00,
            full_intensity_range=15.0,
            base_activation_range=45.0,
        )

    raise ValueError(
        f"Unknown controller type: "
        f"{strategy.controller_type}"
    )


# ============================================================
# Build campaign
# ============================================================

def build_campaign():
    """
    Build the complete Context-Aware ADULIS campaign.
    """

    catalog = ContextExperimentCatalog()

    catalog.validate()

    result_store = (
        ExperimentResultStore(
            root_directory="results_context"
        )
    )

    campaign = ExperimentCampaign(
        name=(
            "ADULIS context-aware "
            "experimental campaign"
        ),
        result_store=result_store,
    )

    for run_definition in catalog.get_all_runs():

        scenario = (
            run_definition.scenario
        )

        strategy = (
            run_definition.strategy
        )

        config = (
            build_experiment_config(
                scenario
            )
        )

        controller = (
            build_controller(
                scenario,
                strategy,
            )
        )

        name = (
            f"{scenario.scenario_id} - "
            f"{scenario.environment_name} - "
            f"{strategy.strategy_id}"
        )

        if strategy.controller_type == "baseline":

            description = (
                "Binary adaptive baseline control "
                f"under environmental visibility "
                f"factor "
                f"{scenario.environment_visibility_factor:.2f}."
            )

        elif strategy.controller_type == "adulis":

            description = (
                "Proximity-based ADULIS control "
                f"under environmental visibility "
                f"factor "
                f"{scenario.environment_visibility_factor:.2f}."
            )

        else:

            description = (
                "Context-aware ADULIS control "
                f"with gamma={strategy.gamma:.1f} m "
                f"under environmental visibility "
                f"factor "
                f"{scenario.environment_visibility_factor:.2f}."
            )

        experiment = Experiment(
            experiment_id=(
                run_definition.experiment_id
            ),
            name=name,
            description=description,
            config=config,
            controller=controller,
        )

        campaign.add_experiment(
            experiment
        )

    return campaign


# ============================================================
# Expected experiment IDs
# ============================================================

def get_expected_ids():
    """
    Return the expected 30 experiment IDs.
    """

    expected_ids = set()

    for number in range(
        1,
        7,
    ):

        scenario_id = (
            f"C{number:02d}"
        )

        for strategy_id in STRATEGY_IDS:

            expected_ids.add(
                f"{scenario_id}-"
                f"{strategy_id}"
            )

    return expected_ids


# ============================================================
# Validate campaign definition
# ============================================================

def validate_campaign_definition(
    campaign,
):
    """
    Validate the complete campaign definition.
    """

    if len(campaign) != EXPECTED_EXPERIMENTS:

        raise AssertionError(
            f"Expected {EXPECTED_EXPERIMENTS} "
            f"experiments, found "
            f"{len(campaign)}."
        )

    expected_ids = (
        get_expected_ids()
    )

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

    scenario_ids = {
        experiment.experiment_id.split(
            "-",
            maxsplit=1,
        )[0]
        for experiment
        in campaign.experiments
    }

    if (
        len(scenario_ids)
        != EXPECTED_SCENARIOS
    ):

        raise AssertionError(
            f"Expected "
            f"{EXPECTED_SCENARIOS} scenarios, "
            f"found {len(scenario_ids)}."
        )


# ============================================================
# Validate controllers
# ============================================================

def validate_controller_definition(
    campaign,
):
    """
    Validate controller classes and context parameters.
    """

    for experiment in campaign.experiments:

        experiment_id = (
            experiment.experiment_id
        )

        strategy_id = (
            experiment_id.split(
                "-",
                maxsplit=1,
            )[1]
        )

        controller = (
            experiment.controller
        )

        if strategy_id == "BL":

            if not isinstance(
                controller,
                BaselineController,
            ):

                raise AssertionError(
                    f"{experiment_id}: "
                    "invalid Baseline controller."
                )

        elif strategy_id == "AD":

            if not isinstance(
                controller,
                ADULISController,
            ):

                raise AssertionError(
                    f"{experiment_id}: "
                    "invalid ADULIS controller."
                )

        else:

            if not isinstance(
                controller,
                ContextAwareADULISController,
            ):

                raise AssertionError(
                    f"{experiment_id}: "
                    "invalid Context controller."
                )

            expected_gamma = float(
                strategy_id.replace(
                    "CTX",
                    "",
                )
            )

            if (
                controller.gamma
                != expected_gamma
            ):

                raise AssertionError(
                    f"{experiment_id}: "
                    f"expected gamma "
                    f"{expected_gamma}, "
                    f"found "
                    f"{controller.gamma}."
                )


# ============================================================
# Validate in-memory results
# ============================================================

def validate_memory_results(
    results,
):
    """
    Validate all 30 generated results.
    """

    if len(results) != EXPECTED_EXPERIMENTS:

        raise AssertionError(
            f"Expected "
            f"{EXPECTED_EXPERIMENTS} results, "
            f"found {len(results)}."
        )

    expected_ids = (
        get_expected_ids()
    )

    actual_ids = {
        result.experiment_id
        for result in results
    }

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
# Validate effective visibility
# ============================================================

def validate_memory_effective_visibility(
    results,
):
    """
    Validate illumination-adjusted visibility
    histories for all results.
    """

    for result in results:

        history = (
            result.history
        )

        effective_visibility = (
            history.effective_visibility_history
        )

        if not effective_visibility:

            raise AssertionError(
                f"{result.experiment_id}: "
                "effective visibility history "
                "is empty."
            )

        if (
            len(effective_visibility)
            != len(history.times)
        ):

            raise AssertionError(
                f"{result.experiment_id}: "
                "effective visibility history "
                "length does not match "
                "time history."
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
                    "do not match user count."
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
                        "cannot exceed "
                        "environmental visibility."
                    )


# ============================================================
# Validate safety metrics
# ============================================================

def validate_memory_safety_metrics(
    results,
):
    """
    Validate visibility-reaction metrics.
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
                    f"{metric_name} not found."
                )


# ============================================================
# Validate C01 equivalence
# ============================================================

def streetlight_intensity_signature(
    result,
):
    """
    Convert streetlight intensity history into
    a comparable nested tuple.
    """

    return tuple(
        tuple(
            streetlight_state.intensity
            for streetlight_state
            in states
        )
        for states
        in result.history.streetlight_states
    )


def validate_c01_equivalence(
    campaign,
):
    """
    Under f_env = 1.0:

        AD
        CTX20
        CTX40
        CTX60

    must produce exactly the same control behavior.
    """

    reference = (
        campaign.get_result(
            "C01-AD"
        )
    )

    if reference is None:

        raise AssertionError(
            "C01-AD result not found."
        )

    reference_signature = (
        streetlight_intensity_signature(
            reference
        )
    )

    for strategy_id in (
        "CTX20",
        "CTX40",
        "CTX60",
    ):

        result = (
            campaign.get_result(
                f"C01-{strategy_id}"
            )
        )

        if result is None:

            raise AssertionError(
                f"C01-{strategy_id} "
                "result not found."
            )

        signature = (
            streetlight_intensity_signature(
                result
            )
        )

        if signature != reference_signature:

            raise AssertionError(
                f"C01-{strategy_id} "
                "does not reproduce "
                "C01-AD under "
                "normal conditions."
            )


# ============================================================
# Validate stored results
# ============================================================

def validate_stored_results(
    campaign,
):
    """
    Validate all 30 JSON files.
    """

    expected_ids = (
        get_expected_ids()
    )

    stored_ids = set(
        campaign.stored_experiment_ids()
    )

    missing = (
        expected_ids
        - stored_ids
    )

    if missing:

        raise AssertionError(
            "Missing stored results: "
            + ", ".join(
                sorted(
                    missing
                )
            )
        )

    unexpected = (
        stored_ids
        - expected_ids
    )

    if unexpected:

        raise AssertionError(
            "Unexpected stored results "
            "in results_context: "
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
    Validate all stored JSON results.
    """

    for experiment_id in sorted(
        get_expected_ids()
    ):

        result = (
            campaign.load_stored_result(
                experiment_id
            )
        )

        if result is None:

            raise AssertionError(
                f"Could not load: "
                f"{experiment_id}"
            )

        stored_id = result.get(
            "experiment_id"
        )

        if stored_id != experiment_id:

            raise AssertionError(
                f"Invalid stored ID. "
                f"Expected {experiment_id}, "
                f"found {stored_id}."
            )


# ============================================================
# Validate stored histories and metrics
# ============================================================

def validate_stored_data(
    campaign,
):
    """
    Validate relevant data in every JSON file.
    """

    for experiment_id in sorted(
        get_expected_ids()
    ):

        data = (
            campaign.load_stored_result(
                experiment_id
            )
        )

        history = data.get(
            "history",
            {},
        )

        metrics = data.get(
            "metrics",
            {},
        )

        if (
            "effective_visibility_history"
            not in history
        ):

            raise AssertionError(
                f"{experiment_id}: "
                "effective_visibility_history "
                "not found."
            )

        if (
            "energy"
            not in metrics
        ):

            raise AssertionError(
                f"{experiment_id}: "
                "energy metrics not found."
            )

        if (
            "illumination"
            not in metrics
        ):

            raise AssertionError(
                f"{experiment_id}: "
                "illumination metrics not found."
            )

        if (
            "safety"
            not in metrics
        ):

            raise AssertionError(
                f"{experiment_id}: "
                "safety metrics not found."
            )

        if (
            "control"
            not in metrics
        ):

            raise AssertionError(
                f"{experiment_id}: "
                "control metrics not found."
            )


# ============================================================
# Print experimental summary
# ============================================================

def print_context_summary(
    campaign,
):
    """
    Print the main output variables for the
    30 experimental runs.
    """

    print()
    print("=" * 118)

    print(
        "CONTEXT-AWARE ADULIS SUMMARY"
    )

    print("=" * 118)

    print(
        f"{'ID':<12}"
        f"{'f_env':>8}"
        f"{'ENERGY Wh':>14}"
        f"{'REF ATTAIN %':>16}"
        f"{'AVG MARGIN':>16}"
        f"{'CRITICAL':>12}"
        f"{'AVG INT':>14}"
    )

    print("-" * 118)

    for number in range(
        1,
        7,
    ):

        scenario_id = (
            f"C{number:02d}"
        )

        for strategy_id in STRATEGY_IDS:

            experiment_id = (
                f"{scenario_id}-"
                f"{strategy_id}"
            )

            data = (
                campaign.load_stored_result(
                    experiment_id
                )
            )

            config = data[
                "config"
            ]

            metrics = data[
                "metrics"
            ]

            energy = (
                metrics[
                    "energy"
                ][
                    "total_energy_Wh"
                ]
            )

            illumination = (
                metrics[
                    "illumination"
                ].get(
                    "reference_compliance_percentage",
                    0.0,
                )
            )

            margin = (
                metrics[
                    "safety"
                ][
                    "average_safety_margin"
                ]
            )

            critical = (
                metrics[
                    "safety"
                ][
                    "critical_visibility_events"
                ]
            )

            average_intensity = (
                metrics[
                    "control"
                ].get(
                    "average_intensity",
                    0.0,
                )
            )

            visibility_factor = (
                config[
                    "environment_visibility_factor"
                ]
            )

            print(
                f"{experiment_id:<12}"
                f"{visibility_factor:>8.2f}"
                f"{energy:>14.6f}"
                f"{illumination:>16.4f}"
                f"{margin:>16.4f}"
                f"{critical:>12.0f}"
                f"{average_intensity:>14.6f}"
            )

        print("-" * 118)


# ============================================================
# Main
# ============================================================

def main():

    ensure_project_working_directory()

    print(
        f"\nProject root: "
        f"{PROJECT_ROOT}"
    )

    print(
        f"Working directory: "
        f"{Path.cwd()}"
    )

    print(
        f"Context results directory: "
        f"{PROJECT_ROOT / 'results_context'}"
    )

    print(
        "\n"
        + "=" * 70
    )

    print(
        "CONTEXT-AWARE ADULIS "
        "EXPERIMENTAL CAMPAIGN"
    )

    print(
        "=" * 70
    )

    # --------------------------------------------------------
    # Build
    # --------------------------------------------------------

    campaign = (
        build_campaign()
    )

    print(
        f"\nCampaign: "
        f"{campaign.name}"
    )

    print(
        f"Experiments defined: "
        f"{len(campaign)}"
    )

    # --------------------------------------------------------
    # Campaign validation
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

    validate_controller_definition(
        campaign
    )

    print(
        "Controller definition: PASSED"
    )

    # --------------------------------------------------------
    # Execute
    # --------------------------------------------------------

    print(
        "\n"
        + "=" * 70
    )

    print(
        "COMPLETE CONTEXT CAMPAIGN EXECUTION"
    )

    print(
        "=" * 70
    )

    print(
        "\n6 environmental scenarios"
    )

    print(
        "x"
    )

    print(
        "5 control strategies"
    )

    print(
        "="
    )

    print(
        "30 experiment executions"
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
        "30 results generated: PASSED"
    )

    validate_memory_effective_visibility(
        results
    )

    print(
        "30 effective visibility histories: PASSED"
    )

    validate_memory_safety_metrics(
        results
    )

    print(
        "30 safety metric sets: PASSED"
    )

    # --------------------------------------------------------
    # C01 internal control
    # --------------------------------------------------------

    print(
        "\n"
        + "=" * 70
    )

    print(
        "C01 INTERNAL CONTROL VALIDATION"
    )

    print(
        "=" * 70
    )

    validate_c01_equivalence(
        campaign
    )

    print(
        "C01 AD = CTX20 = CTX40 = CTX60: PASSED"
    )

    # --------------------------------------------------------
    # Storage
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
        "30 JSON results stored: PASSED"
    )

    # --------------------------------------------------------
    # Retrieval
    # --------------------------------------------------------

    validate_result_retrieval(
        campaign
    )

    print(
        "30 JSON results retrieved: PASSED"
    )

    validate_stored_data(
        campaign
    )

    print(
        "Stored histories and metrics: PASSED"
    )

    # --------------------------------------------------------
    # Summary
    # --------------------------------------------------------

    print_context_summary(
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
        "CONTEXT CAMPAIGN VALIDATION"
    )

    print(
        "=" * 70
    )

    print(
        "\n6 scenarios"
    )

    print(
        "x"
    )

    print(
        "5 strategies"
    )

    print(
        "="
    )

    print(
        "30 experiment executions"
    )

    print(
        "\nValidation:"
    )

    print(
        "  Context catalog: PASSED"
    )

    print(
        "  Experiment IDs: PASSED"
    )

    print(
        "  Controller definitions: PASSED"
    )

    print(
        "  Campaign execution: PASSED"
    )

    print(
        "  In-memory results: PASSED"
    )

    print(
        "  Effective visibility: PASSED"
    )

    print(
        "  Safety metrics: PASSED"
    )

    print(
        "  C01 equivalence: PASSED"
    )

    print(
        "  JSON storage: PASSED"
    )

    print(
        "  JSON retrieval: PASSED"
    )

    print(
        "  Stored metrics: PASSED"
    )

    print(
        "\nTest completed successfully."
    )


if __name__ == "__main__":

    main()