# -*- coding: utf-8 -*-
"""
Created on Wed Sep  9 20:37:53 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Sensitivity analysis for ADULIS experiments.

This module performs a post-hoc sensitivity analysis of:

1. The relative illumination reference level.
2. The assumed reaction time used by the modeled
   visibility safety indicators.

The original simulations are NOT executed again.

Instead, the analysis uses the histories already stored
in the experiment JSON files.

The purpose is to evaluate whether the main conclusions
regarding illumination-reference attainment and modeled
visibility safety indicators depend strongly on the
selected analytical assumptions.

The analysis does not represent empirical human-safety
validation or regulatory lighting compliance.
"""

import csv
import json

from pathlib import Path
from statistics import mean

from model.illumination_reference import (
    DEFAULT_REFERENCE_ILLUMINATION,
)


# ------------------------------------------------------------
# Project paths
# ------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RESULTS_DIRECTORY = (
    PROJECT_ROOT
    / "results"
)

OUTPUT_DIRECTORY = (
    PROJECT_ROOT
    / "analysis"
    / "sensitivity_results"
)

DETAILED_OUTPUT_FILE = (
    OUTPUT_DIRECTORY
    / "sensitivity_detailed.csv"
)

SUMMARY_OUTPUT_FILE = (
    OUTPUT_DIRECTORY
    / "sensitivity_summary.csv"
)


# ------------------------------------------------------------
# Sensitivity parameters
# ------------------------------------------------------------

REFERENCE_MULTIPLIERS = [
    0.75,
    1.00,
    1.25,
]

REACTION_TIMES = [
    1.0,
    1.5,
    2.0,
    2.5,
    3.0,
]


# ------------------------------------------------------------
# Experiment control strategies
# ------------------------------------------------------------

BASELINE_SUFFIX = "-BL"
ADULIS_SUFFIX = "-AD"


# ------------------------------------------------------------
# Helpers
# ------------------------------------------------------------

def load_json(
    file_path: Path,
) -> dict:
    """
    Load one stored experiment result.
    """

    with file_path.open(
        "r",
        encoding="utf-8",
    ) as json_file:

        return json.load(
            json_file
        )


def find_experiment_files() -> list[Path]:
    """
    Find all stored experiment JSON files.
    """

    files = sorted(
        RESULTS_DIRECTORY.rglob(
            "*.json"
        )
    )

    return files


def scenario_id_from_experiment_id(
    experiment_id: str,
) -> str:
    """
    Extract the scenario identifier from an
    experiment identifier.

    Example
    -------
    E03-BL -> E03
    E03-AD -> E03
    """

    if experiment_id.endswith(
        BASELINE_SUFFIX
    ):
        return experiment_id[
            :-len(BASELINE_SUFFIX)
        ]

    if experiment_id.endswith(
        ADULIS_SUFFIX
    ):
        return experiment_id[
            :-len(ADULIS_SUFFIX)
        ]

    raise ValueError(
        "Unknown experiment identifier: "
        f"{experiment_id}"
    )


def control_strategy_from_experiment_id(
    experiment_id: str,
) -> str:
    """
    Determine the control strategy from the
    experiment identifier.
    """

    if experiment_id.endswith(
        BASELINE_SUFFIX
    ):
        return "BL"

    if experiment_id.endswith(
        ADULIS_SUFFIX
    ):
        return "AD"

    raise ValueError(
        "Unknown experiment identifier: "
        f"{experiment_id}"
    )


# ------------------------------------------------------------
# Experimental configuration signature
# ------------------------------------------------------------

def configuration_signature(
    config: dict,
) -> tuple:
    """
    Build a signature using parameters that define the
    computational experimental configuration.

    The environment name is intentionally excluded.
    The numerical visibility factor is included.

    This allows repeated reference configurations from
    different experimental blocks to be identified as
    duplicates for global analysis.
    """

    return (
        float(
            config["street_length"]
        ),
        float(
            config["street_width"]
        ),
        int(
            config["number_of_streetlights"]
        ),
        float(
            config["streetlight_spacing"]
        ),
        float(
            config["streetlight_height"]
        ),
        int(
            config["number_of_users"]
        ),
        float(
            config["user_speed"]
        ),
        float(
            config["time_step"]
        ),
        float(
            config["duration"]
        ),
        float(
            config["user_initial_margin"]
        ),
        str(
            config["movement_profile_type"]
        ),
        float(
            config[
                "environment_visibility_factor"
            ]
        ),
    )


