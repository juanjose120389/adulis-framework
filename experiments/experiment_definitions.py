# -*- coding: utf-8 -*-
"""
Experimental definitions for the ADULIS thesis campaign.
"""

from experiments.experiment_config import ExperimentConfig


# ---------------------------------------------------------
# Base configuration
# ---------------------------------------------------------

BASE_CONFIG = {
    "street_length": 600.0,
    "street_width": 7.0,

    "number_of_streetlights": 20,
    "streetlight_spacing": 30.0,
    "streetlight_height": 8.0,

    "number_of_users": 2,
    "user_speed": 1.4,

    "time_step": 1.0,
    "duration": 60.0,

    "user_initial_margin": 30.0,

    "movement_profile_type": "constant",

    "environment_name": "normal",
    "environment_visibility_factor": 1.0,
}


# ---------------------------------------------------------
# Experiment catalogue
# ---------------------------------------------------------

EXPERIMENT_CATALOG = {

    "E01": {
        "name": "Single-user baseline validation",
        "description": (
            "Single user moving at constant speed "
            "under normal environmental conditions."
        ),
        "parameters": {
            "number_of_users": 1,
        },
    },

    "E02": {
        "name": "Two-user separated scenario",
        "description": (
            "Two users moving at constant speed "
            "with spatial separation."
        ),
        "parameters": {
            "number_of_users": 2,
        },
    },

    "E03": {
        "name": "Baseline constant-speed reference scenario",
        "description": (
            "Two users moving at constant speed "
            "on a 600 m street under normal conditions."
        ),
        "parameters": {
            "number_of_users": 2,
            "user_speed": 1.4,
        },
    },

    "E04": {
        "name": "Three-user scenario",
        "description": (
            "Three users moving at constant speed."
        ),
        "parameters": {
            "number_of_users": 3,
        },
    },

    "E05": {
        "name": "Five-user scenario",
        "description": (
            "Five users moving at constant speed."
        ),
        "parameters": {
            "number_of_users": 5,
        },
    },

    "E06": {
        "name": "Slow-user scenario",
        "description": (
            "Single user moving at low constant speed."
        ),
        "parameters": {
            "number_of_users": 1,
            "user_speed": 0.8,
        },
    },

    "E07": {
        "name": "Medium-speed scenario",
        "description": (
            "Single user moving at reference constant speed."
        ),
        "parameters": {
            "number_of_users": 1,
            "user_speed": 1.4,
        },
    },

    "E08": {
        "name": "Fast-user scenario",
        "description": (
            "Single user moving at high constant speed."
        ),
        "parameters": {
            "number_of_users": 1,
            "user_speed": 2.0,
        },
    },

    "E09": {
        "name": "Two slow users",
        "description": (
            "Two users moving at low constant speed."
        ),
        "parameters": {
            "number_of_users": 2,
            "user_speed": 0.8,
        },
    },

    "E10": {
        "name": "Two fast users",
        "description": (
            "Two users moving at high constant speed."
        ),
        "parameters": {
            "number_of_users": 2,
            "user_speed": 2.0,
        },
    },

    "E11": {
        "name": "Low variability movement",
        "description": (
            "Single user with variable movement."
        ),
        "parameters": {
            "number_of_users": 1,
            "movement_profile_type": "variable",
        },
    },

    "E12": {
        "name": "Medium variability movement",
        "description": (
            "Single user with variable movement."
        ),
        "parameters": {
            "number_of_users": 1,
            "movement_profile_type": "variable",
        },
    },

    "E13": {
        "name": "High variability movement",
        "description": (
            "Single user with highly variable movement."
        ),
        "parameters": {
            "number_of_users": 1,
            "movement_profile_type": "variable",
        },
    },

    "E14": {
        "name": "Two variable-speed users",
        "description": (
            "Two users with variable movement."
        ),
        "parameters": {
            "number_of_users": 2,
            "movement_profile_type": "variable",
        },
    },

    "E15": {
        "name": "Users with different movement profiles",
        "description": (
            "Two users with variable movement."
        ),
        "parameters": {
            "number_of_users": 2,
            "movement_profile_type": "variable",
        },
    },

    "E16": {
        "name": "High movement variability demand",
        "description": (
            "Three users with variable movement."
        ),
        "parameters": {
            "number_of_users": 3,
            "movement_profile_type": "variable",
        },
    },

    "E17": {
        "name": "Large streetlight spacing",
        "description": (
            "Street with increased streetlight spacing."
        ),
        "parameters": {
            "streetlight_spacing": 40.0,
        },
    },

    "E18": {
        "name": "Small streetlight spacing",
        "description": (
            "Street with reduced streetlight spacing."
        ),
        "parameters": {
            "streetlight_spacing": 20.0,
        },
    },

    "E19": {
        "name": "Reduced number of streetlights",
        "description": (
            "Street with fewer streetlights."
        ),
        "parameters": {
            "number_of_streetlights": 10,
        },
    },

    "E20": {
        "name": "Increased number of streetlights",
        "description": (
            "Street with more streetlights."
        ),
        "parameters": {
            "number_of_streetlights": 30,
        },
    },

    "E21": {
        "name": "Dense streetlight configuration",
        "description": (
            "Street with a dense streetlight configuration."
        ),
        "parameters": {
            "number_of_streetlights": 40,
            "streetlight_spacing": 15.0,
        },
    },

    "E22": {
        "name": "Local information scenario",
        "description": (
            "Scenario intended for local distributed "
            "information analysis."
        ),
        "parameters": {},
    },

    "E23": {
        "name": "Two-neighbor information scenario",
        "description": (
            "Scenario with information exchange "
            "between neighboring streetlights."
        ),
        "parameters": {},
    },

    "E24": {
        "name": "Three-neighbor information scenario",
        "description": (
            "Scenario with three-neighbor information exchange."
        ),
        "parameters": {},
    },

    "E25": {
        "name": "Five-neighbor information scenario",
        "description": (
            "Scenario with five-neighbor information exchange."
        ),
        "parameters": {},
    },

    "E26": {
        "name": "Extended information scenario",
        "description": (
            "Scenario with extended distributed information."
        ),
        "parameters": {},
    },

    "E27": {
        "name": "Reduced visibility",
        "description": (
            "Two users under reduced visibility."
        ),
        "parameters": {
            "environment_name": "low_visibility",
            "environment_visibility_factor": 0.70,
        },
    },

    "E28": {
        "name": "Very low visibility",
        "description": (
            "Two users under strongly reduced visibility."
        ),
        "parameters": {
            "environment_name": "very_low_visibility",
            "environment_visibility_factor": 0.40,
        },
    },

    "E29": {
        "name": "Slow users with reduced visibility",
        "description": (
            "Two slow users under reduced visibility."
        ),
        "parameters": {
            "number_of_users": 2,
            "user_speed": 0.8,
            "environment_name": "low_visibility",
            "environment_visibility_factor": 0.70,
        },
    },

    "E30": {
        "name": "Fast users with reduced visibility",
        "description": (
            "Two fast users under reduced visibility."
        ),
        "parameters": {
            "number_of_users": 2,
            "user_speed": 2.0,
            "environment_name": "low_visibility",
            "environment_visibility_factor": 0.70,
        },
    },

    "E31": {
        "name": "Variable movement with reduced visibility",
        "description": (
            "Two users with variable movement "
            "under reduced visibility."
        ),
        "parameters": {
            "number_of_users": 2,
            "movement_profile_type": "variable",
            "environment_name": "low_visibility",
            "environment_visibility_factor": 0.70,
        },
    },

    "E32": {
        "name": "High demand with variable movement",
        "description": (
            "Five users with variable movement."
        ),
        "parameters": {
            "number_of_users": 5,
            "movement_profile_type": "variable",
        },
    },

    "E33": {
        "name": "High demand and high speed",
        "description": (
            "Five users moving at high constant speed."
        ),
        "parameters": {
            "number_of_users": 5,
            "user_speed": 2.0,
        },
    },

    "E34": {
        "name": "High demand with reduced visibility",
        "description": (
            "Five users under reduced visibility."
        ),
        "parameters": {
            "number_of_users": 5,
            "environment_name": "low_visibility",
            "environment_visibility_factor": 0.70,
        },
    },

    "E35": {
        "name": "High demand, variable movement and reduced visibility",
        "description": (
            "Five variable-speed users under reduced visibility."
        ),
        "parameters": {
            "number_of_users": 5,
            "movement_profile_type": "variable",
            "environment_name": "low_visibility",
            "environment_visibility_factor": 0.70,
        },
    },

    "E36": {
        "name": "Distributed control isolated user",
        "description": (
            "Single variable-speed user for distributed "
            "control analysis."
        ),
        "parameters": {
            "number_of_users": 1,
            "movement_profile_type": "variable",
        },
    },

    "E37": {
        "name": "Distributed control simultaneous users",
        "description": (
            "Three variable-speed users for distributed "
            "control analysis."
        ),
        "parameters": {
            "number_of_users": 3,
            "movement_profile_type": "variable",
        },
    },

    "E38": {
        "name": "Distributed control high demand",
        "description": (
            "Five variable-speed users for distributed "
            "control analysis."
        ),
        "parameters": {
            "number_of_users": 5,
            "movement_profile_type": "variable",
        },
    },

    "E39": {
        "name": "Distributed control demanding environment",
        "description": (
            "Five variable-speed users under reduced visibility."
        ),
        "parameters": {
            "number_of_users": 5,
            "movement_profile_type": "variable",
            "environment_name": "low_visibility",
            "environment_visibility_factor": 0.70,
        },
    },

    "E40": {
        "name": "Extreme combined scenario",
        "description": (
            "Five variable-speed users under very low visibility."
        ),
        "parameters": {
            "number_of_users": 5,
            "movement_profile_type": "variable",
            "environment_name": "very_low_visibility",
            "environment_visibility_factor": 0.40,
        },
    },
}


