# -*- coding: utf-8 -*-
"""
Test experiment definitions for the ADULIS framework.
"""

from experiments.experiment_definitions import (
    get_e03_config,
    get_experiment_definition,
    get_available_experiment_ids,
)


def main():

    print(
        "\nExperiment Definitions Test"
    )

    print(
        "=" * 70
    )

    # -----------------------------------------------------
    # Test E03 configuration
    # -----------------------------------------------------

    print(
        "\nLoading E03 configuration..."
    )

    config = get_e03_config()

    print(
        "-" * 70
    )

    print(
        f"Street length: "
        f"{config.street_length} m"
    )

    print(
        f"Streetlights: "
        f"{config.number_of_streetlights}"
    )

    print(
        f"Users: "
        f"{config.number_of_users}"
    )

    print(
        f"User speed: "
        f"{config.user_speed} m/s"
    )

    print(
        f"Duration: "
        f"{config.duration} s"
    )

    # -----------------------------------------------------
    # Validate configuration
    # -----------------------------------------------------

    assert config.street_length == 600.0
    assert config.street_width == 7.0

    assert config.number_of_streetlights == 20
    assert config.streetlight_spacing == 30.0
    assert config.streetlight_height == 8.0

    assert config.number_of_users == 2
    assert config.user_speed == 1.4

    assert config.time_step == 1.0
    assert config.duration == 60.0

    assert config.user_initial_margin == 30.0

    assert (
        config.movement_profile_type
        == "constant"
    )

    assert (
        config.environment_name
        == "normal"
    )

    assert (
        config.environment_visibility_factor
        == 1.0
    )

    print(
        "\nE03 configuration: PASSED"
    )

    # -----------------------------------------------------
    # Test complete definition
    # -----------------------------------------------------

    print(
        "\nLoading complete E03 definition..."
    )

    definition = get_experiment_definition(
        "E03"
    )

    print(
        "-" * 70
    )

    print(
        f"Experiment ID: "
        f"{definition['experiment_id']}"
    )

    print(
        f"Name: "
        f"{definition['name']}"
    )

    print(
        f"Description: "
        f"{definition['description']}"
    )

    assert (
        definition["experiment_id"]
        == "E03"
    )

    assert (
        definition["config"]
        == config
    )

    print(
        "\nComplete experiment definition: PASSED"
    )

    # -----------------------------------------------------
    # Test available experiments
    # -----------------------------------------------------

    print(
        "\nAvailable experiments..."
    )

    experiment_ids = (
        get_available_experiment_ids()
    )

    print(
        "-" * 70
    )

    for experiment_id in experiment_ids:
        print(
            f"  {experiment_id}"
        )

    assert "E03" in experiment_ids

    print(
        "\nExperiment registry: PASSED"
    )

    # -----------------------------------------------------
    # Test invalid experiment
    # -----------------------------------------------------

    print(
        "\nTesting invalid experiment ID..."
    )

    try:

        get_experiment_definition(
            "E99"
        )

        raise AssertionError(
            "Unknown experiment ID was not rejected."
        )

    except ValueError:
        print(
            "Invalid experiment rejection: PASSED"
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