# ------------------------------------------------------------
# Illumination calculations
# ------------------------------------------------------------

def flatten_illumination_history(
    illumination_history,
) -> list[float]:
    """
    Flatten user illumination observations.
    """

    return [
        float(value)
        for time_step
        in illumination_history
        for value
        in time_step
    ]


def calculate_reference_attainment(
    illumination_history,
    reference_illumination: float,
) -> float:
    """
    Calculate the percentage of relative illumination
    observations that attain the selected reference.

    This is an internal model-based reference attainment
    percentage and not regulatory compliance.
    """

    values = (
        flatten_illumination_history(
            illumination_history
        )
    )

    if not values:
        return 0.0

    attained = sum(
        1
        for value in values
        if value
        >= reference_illumination
    )

    return (
        attained
        / len(values)
        * 100.0
    )


# ------------------------------------------------------------
# Modeled effective visibility
# ------------------------------------------------------------

def calculate_effective_visibility(
    environmental_visibility: float,
    illumination: float,
    reference_illumination: float,
) -> float:
    """
    Calculate modeled effective visibility.

    The model uses:

        illumination_factor =
            min(
                1,
                illumination
                / reference_illumination
            )

        effective_visibility =
            environmental_visibility
            * illumination_factor

    This is an experimental normalized coupling model.

    It does not imply that a proportional change in
    relative illumination produces an equivalent
    proportional change in human visibility distance.
    """

    if reference_illumination <= 0.0:
        raise ValueError(
            "reference_illumination must be "
            "greater than zero."
        )

    if environmental_visibility < 0.0:
        raise ValueError(
            "environmental_visibility must not "
            "be negative."
        )

    if illumination <= 0.0:
        illumination_factor = 0.0

    else:
        illumination_factor = min(
            1.0,
            illumination
            / reference_illumination,
        )

    return (
        environmental_visibility
        * illumination_factor
    )


# ------------------------------------------------------------
# Modeled safety calculations
# ------------------------------------------------------------

def calculate_safety_metrics(
    history: dict,
    reference_illumination: float,
    reaction_time: float,
) -> dict[str, float]:
    """
    Recalculate modeled visibility safety metrics.

    The modeled reaction distance is:

        D_r = speed * reaction_time

    The modeled visibility safety margin is:

        M_s = effective_visibility - D_r

    A modeled critical visibility event occurs when:

        M_s < 0

    These indicators are analytical surrogates and do
    not represent observed accident risk.
    """

    if reaction_time < 0.0:
        raise ValueError(
            "reaction_time must not "
            "be negative."
        )

    illumination_history = history[
        "illumination_history"
    ]

    visibility_history = history[
        "visibility_history"
    ]

    user_states = history[
        "user_states"
    ]

    if not (
        len(illumination_history)
        == len(visibility_history)
        == len(user_states)
    ):
        raise ValueError(
            "History lengths are inconsistent."
        )

    safety_margins = []
    critical_events = 0
    observations = 0

    for time_index in range(
        len(user_states)
    ):

        illumination_levels = (
            illumination_history[
                time_index
            ]
        )

        states = user_states[
            time_index
        ]

        environmental_visibility = float(
            visibility_history[
                time_index
            ]
        )

        if (
            len(illumination_levels)
            != len(states)
        ):
            raise ValueError(
                "The number of illumination "
                "values must match the number "
                "of users at time index "
                f"{time_index}."
            )

        for user_index, user_state in enumerate(
            states
        ):

            illumination = float(
                illumination_levels[
                    user_index
                ]
            )

            speed = float(
                user_state[
                    "speed"
                ]
            )

            effective_visibility = (
                calculate_effective_visibility(
                    environmental_visibility=(
                        environmental_visibility
                    ),
                    illumination=illumination,
                    reference_illumination=(
                        reference_illumination
                    ),
                )
            )

            reaction_distance = (
                speed
                * reaction_time
            )

            safety_margin = (
                effective_visibility
                - reaction_distance
            )

            safety_margins.append(
                safety_margin
            )

            observations += 1

            if safety_margin < 0.0:
                critical_events += 1

    if not safety_margins:
        return {
            "average_safety_margin": 0.0,
            "minimum_safety_margin": 0.0,
            "critical_events": 0.0,
            "critical_event_percentage": 0.0,
            "observations": 0.0,
        }

    critical_event_percentage = (
        critical_events
        / observations
        * 100.0
    )

    return {
        "average_safety_margin": mean(
            safety_margins
        ),
        "minimum_safety_margin": min(
            safety_margins
        ),
        "critical_events": float(
            critical_events
        ),
        "critical_event_percentage": (
            critical_event_percentage
        ),
        "observations": float(
            observations
        ),
    }


