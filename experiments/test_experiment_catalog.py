
# -*- coding: utf-8 -*-
"""
Test for the ADULIS experimental scenario catalog.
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


from experiments.experiment_catalog import (
    ExperimentCatalog,
)


def main():

    print("\n" + "=" * 70)
    print("ADULIS EXPERIMENT CATALOG TEST")
    print("=" * 70)

    # --------------------------------------------------
    # Create catalog
    # --------------------------------------------------

    catalog = ExperimentCatalog()

    print(
        f"\nCatalog: {catalog}"
    )

    # --------------------------------------------------
    # Validate
    # --------------------------------------------------

    print(
        "\nValidating catalog..."
    )

    catalog.validate()

    print(
        "Catalog validation: PASSED"
    )

    # --------------------------------------------------
    # Number of scenarios
    # --------------------------------------------------

    print(
        f"\nNumber of scenarios: "
        f"{catalog.number_of_scenarios}"
    )

    if catalog.number_of_scenarios != 40:

        raise RuntimeError(
            "Expected exactly 40 scenarios."
        )

    print(
        "Scenario count: PASSED"
    )

    # --------------------------------------------------
    # IDs
    # --------------------------------------------------

    print(
        "\nScenario IDs:"
    )

    for scenario_id in catalog.ids():

        print(
            f"  {scenario_id}"
        )

    expected_ids = [
        f"E{i:02d}"
        for i in range(1, 41)
    ]

    if catalog.ids() != expected_ids:

        raise RuntimeError(
            "Scenario IDs are not E01 through E40."
        )

    print(
        "\nScenario IDs: PASSED"
    )

    # --------------------------------------------------
    # Scenario descriptions
    # --------------------------------------------------

    print(
        "\nScenario catalog:"
    )

    print("-" * 70)

    for scenario in catalog.get_all():

        print(
            f"{scenario.scenario_id} | "
            f"{scenario.name}"
        )

        print(
            f"     Users: "
            f"{scenario.number_of_users} | "
            f"Speed: "
            f"{scenario.user_speed:.1f} m/s | "
            f"Movement: "
            f"{scenario.movement_profile_type}"
        )

        print(
            f"     Street: "
            f"{scenario.street_length:.1f} m | "
            f"{scenario.street_width:.1f} m | "
            f"Lights: "
            f"{scenario.number_of_streetlights}"
        )

        print(
            f"     Environment: "
            f"{scenario.environment_name}"
        )

    # --------------------------------------------------
    # E03 validation
    # --------------------------------------------------

    print(
        "\n" + "=" * 70
    )

    print(
        "E03 VALIDATION"
    )

    print(
        "=" * 70
    )

    e03 = catalog.get("E03")

    if e03 is None:

        raise RuntimeError(
            "E03 was not found."
        )

    print(
        f"\nName: {e03.name}"
    )

    print(
        f"Users: {e03.number_of_users}"
    )

    print(
        f"Speed: {e03.user_speed} m/s"
    )

    print(
        f"Movement profile: "
        f"{e03.movement_profile_type}"
    )

    print(
        f"Street length: "
        f"{e03.street_length} m"
    )

    print(
        f"Streetlights: "
        f"{e03.number_of_streetlights}"
    )

    if e03.number_of_users != 2:
        raise RuntimeError("E03 users mismatch.")

    if e03.user_speed != 1.4:
        raise RuntimeError("E03 speed mismatch.")

    if e03.movement_profile_type != "constant":
        raise RuntimeError(
            "E03 movement profile mismatch."
        )

    if e03.street_length != 600.0:
        raise RuntimeError(
            "E03 street length mismatch."
        )

    if e03.number_of_streetlights != 20:
        raise RuntimeError(
            "E03 streetlight count mismatch."
        )

    print(
        "\nE03 configuration: PASSED"
    )

    # --------------------------------------------------
    # Final validation
    # --------------------------------------------------

    print(
        "\n" + "=" * 70
    )

    print(
        "CATALOG VALIDATION"
    )

    print(
        "=" * 70
    )

    print(
        "\n40 scenarios: PASSED"
    )

    print(
        "IDs E01-E40: PASSED"
    )

    print(
        "Configuration validation: PASSED"
    )

    print(
        "\nTest completed successfully."
    )


if __name__ == "__main__":

    main()

