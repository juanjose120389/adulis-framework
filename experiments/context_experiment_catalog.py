# -*- coding: utf-8 -*-
"""
Experimental catalog for the Context-Aware ADULIS study.

This catalog is independent from the main E01-E40
experimental campaign.

It evaluates environmental-context adaptation using:

    Baseline
    ADULIS-Proximity
    ADULIS-Context gamma = 20 m
    ADULIS-Context gamma = 40 m
    ADULIS-Context gamma = 60 m

under six environmental visibility conditions.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ContextScenarioDefinition:
    """
    Environmental scenario used in the context-aware study.
    """

    scenario_id: str

    number_of_users: int
    user_speed: float
    movement_profile_type: str

    street_length: float
    street_width: float

    number_of_streetlights: int
    streetlight_spacing: float
    streetlight_height: float

    time_step: float
    duration: float
    user_initial_margin: float

    environment_name: str
    environment_visibility_factor: float


@dataclass(frozen=True)
class ContextStrategyDefinition:
    """
    Lighting-control strategy used in the study.
    """

    strategy_id: str
    controller_type: str
    gamma: float | None = None


@dataclass(frozen=True)
class ContextRunDefinition:
    """
    Complete definition of one experimental run.
    """

    experiment_id: str
    scenario: ContextScenarioDefinition
    strategy: ContextStrategyDefinition


class ContextExperimentCatalog:
    """
    Catalog for the URBILITY Context-Aware ADULIS study.
    """

    def __init__(self):

        self._scenarios = {
            "C01": ContextScenarioDefinition(
                scenario_id="C01",
                number_of_users=2,
                user_speed=1.40,
                movement_profile_type="constant",
                street_length=600.0,
                street_width=7.0,
                number_of_streetlights=20,
                streetlight_spacing=30.0,
                streetlight_height=8.0,
                time_step=1.0,
                duration=60.0,
                user_initial_margin=30.0,
                environment_name="Normal",
                environment_visibility_factor=1.00,
            ),

            "C02": ContextScenarioDefinition(
                scenario_id="C02",
                number_of_users=2,
                user_speed=1.40,
                movement_profile_type="constant",
                street_length=600.0,
                street_width=7.0,
                number_of_streetlights=20,
                streetlight_spacing=30.0,
                streetlight_height=8.0,
                time_step=1.0,
                duration=60.0,
                user_initial_margin=30.0,
                environment_name="Slightly degraded",
                environment_visibility_factor=0.90,
            ),

            "C03": ContextScenarioDefinition(
                scenario_id="C03",
                number_of_users=2,
                user_speed=1.40,
                movement_profile_type="constant",
                street_length=600.0,
                street_width=7.0,
                number_of_streetlights=20,
                streetlight_spacing=30.0,
                streetlight_height=8.0,
                time_step=1.0,
                duration=60.0,
                user_initial_margin=30.0,
                environment_name="Mildly degraded",
                environment_visibility_factor=0.80,
            ),

            "C04": ContextScenarioDefinition(
                scenario_id="C04",
                number_of_users=2,
                user_speed=1.40,
                movement_profile_type="constant",
                street_length=600.0,
                street_width=7.0,
                number_of_streetlights=20,
                streetlight_spacing=30.0,
                streetlight_height=8.0,
                time_step=1.0,
                duration=60.0,
                user_initial_margin=30.0,
                environment_name="Moderately degraded",
                environment_visibility_factor=0.70,
            ),

            "C05": ContextScenarioDefinition(
                scenario_id="C05",
                number_of_users=2,
                user_speed=1.40,
                movement_profile_type="constant",
                street_length=600.0,
                street_width=7.0,
                number_of_streetlights=20,
                streetlight_spacing=30.0,
                streetlight_height=8.0,
                time_step=1.0,
                duration=60.0,
                user_initial_margin=30.0,
                environment_name="Highly degraded",
                environment_visibility_factor=0.60,
            ),

            "C06": ContextScenarioDefinition(
                scenario_id="C06",
                number_of_users=2,
                user_speed=1.40,
                movement_profile_type="constant",
                street_length=600.0,
                street_width=7.0,
                number_of_streetlights=20,
                streetlight_spacing=30.0,
                streetlight_height=8.0,
                time_step=1.0,
                duration=60.0,
                user_initial_margin=30.0,
                environment_name="Severely degraded",
                environment_visibility_factor=0.55,
            ),
        }

        self._strategies = {
            "BL": ContextStrategyDefinition(
                strategy_id="BL",
                controller_type="baseline",
            ),

            "AD": ContextStrategyDefinition(
                strategy_id="AD",
                controller_type="adulis",
            ),

            "CTX20": ContextStrategyDefinition(
                strategy_id="CTX20",
                controller_type="context",
                gamma=20.0,
            ),

            "CTX40": ContextStrategyDefinition(
                strategy_id="CTX40",
                controller_type="context",
                gamma=40.0,
            ),

            "CTX60": ContextStrategyDefinition(
                strategy_id="CTX60",
                controller_type="context",
                gamma=60.0,
            ),
        }

    @property
    def number_of_scenarios(self) -> int:
        return len(self._scenarios)

    @property
    def number_of_strategies(self) -> int:
        return len(self._strategies)

    @property
    def number_of_runs(self) -> int:
        return (
            self.number_of_scenarios
            * self.number_of_strategies
        )

    def scenario_ids(self):
        return list(self._scenarios.keys())

    def strategy_ids(self):
        return list(self._strategies.keys())

    def get_scenario(
        self,
        scenario_id: str,
    ) -> ContextScenarioDefinition:

        return self._scenarios[scenario_id]

    def get_strategy(
        self,
        strategy_id: str,
    ) -> ContextStrategyDefinition:

        return self._strategies[strategy_id]

    def get_all_scenarios(self):
        return list(self._scenarios.values())

    def get_all_strategies(self):
        return list(self._strategies.values())

    def get_all_runs(self):
        """
        Generate the complete 6 x 5 experimental design.
        """

        runs = []

        for scenario in self.get_all_scenarios():

            for strategy in self.get_all_strategies():

                experiment_id = (
                    f"{scenario.scenario_id}-"
                    f"{strategy.strategy_id}"
                )

                runs.append(
                    ContextRunDefinition(
                        experiment_id=experiment_id,
                        scenario=scenario,
                        strategy=strategy,
                    )
                )

        return runs

    def validate(self):
        """
        Validate the experimental design.
        """

        assert self.number_of_scenarios == 6
        assert self.number_of_strategies == 5
        assert self.number_of_runs == 30

        expected_factors = [
            1.00,
            0.90,
            0.80,
            0.70,
            0.60,
            0.55,
        ]

        actual_factors = [
            scenario.environment_visibility_factor
            for scenario in self.get_all_scenarios()
        ]

        assert actual_factors == expected_factors

        for scenario in self.get_all_scenarios():

            assert scenario.number_of_users == 2
            assert scenario.user_speed == 1.40
            assert scenario.movement_profile_type == "constant"

            assert scenario.street_length == 600.0
            assert scenario.street_width == 7.0

            assert scenario.number_of_streetlights == 20
            assert scenario.streetlight_spacing == 30.0
            assert scenario.streetlight_height == 8.0

            assert scenario.time_step == 1.0
            assert scenario.duration == 60.0
            assert scenario.user_initial_margin == 30.0

            assert (
                0.0
                < scenario.environment_visibility_factor
                <= 1.0
            )

        assert self.get_strategy("BL").gamma is None
        assert self.get_strategy("AD").gamma is None

        assert self.get_strategy("CTX20").gamma == 20.0
        assert self.get_strategy("CTX40").gamma == 40.0
        assert self.get_strategy("CTX60").gamma == 60.0

        experiment_ids = [
            run.experiment_id
            for run in self.get_all_runs()
        ]

        assert len(experiment_ids) == len(
            set(experiment_ids)
        )

        return True