# ------------------------------------------------------------
# Load campaign
# ------------------------------------------------------------

def load_campaign() -> dict[str, dict]:
    """
    Load all stored BL and AD experiment results.
    """

    experiment_files = (
        find_experiment_files()
    )

    if not experiment_files:
        raise FileNotFoundError(
            "No experiment JSON files were found in "
            f"{RESULTS_DIRECTORY}"
        )

    campaign = {}

    for file_path in experiment_files:

        data = load_json(
            file_path
        )

        experiment_id = data.get(
            "experiment_id"
        )

        if not experiment_id:
            continue

        if not (
            experiment_id.endswith(
                BASELINE_SUFFIX
            )
            or experiment_id.endswith(
                ADULIS_SUFFIX
            )
        ):
            continue

        campaign[
            experiment_id
        ] = data

    return campaign


# ------------------------------------------------------------
# Paired scenarios
# ------------------------------------------------------------

def build_scenario_pairs(
    campaign: dict[str, dict],
) -> dict[str, dict]:
    """
    Pair Baseline and ADULIS results by scenario.
    """

    pairs = {}

    for experiment_id, data in (
        campaign.items()
    ):

        scenario_id = (
            scenario_id_from_experiment_id(
                experiment_id
            )
        )

        strategy = (
            control_strategy_from_experiment_id(
                experiment_id
            )
        )

        if scenario_id not in pairs:
            pairs[
                scenario_id
            ] = {}

        pairs[
            scenario_id
        ][
            strategy
        ] = data

    incomplete = [
        scenario_id
        for scenario_id, pair
        in pairs.items()
        if (
            "BL" not in pair
            or "AD" not in pair
        )
    ]

    if incomplete:
        raise ValueError(
            "Incomplete BL/AD scenario pairs: "
            + ", ".join(
                incomplete
            )
        )

    return dict(
        sorted(
            pairs.items()
        )
    )


# ------------------------------------------------------------
# Unique experimental configurations
# ------------------------------------------------------------

def select_unique_scenarios(
    pairs: dict[str, dict],
) -> tuple[
    dict[str, dict],
    dict[str, str],
]:
    """
    Select one scenario per unique computational
    configuration.

    Returns
    -------
    unique_pairs:
        Scenario pairs retained for global sensitivity
        analysis.

    duplicate_map:
        Mapping from excluded repeated scenario ID to
        the first equivalent scenario ID retained.
    """

    signatures = {}
    unique_pairs = {}
    duplicate_map = {}

    for scenario_id, pair in (
        pairs.items()
    ):

        baseline_config = (
            pair["BL"]["config"]
        )

        signature = (
            configuration_signature(
                baseline_config
            )
        )

        if signature in signatures:

            duplicate_map[
                scenario_id
            ] = signatures[
                signature
            ]

            continue

        signatures[
            signature
        ] = scenario_id

        unique_pairs[
            scenario_id
        ] = pair

    return (
        unique_pairs,
        duplicate_map,
    )


# ------------------------------------------------------------
# Scenario sensitivity analysis
# ------------------------------------------------------------

