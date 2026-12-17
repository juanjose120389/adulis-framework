# -*- coding: utf-8 -*-
"""
Created on Fri Sep  4 15:09:17 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Test for ExperimentResultStore.
"""

import sys
from pathlib import Path

# ---------------------------------------------------------
# Project root
# ---------------------------------------------------------

PROJECT_ROOT = Path(
    __file__
).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:

    sys.path.insert(
        0,
        str(PROJECT_ROOT),
    )


# ---------------------------------------------------------
# Imports
# ---------------------------------------------------------

from control.baseline_controller import BaselineController

from experiments.experiment import Experiment
from experiments.experiment_config import ExperimentConfig
from experiments.experiment_result_store import (
    ExperimentResultStore,
)


def main():

    # -----------------------------------------------------
    # Configuration
    # -----------------------------------------------------

    config = ExperimentConfig(
        street_length=600.0,
        street_width=7.0,
        number_of_streetlights=20,
        streetlight_spacing=30.0,
        streetlight_height=8.0,
        number_of_users=2,
        user_speed=1.4,
        time_step=1.0,
        duration=60.0,
        user_initial_margin=30.0,
        movement_profile_type="constant",
        environment_name="normal",
        environment_visibility_factor=1.0,
    )

    # -----------------------------------------------------
    # Controller
    # -----------------------------------------------------

    controller = BaselineController(
        activation_range=45.0,
        minimum_intensity=0.20,
        maximum_intensity=1.00,
    )

    # -----------------------------------------------------
    # Experiment
    # -----------------------------------------------------

    experiment = Experiment(
        experiment_id="E03-BL",
        name="Baseline constant-speed scenario",
        description=(
            "Two users moving at constant speed "
            "with baseline lighting control."
        ),
        config=config,
        controller=controller,
    )

    # -----------------------------------------------------
    # Execute experiment
    # -----------------------------------------------------

    print("\nRunning experiment...")
    print("=" * 70)

    result = experiment.run()

    print(
        f"Experiment completed: "
        f"{result.experiment_id}"
    )

    # -----------------------------------------------------
    # Create store
    # -----------------------------------------------------

    store = ExperimentResultStore(
        root_directory=PROJECT_ROOT / "results"
    )

    # -----------------------------------------------------
    # Save result
    # -----------------------------------------------------

    print("\nSaving result...")
    print("-" * 70)

    output_path = store.save(result)

    print(
        f"Result saved to:\n"
        f"{output_path}"
    )

    # -----------------------------------------------------
    # Verify file
    # -----------------------------------------------------

    print("\nChecking stored result...")
    print("-" * 70)

    exists = store.exists(
        "E03-BL"
    )

    print(
        f"E03-BL exists: {exists}"
    )

    # -----------------------------------------------------
    # Load result
    # -----------------------------------------------------

    print("\nLoading result...")
    print("-" * 70)

    stored_result = store.load(
        "E03-BL"
    )

    print(
        f"Loaded experiment ID: "
        f"{stored_result['experiment_id']}"
    )

    # -----------------------------------------------------
    # Inspect stored information
    # -----------------------------------------------------

    print("\nStored information:")
    print("-" * 70)

    print(
        f"Experiment ID: "
        f"{stored_result.get('experiment_id')}"
    )

    print(
        f"Name: "
        f"{stored_result.get('name')}"
    )

    print(
        f"Final time: "
        f"{stored_result.get('final_time')}"
    )

    print(
        "\nStored metric groups:"
    )

    metrics = stored_result.get(
        "metrics",
        {}
    )

    for metric_group in metrics:

        print(
            f"  - {metric_group}"
        )

    # -----------------------------------------------------
    # List experiments
    # -----------------------------------------------------

    print("\nStored experiments:")
    print("-" * 70)

    experiment_ids = (
        store.list_experiments()
    )

    for experiment_id in experiment_ids:

        print(
            f"  {experiment_id}"
        )

    # -----------------------------------------------------
    # Validation
    # -----------------------------------------------------

    print("\nValidation:")
    print("-" * 70)

    if not exists:

        raise RuntimeError(
            "Stored result was not found."
        )

    if stored_result.get(
        "experiment_id"
    ) != "E03-BL":

        raise RuntimeError(
            "Loaded experiment ID does not match."
        )

    if not metrics:

        raise RuntimeError(
            "No metrics were stored."
        )

    print(
        "JSON storage validation: PASSED"
    )

    print(
        "\nTest completed successfully."
    )


if __name__ == "__main__":
    main()