# -*- coding: utf-8 -*-
"""
Test for the ADULIS experiment campaign.
"""

import sys
from pathlib import Path


# ---------------------------------------------------------
# Project root
# ---------------------------------------------------------

PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent
)

if str(PROJECT_ROOT) not in sys.path:

    sys.path.insert(
        0,
        str(PROJECT_ROOT)
    )


# ---------------------------------------------------------
# Imports
# ---------------------------------------------------------

from control.baseline_controller import (
    BaselineController
)

from control.adulis_controller import (
    ADULISController
)

from experiments.experiment import (
    Experiment
)

from experiments.experiment_config import (
    ExperimentConfig
)

from experiments.experiment_campaign import (
    ExperimentCampaign
)

from experiments.experiment_result_store import (
    ExperimentResultStore
)


# ---------------------------------------------------------
# Configuration
# ---------------------------------------------------------

def create_config():

    return ExperimentConfig(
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


# ---------------------------------------------------------
# Main
# ---------------------------------------------------------

def main():

    config = create_config()

    # -----------------------------------------------------
    # Baseline
    # -----------------------------------------------------

    baseline_controller = BaselineController(
        activation_range=45.0,
        minimum_intensity=0.20,
        maximum_intensity=1.00,
    )

    baseline_experiment = Experiment(
        experiment_id="E03-BL",
        name="Baseline constant-speed scenario",
        description=(
            "Two users moving at constant speed "
            "with baseline lighting control."
        ),
        config=config,
        controller=baseline_controller,
    )

    # -----------------------------------------------------
    # ADULIS
    # -----------------------------------------------------

    adulis_controller = ADULISController(
        minimum_intensity=0.20,
        maximum_intensity=1.00,
        full_intensity_range=15.0,
        activation_range=45.0,
    )

    adulis_experiment = Experiment(
        experiment_id="E03-AD",
        name="ADULIS constant-speed scenario",
        description=(
            "Two users moving at constant speed "
            "with adaptive ADULIS lighting control."
        ),
        config=config,
        controller=adulis_controller,
    )

    # -----------------------------------------------------
    # Result store
    # -----------------------------------------------------

    store = ExperimentResultStore(
        root_directory=PROJECT_ROOT / "results"
    )

    # -----------------------------------------------------
    # Campaign
    # -----------------------------------------------------

    campaign = ExperimentCampaign(
        name="ADULIS thesis experimental campaign",
        result_store=store,
    )

    campaign.add_experiment(
        baseline_experiment
    )

    campaign.add_experiment(
        adulis_experiment
    )

    # -----------------------------------------------------
    # Campaign information
    # -----------------------------------------------------

    print(
        "\nExperiment Campaign Test"
    )

    print(
        "=" * 70
    )

    print(
        f"Campaign: "
        f"{campaign.name}"
    )

    print(
        f"Number of experiments: "
        f"{len(campaign)}"
    )

    print(
        "\nExperiments:"
    )

    for experiment in campaign.experiments:

        print(
            f"  {experiment.experiment_id} | "
            f"{experiment.name}"
        )

    # -----------------------------------------------------
    # Execute campaign
    # -----------------------------------------------------

    results = campaign.run(
        save_results=True
    )

    # -----------------------------------------------------
    # Results in memory
    # -----------------------------------------------------

    print(
        "\nResults in memory:"
    )

    print(
        "-" * 70
    )

    for result in results:

        print(
            f"  {result.experiment_id}"
        )

    # -----------------------------------------------------
    # Results stored on disk
    # -----------------------------------------------------

    print(
        "\nResults stored on disk:"
    )

    print(
        "-" * 70
    )

    stored_ids = (
        campaign.stored_experiment_ids()
    )

    for experiment_id in stored_ids:

        print(
            f"  {experiment_id}"
        )

    # -----------------------------------------------------
    # Load Baseline
    # -----------------------------------------------------

    print(
        "\nLoading E03-BL from JSON..."
    )

    baseline_data = (
        campaign.load_stored_result(
            "E03-BL"
        )
    )

    print(
        f"Loaded: "
        f"{baseline_data['experiment_id']}"
    )

    print(
        f"Final time: "
        f"{baseline_data['final_time']}"
    )

    # -----------------------------------------------------
    # Load ADULIS
    # -----------------------------------------------------

    print(
        "\nLoading E03-AD from JSON..."
    )

    adulis_data = (
        campaign.load_stored_result(
            "E03-AD"
        )
    )

    print(
        f"Loaded: "
        f"{adulis_data['experiment_id']}"
    )

    print(
        f"Final time: "
        f"{adulis_data['final_time']}"
    )

    # -----------------------------------------------------
    # Validation
    # -----------------------------------------------------

    print(
        "\nValidation:"
    )

    print(
        "-" * 70
    )

    if len(results) != 2:

        raise RuntimeError(
            "The campaign did not generate "
            "exactly two results."
        )

    if "E03-BL" not in stored_ids:

        raise RuntimeError(
            "E03-BL was not stored."
        )

    if "E03-AD" not in stored_ids:

        raise RuntimeError(
            "E03-AD was not stored."
        )

    if (
        baseline_data["experiment_id"]
        != "E03-BL"
    ):

        raise RuntimeError(
            "Invalid E03-BL result."
        )

    if (
        adulis_data["experiment_id"]
        != "E03-AD"
    ):

        raise RuntimeError(
            "Invalid E03-AD result."
        )

    print(
        "Campaign execution: PASSED"
    )

    print(
        "Result storage: PASSED"
    )

    print(
        "Result retrieval: PASSED"
    )

    print(
        "\nTest completed successfully."
    )


if __name__ == "__main__":
    main()