def analyze_scenario(
    scenario_id: str,
    pair: dict,
    reference_multiplier: float,
    reaction_time: float,
) -> dict:
    """
    Analyze one paired scenario for one combination of
    sensitivity parameters.
    """

    reference_illumination = (
        DEFAULT_REFERENCE_ILLUMINATION
        * reference_multiplier
    )

    baseline = pair[
        "BL"
    ]

    adulis = pair[
        "AD"
    ]

    baseline_history = baseline[
        "history"
    ]

    adulis_history = adulis[
        "history"
    ]

    baseline_attainment = (
        calculate_reference_attainment(
            baseline_history[
                "illumination_history"
            ],
            reference_illumination,
        )
    )

    adulis_attainment = (
        calculate_reference_attainment(
            adulis_history[
                "illumination_history"
            ],
            reference_illumination,
        )
    )

    baseline_safety = (
        calculate_safety_metrics(
            history=baseline_history,
            reference_illumination=(
                reference_illumination
            ),
            reaction_time=reaction_time,
        )
    )

    adulis_safety = (
        calculate_safety_metrics(
            history=adulis_history,
            reference_illumination=(
                reference_illumination
            ),
            reaction_time=reaction_time,
        )
    )

    return {
        "scenario_id": scenario_id,
        "reference_multiplier": (
            reference_multiplier
        ),
        "reference_illumination": (
            reference_illumination
        ),
        "reaction_time_s": reaction_time,

        "baseline_reference_attainment_percentage": (
            baseline_attainment
        ),
        "adulis_reference_attainment_percentage": (
            adulis_attainment
        ),
        "reference_attainment_difference_pp": (
            adulis_attainment
            - baseline_attainment
        ),

        "baseline_average_safety_margin_m": (
            baseline_safety[
                "average_safety_margin"
            ]
        ),
        "adulis_average_safety_margin_m": (
            adulis_safety[
                "average_safety_margin"
            ]
        ),
        "safety_margin_difference_m": (
            adulis_safety[
                "average_safety_margin"
            ]
            - baseline_safety[
                "average_safety_margin"
            ]
        ),

        "baseline_critical_event_percentage": (
            baseline_safety[
                "critical_event_percentage"
            ]
        ),
        "adulis_critical_event_percentage": (
            adulis_safety[
                "critical_event_percentage"
            ]
        ),
        "critical_event_difference_pp": (
            adulis_safety[
                "critical_event_percentage"
            ]
            - baseline_safety[
                "critical_event_percentage"
            ]
        ),

        "baseline_critical_events": (
            baseline_safety[
                "critical_events"
            ]
        ),
        "adulis_critical_events": (
            adulis_safety[
                "critical_events"
            ]
        ),

        "observations": (
            baseline_safety[
                "observations"
            ]
        ),
    }


# ------------------------------------------------------------
# Complete sensitivity analysis
# ------------------------------------------------------------

def run_sensitivity_analysis(
    pairs: dict[str, dict],
) -> list[dict]:
    """
    Run all sensitivity combinations.
    """

    rows = []

    for reference_multiplier in (
        REFERENCE_MULTIPLIERS
    ):

        for reaction_time in (
            REACTION_TIMES
        ):

            for scenario_id, pair in (
                pairs.items()
            ):

                row = analyze_scenario(
                    scenario_id=(
                        scenario_id
                    ),
                    pair=pair,
                    reference_multiplier=(
                        reference_multiplier
                    ),
                    reaction_time=(
                        reaction_time
                    ),
                )

                rows.append(
                    row
                )

    return rows


# ------------------------------------------------------------
# Aggregate sensitivity results
# ------------------------------------------------------------

def summarize_sensitivity(
    detailed_rows: list[dict],
) -> list[dict]:
    """
    Calculate global mean paired differences for each
    sensitivity-parameter combination.
    """

    summary_rows = []

    for reference_multiplier in (
        REFERENCE_MULTIPLIERS
    ):

        for reaction_time in (
            REACTION_TIMES
        ):

            selected = [
                row
                for row in detailed_rows
                if (
                    row[
                        "reference_multiplier"
                    ]
                    == reference_multiplier
                    and row[
                        "reaction_time_s"
                    ]
                    == reaction_time
                )
            ]

            if not selected:
                continue

            attainment_differences = [
                row[
                    "reference_attainment_difference_pp"
                ]
                for row in selected
            ]

            safety_differences = [
                row[
                    "safety_margin_difference_m"
                ]
                for row in selected
            ]

            critical_differences = [
                row[
                    "critical_event_difference_pp"
                ]
                for row in selected
            ]

            attainment_lower_count = sum(
                1
                for value
                in attainment_differences
                if value < 0.0
            )

            attainment_equal_count = sum(
                1
                for value
                in attainment_differences
                if value == 0.0
            )

            safety_lower_count = sum(
                1
                for value
                in safety_differences
                if value < 0.0
            )

            critical_higher_count = sum(
                1
                for value
                in critical_differences
                if value > 0.0
            )

            critical_equal_count = sum(
                1
                for value
                in critical_differences
                if value == 0.0
            )

            summary_rows.append(
                {
                    "reference_multiplier": (
                        reference_multiplier
                    ),
                    "reference_illumination": (
                        DEFAULT_REFERENCE_ILLUMINATION
                        * reference_multiplier
                    ),
                    "reaction_time_s": (
                        reaction_time
                    ),
                    "number_of_unique_scenarios": (
                        len(selected)
                    ),

                    "mean_reference_attainment_difference_pp": (
                        mean(
                            attainment_differences
                        )
                    ),
                    "attainment_lower_scenarios": (
                        attainment_lower_count
                    ),
                    "attainment_equal_scenarios": (
                        attainment_equal_count
                    ),

                    "mean_safety_margin_difference_m": (
                        mean(
                            safety_differences
                        )
                    ),
                    "safety_margin_lower_scenarios": (
                        safety_lower_count
                    ),

                    "mean_critical_event_difference_pp": (
                        mean(
                            critical_differences
                        )
                    ),
                    "critical_event_higher_scenarios": (
                        critical_higher_count
                    ),
                    "critical_event_equal_scenarios": (
                        critical_equal_count
                    ),
                }
            )

    return summary_rows


