# -*- coding: utf-8 -*-
"""
Created on Tue Sep  8 13:11:54 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Validation test for the ADULIS campaign matrix.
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


from analysis.campaign_matrix import (
    CampaignMatrix,
)


# --------------------------------------------------
# Main test
# --------------------------------------------------

def main():

    print("\n" + "=" * 70)
    print("ADULIS CAMPAIGN MATRIX TEST")
    print("=" * 70)

    matrix_builder = CampaignMatrix()

    # --------------------------------------------------
    # Build matrix
    # --------------------------------------------------

    print("\nBuilding campaign matrix...")
    print("-" * 70)

    matrix = (
        matrix_builder.build()
    )

    print(
        f"Rows generated: "
        f"{len(matrix)}"
    )

    # --------------------------------------------------
    # Validate matrix
    # --------------------------------------------------

    matrix_builder.validate(
        matrix
    )

    print(
        "40 matrix rows: PASSED"
    )

    print(
        "Scenario IDs E01-E40: PASSED"
    )

    print(
        "Experimental groups: PASSED"
    )

    # --------------------------------------------------
    # Display groups
    # --------------------------------------------------

    print("\nExperimental groups:")
    print("-" * 70)

    for group in (
        matrix_builder.group_names()
    ):

        rows = (
            matrix_builder.get_group_rows(
                group
            )
        )

        print(
            f"{group}: "
            f"{len(rows)} scenarios"
        )

        assert len(rows) == 8

    # --------------------------------------------------
    # Validate E03
    # --------------------------------------------------

    e03 = (
        matrix_builder.get_scenario(
            "E03"
        )
    )

    assert e03 is not None

    print("\nE03 matrix validation:")
    print("-" * 70)

    print(
        f"Scenario: "
        f"{e03.scenario_id}"
    )

    print(
        f"Group: "
        f"{e03.group}"
    )

    print(
        f"Baseline energy: "
        f"{e03.baseline_energy_Wh:.4f} Wh"
    )

    print(
        f"ADULIS energy: "
        f"{e03.adulis_energy_Wh:.4f} Wh"
    )

    print(
        f"Energy reduction: "
        f"{e03.energy_reduction_percentage:.2f}%"
    )

    print(
        f"Baseline compliance: "
        f"{e03.baseline_illumination_compliance:.2f}%"
    )

    print(
        f"ADULIS compliance: "
        f"{e03.adulis_illumination_compliance:.2f}%"
    )

    assert (
        e03.group
        == "movement_constant"
    )

    assert (
        abs(
            e03.baseline_energy_Wh
            - 11.6284
        )
        < 0.0001
    )

    assert (
        abs(
            e03.adulis_energy_Wh
            - 9.8767
        )
        < 0.0001
    )

    assert (
        abs(
            e03.energy_reduction_percentage
            - 15.06
        )
        < 0.01
    )

    print(
        "E03 values: PASSED"
    )

    # --------------------------------------------------
    # Validate group distribution
    # --------------------------------------------------

    print("\nGroup distribution:")
    print("-" * 70)

    expected_groups = {
        "movement_constant": (
            "E01-E08"
        ),
        "movement_variable": (
            "E09-E16"
        ),
        "streetlight_density": (
            "E17-E24"
        ),
        "environment": (
            "E25-E32"
        ),
        "street_geometry": (
            "E33-E40"
        ),
    }

    for group, expected_range in (
        expected_groups.items()
    ):

        rows = (
            matrix_builder.get_group_rows(
                group
            )
        )

        first_id = rows[0].scenario_id
        last_id = rows[-1].scenario_id

        print(
            f"{group}: "
            f"{first_id}-{last_id} "
            f"({expected_range})"
        )

        assert (
            f"{first_id}-{last_id}"
            == expected_range
        )

    print(
        "Group distribution: PASSED"
    )

    # --------------------------------------------------
    # Final validation
    # --------------------------------------------------

    print("\n" + "=" * 70)
    print("VALIDATION")
    print("=" * 70)

    print(
        "JSON loading: PASSED"
    )

    print(
        "40 matrix rows: PASSED"
    )

    print(
        "Scenario IDs: PASSED"
    )

    print(
        "Experimental groups: PASSED"
    )

    print(
        "E03 validation: PASSED"
    )

    print(
        "Matrix integrity: PASSED"
    )

    print(
        "\nTest completed successfully."
    )


if __name__ == "__main__":
    main()