# ---------------------------------------------------------
# Configuration builder
# ---------------------------------------------------------

def get_experiment_config(
    experiment_id: str,
) -> ExperimentConfig:
    """
    Build an ExperimentConfig from the experiment catalogue.
    """

    if experiment_id not in EXPERIMENT_CATALOG:
        raise ValueError(
            f"Unknown experiment ID: {experiment_id}"
        )

    parameters = BASE_CONFIG.copy()

    parameters.update(
        EXPERIMENT_CATALOG[
            experiment_id
        ]["parameters"]
    )

    return ExperimentConfig(
        **parameters
    )


# ---------------------------------------------------------
# Complete experiment definition
# ---------------------------------------------------------

def get_experiment_definition(
    experiment_id: str,
) -> dict:
    """
    Return the complete definition of an experiment.
    """

    if experiment_id not in EXPERIMENT_CATALOG:
        raise ValueError(
            f"Unknown experiment ID: {experiment_id}"
        )

    definition = EXPERIMENT_CATALOG[
        experiment_id
    ]

    return {
        "experiment_id": experiment_id,
        "name": definition["name"],
        "description": definition["description"],
        "config": get_experiment_config(
            experiment_id
        ),
    }


# ---------------------------------------------------------
# Available experiments
# ---------------------------------------------------------

def get_available_experiment_ids() -> list[str]:
    """
    Return all experiment IDs in the campaign.
    """

    return list(
        EXPERIMENT_CATALOG.keys()
    )