# ------------------------------------------------------------
# CSV export
# ------------------------------------------------------------

def export_csv(
    rows: list[dict],
    output_file: Path,
) -> None:
    """
    Export rows to CSV.
    """

    if not rows:
        return

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with output_file.open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as csv_file:

        writer = csv.DictWriter(
            csv_file,
            fieldnames=list(
                rows[0].keys()
            ),
        )

        writer.writeheader()

        writer.writerows(
            rows
        )


# ------------------------------------------------------------
# Console output
# ------------------------------------------------------------

def print_duplicate_information(
    duplicate_map: dict[str, str],
) -> None:
    """
    Print repeated reference configurations excluded
    from global sensitivity analysis.
    """

    print()
    print(
        "Repeated reference configurations:"
    )

    if not duplicate_map:

        print(
            "  None"
        )

        return

    for duplicate, reference in (
        duplicate_map.items()
    ):

        print(
            f"  {duplicate} -> {reference}"
        )


def print_summary(
    summary_rows: list[dict],
) -> None:
    """
    Print compact sensitivity summary.
    """

    print()
    print("=" * 112)
    print(
        "ADULIS SENSITIVITY ANALYSIS"
    )
    print("=" * 112)

    print()
    print(
        "Reference illumination:"
    )

    print(
        f"  Nominal L_ref = "
        f"{DEFAULT_REFERENCE_ILLUMINATION:.12f}"
    )

    print()
    print(
        "Interpretation of differences:"
    )
    print(
        "  Negative illumination difference "
        "= lower attainment with ADULIS"
    )
    print(
        "  Negative safety-margin difference "
        "= lower modeled margin with ADULIS"
    )
    print(
        "  Positive critical-event difference "
        "= more modeled critical events with ADULIS"
    )

    print()
    print("-" * 112)

    header = (
        f"{'Lref':>6}"
        f"{'t_r':>7}"
        f"{'Illum Δ pp':>14}"
        f"{'Illum <':>10}"
        f"{'Safety Δ m':>14}"
        f"{'Safety <':>10}"
        f"{'Critical Δ pp':>16}"
        f"{'Critical >':>12}"
    )

    print(
        header
    )

    print("-" * 112)

    for row in summary_rows:

        print(
            f"{row['reference_multiplier']:>6.2f}"
            f"{row['reaction_time_s']:>7.1f}"
            f"{row['mean_reference_attainment_difference_pp']:>14.4f}"
            f"{row['attainment_lower_scenarios']:>10}"
            f"{row['mean_safety_margin_difference_m']:>14.4f}"
            f"{row['safety_margin_lower_scenarios']:>10}"
            f"{row['mean_critical_event_difference_pp']:>16.4f}"
            f"{row['critical_event_higher_scenarios']:>12}"
        )

    print("-" * 112)


# ------------------------------------------------------------
# Nominal-condition validation
# ------------------------------------------------------------

