# -*- coding: utf-8 -*-
"""
Created on Sun Sep  6 08:22:18 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Test for the ADULIS experiment factory.
"""

from experiments.experiment_factory import (
    create_baseline_experiment,
    create_adulis_experiment,
    create_experiment_pair,
    create_experiment_set,
)


def main():

    print(
        "\nExperiment Factory Test"
    )

    print(
        "=" * 70
    )

    # -----------------------------------------------------
    # Baseline
    # -----------------------------------------------------

    print(
        "\nCreating E03 Baseline..."
    )

    baseline = create_baseline_experiment(
        "E03"
    )

    print(
        "-" * 70
    )

    print(
        f"Experiment ID: "
        f"{baseline.experiment_id}"
    )

    print(
        f"Name: "
        f"{baseline.name}"
    )

    print(
        f"Controller: "
        f"{type(baseline.controller).__name__}"
    )

    assert (
        baseline.experiment_id
        == "E03-BL"
    )

    assert (
        type(baseline.controller).__name__
        == "BaselineController"
    )

    assert (
        baseline.config.street_length
        == 600.0
    )

    print(
        "\nBaseline creation: PASSED"
    )

    # -----------------------------------------------------
    # ADULIS
    # -----------------------------------------------------

    print(
        "\nCreating E03 ADULIS..."
    )

    adulis = create_adulis_experiment(
        "E03"
    )

    print(
        "-" * 70
    )

    print(
        f"Experiment ID: "
        f"{adulis.experiment_id}"
    )

    print(
        f"Name: "
        f"{adulis.name}"
    )

    print(
        f"Controller: "
        f"{type(adulis.controller).__name__}"
    )

    assert (
        adulis.experiment_id
        == "E03-AD"
    )

    assert (
        type(adulis.controller).__name__
        == "ADULISController"
    )

    assert (
        adulis.config.street_length
        == 600.0
    )

    print(
        "\nADULIS creation: PASSED"
    )

    # -----------------------------------------------------
    # Experiment pair
    # -----------------------------------------------------

    print(
        "\nCreating E03 experiment pair..."
    )

    pair = create_experiment_pair(
        "E03"
    )

    print(
        "-" * 70
    )

    for experiment in pair:

        print(
            f"{experiment.experiment_id}"
            f" | "
            f"{type(experiment.controller).__name__}"
        )

    assert len(pair) == 2

    assert (
        pair[0].experiment_id
        == "E03-BL"
    )

    assert (
        pair[1].experiment_id
        == "E03-AD"
    )

    print(
        "\nExperiment pair creation: PASSED"
    )

    # -----------------------------------------------------
    # Experiment set
    # -----------------------------------------------------

    print(
        "\nCreating E03 experiment set..."
    )

    experiment_set = create_experiment_set(
        "E03"
    )

    print(
        "-" * 70
    )

    for experiment in experiment_set:

        print(
            f"{experiment.experiment_id}"
        )

    assert len(experiment_set) == 2

    assert {
        experiment.experiment_id
        for experiment in experiment_set
    } == {
        "E03-BL",
        "E03-AD",
    }

    print(
        "\nExperiment set creation: PASSED"
    )

    # -----------------------------------------------------
    # Final validation
    # -----------------------------------------------------

    print(
        "\n" + "=" * 70
    )

    print(
        "All tests completed successfully."
    )


if __name__ == "__main__":
    main()