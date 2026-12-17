# -*- coding: utf-8 -*-
"""
Trajectory-stress scenario catalogue for the ADULIS ROC study.

These scenarios are intentionally kept separate from the original
E01-E40 doctoral campaign. They stress the constant-velocity
assumption of the frozen P1 predictor using:

- direction reversals,
- stop/restart events,
- opposing approaches.

Temporal convention
-------------------
A state x(t) is observed first. A perturbation scheduled at t is then
applied to the movement interval [t, t + dt). Therefore, a predictor
decision made at the perturbation timestamp still uses the velocity
inferred from x(t - dt) and x(t).

All distances are in metres, times in seconds, and velocities in m/s.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class UserSpec:
    user_id: str
    initial_position: float
    initial_velocity: float


@dataclass(frozen=True)
class EventSpec:
    event_id: str
    event_type: str
    user_id: str
    time: float
    new_velocity: float


@dataclass(frozen=True)
class StressScenario:
    scenario_id: str
    description: str
    users: tuple
    events: tuple


DURATION_S = 60.0
TIME_STEP_S = 1.0
PREDICTION_HORIZON_S = 10.0
ROC_THRESHOLD = 0.5232
SERVICE_RADIUS_M = 45.0

STREET_LENGTH_M = 600.0
NUMBER_OF_STREETLIGHTS = 20
STREETLIGHT_SPACING_M = 30.0
STREETLIGHT_HEIGHT_M = 8.0
ENVIRONMENT_VISIBILITY_FACTOR = 1.0


STRESS_SCENARIOS = {
    "T01": StressScenario(
        scenario_id="T01",
        description="Single user, reversal at t=25 s.",
        users=(
            UserSpec("U1", 195.0, 1.4),
        ),
        events=(
            EventSpec(
                "T01_REV",
                "reverse",
                "U1",
                25.0,
                -1.4,
            ),
        ),
    ),
    "T02": StressScenario(
        scenario_id="T02",
        description="Single user, early reversal at t=15 s.",
        users=(
            UserSpec("U1", 195.0, 1.4),
        ),
        events=(
            EventSpec(
                "T02_REV",
                "reverse",
                "U1",
                15.0,
                -1.4,
            ),
        ),
    ),
    "T03": StressScenario(
        scenario_id="T03",
        description="Single high-speed user, reversal at t=25 s.",
        users=(
            UserSpec("U1", 195.0, 2.0),
        ),
        events=(
            EventSpec(
                "T03_REV",
                "reverse",
                "U1",
                25.0,
                -2.0,
            ),
        ),
    ),
    "T04": StressScenario(
        scenario_id="T04",
        description="Two users moving in the same direction; U2 reverses.",
        users=(
            UserSpec("U1", 165.0, 1.4),
            UserSpec("U2", 345.0, 1.4),
        ),
        events=(
            EventSpec(
                "T04_U2_REV",
                "reverse",
                "U2",
                25.0,
                -1.4,
            ),
        ),
    ),
    "T05": StressScenario(
        scenario_id="T05",
        description="Single user, 5 s stop followed by same-speed restart.",
        users=(
            UserSpec("U1", 195.0, 1.4),
        ),
        events=(
            EventSpec(
                "T05_STOP",
                "stop",
                "U1",
                20.0,
                0.0,
            ),
            EventSpec(
                "T05_RESTART",
                "restart",
                "U1",
                25.0,
                1.4,
            ),
        ),
    ),
    "T06": StressScenario(
        scenario_id="T06",
        description="Single user, 10 s stop followed by same-speed restart.",
        users=(
            UserSpec("U1", 195.0, 1.4),
        ),
        events=(
            EventSpec(
                "T06_STOP",
                "stop",
                "U1",
                20.0,
                0.0,
            ),
            EventSpec(
                "T06_RESTART",
                "restart",
                "U1",
                30.0,
                1.4,
            ),
        ),
    ),
    "T07": StressScenario(
        scenario_id="T07",
        description="Single user, stop followed by faster restart.",
        users=(
            UserSpec("U1", 195.0, 1.4),
        ),
        events=(
            EventSpec(
                "T07_STOP",
                "stop",
                "U1",
                20.0,
                0.0,
            ),
            EventSpec(
                "T07_RESTART",
                "restart",
                "U1",
                25.0,
                2.0,
            ),
        ),
    ),
    "T08": StressScenario(
        scenario_id="T08",
        description="Two same-direction users; U2 stops for 10 s.",
        users=(
            UserSpec("U1", 165.0, 1.4),
            UserSpec("U2", 345.0, 1.4),
        ),
        events=(
            EventSpec(
                "T08_U2_STOP",
                "stop",
                "U2",
                20.0,
                0.0,
            ),
            EventSpec(
                "T08_U2_RESTART",
                "restart",
                "U2",
                30.0,
                1.4,
            ),
        ),
    ),
    "T09": StressScenario(
        scenario_id="T09",
        description="Two users approaching from opposite directions.",
        users=(
            UserSpec("U1", 195.0, 1.4),
            UserSpec("U2", 405.0, -1.4),
        ),
        events=(),
    ),
    "T10": StressScenario(
        scenario_id="T10",
        description="Opposing approach with unequal speeds.",
        users=(
            UserSpec("U1", 195.0, 1.4),
            UserSpec("U2", 405.0, -2.0),
        ),
        events=(),
    ),
    "T11": StressScenario(
        scenario_id="T11",
        description="Opposing approach; U2 stops for 5 s and restarts.",
        users=(
            UserSpec("U1", 195.0, 1.4),
            UserSpec("U2", 405.0, -1.4),
        ),
        events=(
            EventSpec(
                "T11_U2_STOP",
                "stop",
                "U2",
                20.0,
                0.0,
            ),
            EventSpec(
                "T11_U2_RESTART",
                "restart",
                "U2",
                25.0,
                -1.4,
            ),
        ),
    ),
    "T12": StressScenario(
        scenario_id="T12",
        description="Opposing approach; U2 reverses away at t=25 s.",
        users=(
            UserSpec("U1", 195.0, 1.4),
            UserSpec("U2", 405.0, -1.4),
        ),
        events=(
            EventSpec(
                "T12_U2_REV",
                "reverse",
                "U2",
                25.0,
                1.4,
            ),
        ),
    ),
}


def get_stress_scenario(
    scenario_id,
):
    try:
        return STRESS_SCENARIOS[
            scenario_id
        ]
    except KeyError:
        raise ValueError(
            f"Unknown trajectory-stress scenario: {scenario_id}"
        )


def iter_stress_scenarios():
    for scenario_id in sorted(
        STRESS_SCENARIOS
    ):
        yield STRESS_SCENARIOS[
            scenario_id
        ]


def validate_catalog():
    expected_ids = {
        f"T{number:02d}"
        for number in range(
            1,
            13,
        )
    }

    if set(
        STRESS_SCENARIOS
    ) != expected_ids:
        raise ValueError(
            "Stress catalogue must contain exactly T01-T12."
        )

    valid_event_types = {
        "reverse",
        "stop",
        "restart",
    }

    for scenario in iter_stress_scenarios():
        user_ids = {
            user.user_id
            for user in scenario.users
        }

        if len(
            user_ids
        ) != len(
            scenario.users
        ):
            raise ValueError(
                f"{scenario.scenario_id}: duplicated user id."
            )

        event_ids = set()

        for event in scenario.events:
            if event.event_id in event_ids:
                raise ValueError(
                    f"{scenario.scenario_id}: duplicated event id."
                )

            event_ids.add(
                event.event_id
            )

            if event.event_type not in valid_event_types:
                raise ValueError(
                    f"{scenario.scenario_id}: unsupported event type."
                )

            if event.user_id not in user_ids:
                raise ValueError(
                    f"{scenario.scenario_id}: event refers to unknown user."
                )

            if not (
                0.0
                <= event.time
                <= DURATION_S
            ):
                raise ValueError(
                    f"{scenario.scenario_id}: event outside simulation."
                )

        ordered_times = [
            event.time
            for event in scenario.events
        ]

        if ordered_times != sorted(
            ordered_times
        ):
            raise ValueError(
                f"{scenario.scenario_id}: events must be time ordered."
            )

    return True


validate_catalog()