def validate_nominal_condition(
    summary_rows: list[dict],
) -> None:
    """
    Locate the original analytical condition:

        L_ref multiplier = 1.00
        reaction time = 2.0 s

    and display its results separately.
    """

    nominal_rows = [
        row
        for row in summary_rows
        if (
            row[
                "reference_multiplier"
            ]
            == 1.00
            and row[
                "reaction_time_s"
            ]
            == 2.0
        )
    ]

    if len(nominal_rows) != 1:

        raise ValueError(
            "The nominal sensitivity condition "
            "could not be uniquely identified."
        )

    nominal = nominal_rows[
        0
    ]

    print()
    print("=" * 72)
    print(
        "NOMINAL ANALYTICAL CONDITION"
    )
    print("=" * 72)

    print(
        "L_ref multiplier: "
        f"{nominal['reference_multiplier']:.2f}"
    )

    print(
        "Reaction time: "
        f"{nominal['reaction_time_s']:.1f} s"
    )

    print(
        "Unique scenarios: "
        f"{nominal['number_of_unique_scenarios']}"
    )

    print()

    print(
        "Mean illumination reference-attainment "
        "difference:"
    )
    print(
        f"  "
        f"{nominal['mean_reference_attainment_difference_pp']:.4f} pp"
    )

    print(
        "Mean modeled safety-margin difference:"
    )
    print(
        f"  "
        f"{nominal['mean_safety_margin_difference_m']:.4f} m"
    )

    print(
        "Mean modeled critical-event difference:"
    )
    print(
        f"  "
        f"{nominal['mean_critical_event_difference_pp']:.4f} pp"
    )


# ------------------------------------------------------------
# Robustness interpretation
# ------------------------------------------------------------

def print_robustness_assessment(
    summary_rows: list[dict],
) -> None:
    """
    Print a descriptive robustness assessment.

    This is not a statistical hypothesis test.
    """

    all_attainment_non_positive = all(
        row[
            "mean_reference_attainment_difference_pp"
        ] <= 0.0
        for row in summary_rows
    )

    all_safety_negative = all(
        row[
            "mean_safety_margin_difference_m"
        ] < 0.0
        for row in summary_rows
    )

    all_critical_non_negative = all(
        row[
            "mean_critical_event_difference_pp"
        ] >= 0.0
        for row in summary_rows
    )

    print()
    print("=" * 72)
    print(
        "DESCRIPTIVE ROBUSTNESS ASSESSMENT"
    )
    print("=" * 72)

    print(
        "Illumination direction preserved: "
        f"{'YES' if all_attainment_non_positive else 'NO'}"
    )

    print(
        "Safety-margin direction preserved: "
        f"{'YES' if all_safety_negative else 'NO'}"
    )

    print(
        "Critical-event direction preserved: "
        f"{'YES' if all_critical_non_negative else 'NO'}"
    )

    print()
    print(
        "Note: this assessment only evaluates whether "
        "the direction of the mean paired differences "
        "is preserved across the selected sensitivity "
        "conditions."
    )


# ------------------------------------------------------------
# Main
# ------------------------------------------------------------

def main() -> None:
    """
    Run the complete sensitivity analysis.
    """

    print()
    print("=" * 72)
    print(
        "ADULIS POST-HOC SENSITIVITY ANALYSIS"
    )
    print("=" * 72)

    print()
    print(
        "Loading stored experiment results..."
    )

    campaign = load_campaign()

    print(
        f"Experiment results loaded: "
        f"{len(campaign)}"
    )

    pairs = build_scenario_pairs(
        campaign
    )

    print(
        f"Paired scenarios found: "
        f"{len(pairs)}"
    )

    (
        unique_pairs,
        duplicate_map,
    ) = select_unique_scenarios(
        pairs
    )

    print(
        f"Unique configurations retained: "
        f"{len(unique_pairs)}"
    )

    print_duplicate_information(
        duplicate_map
    )

    print()
    print(
        "Running sensitivity combinations..."
    )

    detailed_rows = (
        run_sensitivity_analysis(
            unique_pairs
        )
    )

    summary_rows = (
        summarize_sensitivity(
            detailed_rows
        )
    )

    export_csv(
        detailed_rows,
        DETAILED_OUTPUT_FILE,
    )

    export_csv(
        summary_rows,
        SUMMARY_OUTPUT_FILE,
    )

    print_summary(
        summary_rows
    )

    validate_nominal_condition(
        summary_rows
    )

    print_robustness_assessment(
        summary_rows
    )

    print()
    print("=" * 72)
    print(
        "SENSITIVITY ANALYSIS COMPLETED"
    )
    print("=" * 72)

    print()
    print(
        "Detailed results:"
    )
    print(
        f"  {DETAILED_OUTPUT_FILE}"
    )

    print(
        "Summary results:"
    )
    print(
        f"  {SUMMARY_OUTPUT_FILE}"
    )

    print()


if __name__ == "__main__":
    main()