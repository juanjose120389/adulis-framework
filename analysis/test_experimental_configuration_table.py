# -*- coding: utf-8 -*-
"""
ADULIS experimental configuration table.

Exports the 40 experimental scenarios to CSV and prints
a compact validation table in the console.
"""

import csv
import sys
from pathlib import Path


# ------------------------------------------------------------
# Project root
# ------------------------------------------------------------

PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent
)

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(
        0,
        str(PROJECT_ROOT)
    )


from experiments.experiment_catalog import ExperimentCatalog


# ------------------------------------------------------------
# Group assignment
# ------------------------------------------------------------

def get_group(
    scenario_id: str,
) -> str:
    """
    Return the experimental group associated with
    a scenario identifier.
    """

    scenario_number = int(
        scenario_id.replace("E", "")
    )

    if 1 <= scenario_number <= 8:
        return "movement_constant"

    if 9 <= scenario_number <= 16:
        return "movement_variable"

    if 17 <= scenario_number <= 24:
        return "streetlight_density"

    if 25 <= scenario_number <= 32:
        return "environment"

    if 33 <= scenario_number <= 40:
        return "street_configuration"

    raise ValueError(
        f"Unknown scenario ID: {scenario_id}"
    )


# ------------------------------------------------------------
# Row construction
# ------------------------------------------------------------

def build_row(
    scenario,
) -> dict:
    """
    Convert one ScenarioDefinition into a flat
    dictionary suitable for CSV export.
    """

    return {
        "scenario_id": scenario.scenario_id,
        "group": get_group(
            scenario.scenario_id
        ),
        "name": scenario.name,
        "number_of_users": (
            scenario.number_of_users
        ),
        "user_speed_m_s": (
            scenario.user_speed
        ),
        "movement_profile": (
            scenario.movement_profile_type
        ),
        "street_length_m": (
            scenario.street_length
        ),
        "street_width_m": (
            scenario.street_width
        ),
        "number_of_streetlights": (
            scenario.number_of_streetlights
        ),
        "streetlight_spacing_m": (
            scenario.streetlight_spacing
        ),
        "streetlight_height_m": (
            scenario.streetlight_height
        ),
        "time_step_s": (
            scenario.time_step
        ),
        "duration_s": (
            scenario.duration
        ),
        "user_initial_margin_m": (
            scenario.user_initial_margin
        ),
        "environment": (
            scenario.environment_name
        ),
        "visibility_factor": (
            scenario.environment_visibility_factor
        ),
    }


# ------------------------------------------------------------
# CSV export
# ------------------------------------------------------------

def export_csv(
    rows: list[dict],
    output_file: Path,
) -> None:
    """
    Export the experimental configuration table.
    """

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    fieldnames = [
        "scenario_id",
        "group",
        "name",
        "number_of_users",
        "user_speed_m_s",
        "movement_profile",
        "street_length_m",
        "street_width_m",
        "number_of_streetlights",
        "streetlight_spacing_m",
        "streetlight_height_m",
        "time_step_s",
        "duration_s",
        "user_initial_margin_m",
        "environment",
        "visibility_factor",
    ]

    with output_file.open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as csv_file:

        writer = csv.DictWriter(
            csv_file,
            fieldnames=fieldnames,
        )

        writer.writeheader()
        writer.writerows(rows)


# ------------------------------------------------------------
# Console table
# ------------------------------------------------------------

def print_table(
    rows: list[dict],
    output_file: Path,
) -> None:
    """
    Print a compact experimental configuration table.
    """

    separator_length = 138

    print()
    print("=" * separator_length)
    print(
        "ADULIS EXPERIMENTAL "
        "CONFIGURATION TABLE"
    )
    print("=" * separator_length)

    print(
        f"{'ID':<5}"
        f"{'GROUP':<24}"
        f"{'USERS':>7}"
        f"{'SPEED':>9}"
        f"{'PROFILE':>12}"
        f"{'LENGTH':>10}"
        f"{'WIDTH':>9}"
        f"{'LIGHTS':>9}"
        f"{'SPACING':>10}"
        f"{'HEIGHT':>9}"
        f"{'VIS.':>8}"
    )

    print("-" * separator_length)

    for row in rows:

        print(
            f"{row['scenario_id']:<5}"
            f"{row['group']:<24}"
            f"{row['number_of_users']:>7}"
            f"{row['user_speed_m_s']:>9.2f}"
            f"{row['movement_profile']:>12}"
            f"{row['street_length_m']:>10.1f}"
            f"{row['street_width_m']:>9.1f}"
            f"{row['number_of_streetlights']:>9}"
            f"{row['streetlight_spacing_m']:>10.1f}"
            f"{row['streetlight_height_m']:>9.1f}"
            f"{row['visibility_factor']:>8.2f}"
        )

    print()
    print("=" * separator_length)

    print(
        f"Scenarios exported: "
        f"{len(rows)}"
    )

    print(
        f"CSV file: "
        f"{output_file}"
    )

    print("=" * separator_length)


# ------------------------------------------------------------
# Main
# ------------------------------------------------------------

def main() -> None:
    """
    Build, validate, export, and display the complete
    ADULIS experimental configuration catalog.
    """

    catalog = ExperimentCatalog()

    catalog.validate()

    scenarios = catalog.get_all()

    rows = [
        build_row(scenario)
        for scenario in scenarios
    ]

    output_file = (
        PROJECT_ROOT
        / "analysis"
        / "output"
        / "experimental_configuration_table.csv"
    )

    export_csv(
        rows,
        output_file,
    )

    print_table(
        rows,
        output_file,
    )


if __name__ == "__main__":
    main()