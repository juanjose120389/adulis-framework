# -*- coding: utf-8 -*-
"""
Created on Sun Sep  6 21:00:02 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Test complete ADULIS experimental campaign.

40 experimental scenarios
x
2 control strategies
=
80 experiment executions.
"""

import os
import sys


# ---------------------------------------------------------
# Ensure project root is available when running from Spyder
# ---------------------------------------------------------

PROJECT_ROOT = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(
        0,
        PROJECT_ROOT,
    )


from experiments.experiment_campaign import ExperimentCampaign
from experiments.experiment_catalog import build_experiment_catalog


def main():

    print("\n" + "=" * 70)
    print("ADULIS EXPERIMENTAL CAMPAIGN TEST")
    print("=" * 70)

    # -----------------------------------------------------
    # Build catalog
    # -----------------------------------------------------

    experiments = build_experiment_catalog()

    print(
        f"\nExperiment executions generated: "
        f"{len(experiments)}"
    )

    # -----------------------------------------------------
    # Validate expected number
    # -----------------------------------------------------

    expected_experiments = 80

    if len(experiments) != expected_experiments:

        raise RuntimeError(
            f"Expected {expected_experiments} experiment "
            f"executions but generated {len(experiments)}."
        )

    print(
        "Catalog validation: PASSED"
    )

    # -----------------------------------------------------
    # Validate IDs
    # -----------------------------------------------------

    experiment_ids = [
        experiment.experiment_id
        for experiment in experiments
    ]

    expected_ids = []

    for number in range(1, 41):

        expected_ids.append(
            f"E{number:02d}-BL"
        )

        expected_ids.append(
            f"E{number:02d}-AD"
        )

    if set(experiment_ids) != set(expected_ids):

        missing = sorted(
            set(expected_ids)
            - set(experiment_ids)
        )

        unexpected = sorted(
            set(experiment_ids)
            - set(expected_ids)
        )

        raise RuntimeError(
            f"Experiment ID validation failed.\n"
            f"Missing: {missing}\n"
            f"Unexpected: {unexpected}"
        )

    print(
        "Experiment ID validation: PASSED"
    )

    # -----------------------------------------------------
    # Create campaign
    # -----------------------------------------------------

    campaign = ExperimentCampaign(
        name="ADULIS thesis experimental campaign"
    )

    campaign.add_experiments(
        experiments
    )

    print(
        f"\nCampaign: {campaign.name}"
    )

    print(
        f"Experiments in campaign: "
        f"{campaign.number_of_experiments}"
    )

    # -----------------------------------------------------
    # Show scenario structure
    # -----------------------------------------------------

    print(
        "\nExperimental scenarios:"
    )

    for number in range(1, 41):

        baseline_id = f"E{number:02d}-BL"
        adulis_id = f"E{number:02d}-AD"

        baseline = campaign.get_experiment(
            baseline_id
        )

        adulis = campaign.get_experiment(
            adulis_id
        )

        if baseline is None or adulis is None:

            raise RuntimeError(
                f"Missing experiment pair for E{number:02d}"
            )

        print(
            f"  E{number:02d} | "
            f"{baseline_id} + {adulis_id}"
        )

    print(
        "\nScenario structure validation: PASSED"
    )

    # -----------------------------------------------------
    # Execute campaign
    # -----------------------------------------------------

    print(
        "\n" + "=" * 70
    )

    print(
        "Starting complete campaign..."
    )

    print(
        "This will execute 80 simulations."
    )

    print(
        "=" * 70
    )

    results = campaign.run(
        save_results=True
    )

    # -----------------------------------------------------
    # Validate results
    # -----------------------------------------------------

    print(
        "\n" + "=" * 70
    )
    print(
        "CAMPAIGN RESULT VALIDATION"
    )
    print(
        "=" * 70
    )

    print(
        f"\nResults generated: "
        f"{len(results)}"
    )

    if len(results) != 80:

        raise RuntimeError(
            f"Expected 80 results but obtained "
            f"{len(results)}."
        )

    print(
        "Campaign execution: PASSED"
    )

    # -----------------------------------------------------
    # Validate in-memory retrieval
    # -----------------------------------------------------

    print(
        "\nChecking in-memory results..."
    )

    for number in range(1, 41):

        for suffix in ("BL", "AD"):

            experiment_id = (
                f"E{number:02d}-{suffix}"
            )

            result = campaign.get_result(
                experiment_id
            )

            if result is None:

                raise RuntimeError(
                    f"Result not found in memory: "
                    f"{experiment_id}"
                )

    print(
        "In-memory result retrieval: PASSED"
    )

    # -----------------------------------------------------
    # Validate disk storage
    # -----------------------------------------------------

    print(
        "\nChecking JSON storage..."
    )

    stored_ids = (
        campaign.stored_experiment_ids()
    )

    stored_id_set = set(
        stored_ids
    )

    missing_stored = (
        set(expected_ids)
        - stored_id_set
    )

    if missing_stored:

        raise RuntimeError(
            "The following results were not "
            f"stored on disk: {sorted(missing_stored)}"
        )

    print(
        f"Stored results found: "
        f"{len(stored_ids)}"
    )

    print(
        "JSON storage validation: PASSED"
    )

    # -----------------------------------------------------
    # Validate loading
    # -----------------------------------------------------

    print(
        "\nChecking JSON retrieval..."
    )

    for experiment_id in (
        "E01-BL",
        "E01-AD",
        "E03-BL",
        "E03-AD",
        "E20-BL",
        "E20-AD",
        "E40-BL",
        "E40-AD",
    ):

        loaded = campaign.load_stored_result(
            experiment_id
        )

        if loaded is None:

            raise RuntimeError(
                f"Could not load "
                f"{experiment_id}"
            )

        print(
            f"  Loaded: {experiment_id}"
        )

    print(
        "Stored result retrieval: PASSED"
    )

    # -----------------------------------------------------
    # Final validation
    # -----------------------------------------------------

    print(
        "\n" + "=" * 70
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
        "  Campaign execution: PASSED"
    )

    print(
        "  In-memory results: PASSED"
    )

    print(
        "  JSON storage: PASSED"
    )

    print(
        "  JSON retrieval: PASSED"
    )

    print(
        "\nTest completed successfully."
    )


if __name__ == "__main__":
    main()