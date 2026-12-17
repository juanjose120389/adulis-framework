# -*- coding: utf-8 -*-
"""
Created on Thu Aug 27 08:28:51 2026

@author: Administrador
"""

def calculate_trajectory_metrics(
    user_states,
) -> dict[str, float]:
    """
    Calculate basic trajectory metrics
    for the first user.
    """

    if not user_states:
        return {
            "initial_position": 0.0,
            "final_position": 0.0,
            "distance_travelled": 0.0,
            "average_speed": 0.0,
        }

    first_state = user_states[0][0]
    last_state = user_states[-1][0]

    positions = [
        state[0].speed
        for state in user_states
    ]

    initial_position = first_state.position
    final_position = last_state.position

    distance_travelled = (
        final_position - initial_position
    )

    average_speed = sum(positions) / len(positions)

    return {
        "initial_position": initial_position,
        "final_position": final_position,
        "distance_travelled": distance_travelled,
        "average_speed": average_speed,
    }