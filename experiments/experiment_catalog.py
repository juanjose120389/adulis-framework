# -*- coding: utf-8 -*-
"""
ADULIS experimental scenario catalog.

Defines the 40 experimental scenarios used in the thesis.
The catalog only defines experimental configurations.
Execution is handled by ExperimentCampaign.
"""

from dataclasses import dataclass


@dataclass(slots=True)
class ScenarioDefinition:
    """
    Definition of one experimental scenario.

    The scenario describes the independent experimental
    conditions. The control strategy is not included here,
    because every scenario is executed using:

        1. Baseline
        2. ADULIS
    """

    scenario_id: str
    name: str
    description: str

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


class ExperimentCatalog:
    """
    Catalog containing the 40 ADULIS experimental scenarios.
    """

    def __init__(self):
        self.scenarios = self._build_catalog()

    # --------------------------------------------------
    # Build catalog
    # --------------------------------------------------

    @staticmethod
    def _build_catalog() -> list[ScenarioDefinition]:
        """
        Build the complete 40-scenario catalog.

        The design is organized into five experimental
        groups with eight scenarios each.
        """

        scenarios = []

        # ==================================================
        # GROUP 1
        # Baseline movement conditions
        # ==================================================

        scenarios.extend(
            [
                ScenarioDefinition(
                    scenario_id="E01",
                    name="Single user constant speed",
                    description=(
                        "One user moving at constant speed "
                        "on the reference street."
                    ),
                    number_of_users=1,
                    user_speed=1.4,
                    movement_profile_type="constant",
                    street_length=600.0,
                    street_width=7.0,
                    number_of_streetlights=20,
                    streetlight_spacing=30.0,
                    streetlight_height=8.0,
                    time_step=1.0,
                    duration=60.0,
                    user_initial_margin=30.0,
                    environment_name="normal",
                    environment_visibility_factor=1.0,
                ),

                ScenarioDefinition(
                    scenario_id="E02",
                    name="Two users moderately low constant speed",
                    description=(
                        "Two users moving at a moderately low "
                        "constant speed on the reference street."
                    ),
                    number_of_users=2,
                    user_speed=1.1,
                    movement_profile_type="constant",
                    street_length=600.0,
                    street_width=7.0,
                    number_of_streetlights=20,
                    streetlight_spacing=30.0,
                    streetlight_height=8.0,
                    time_step=1.0,
                    duration=60.0,
                    user_initial_margin=30.0,
                    environment_name="normal",
                    environment_visibility_factor=1.0,
                ),

                ScenarioDefinition(
                    scenario_id="E03",
                    name="Baseline constant-speed scenario",
                    description=(
                        "Two users moving at constant speed "
                        "on the reference street."
                    ),
                    number_of_users=2,
                    user_speed=1.4,
                    movement_profile_type="constant",
                    street_length=600.0,
                    street_width=7.0,
                    number_of_streetlights=20,
                    streetlight_spacing=30.0,
                    streetlight_height=8.0,
                    time_step=1.0,
                    duration=60.0,
                    user_initial_margin=30.0,
                    environment_name="normal",
                    environment_visibility_factor=1.0,
                ),

                ScenarioDefinition(
                    scenario_id="E04",
                    name="Two users higher constant speed",
                    description=(
                        "Two users moving at a higher constant "
                        "speed on the reference street."
                    ),
                    number_of_users=2,
                    user_speed=2.0,
                    movement_profile_type="constant",
                    street_length=600.0,
                    street_width=7.0,
                    number_of_streetlights=20,
                    streetlight_spacing=30.0,
                    streetlight_height=8.0,
                    time_step=1.0,
                    duration=60.0,
                    user_initial_margin=30.0,
                    environment_name="normal",
                    environment_visibility_factor=1.0,
                ),

                ScenarioDefinition(
                    scenario_id="E05",
                    name="Two users lower constant speed",
                    description=(
                        "Two users moving at a lower constant "
                        "speed on the reference street."
                    ),
                    number_of_users=2,
                    user_speed=0.8,
                    movement_profile_type="constant",
                    street_length=600.0,
                    street_width=7.0,
                    number_of_streetlights=20,
                    streetlight_spacing=30.0,
                    streetlight_height=8.0,
                    time_step=1.0,
                    duration=60.0,
                    user_initial_margin=30.0,
                    environment_name="normal",
                    environment_visibility_factor=1.0,
                ),

                ScenarioDefinition(
                    scenario_id="E06",
                    name="Three users constant speed",
                    description=(
                        "Three users moving at constant speed "
                        "on the reference street."
                    ),
                    number_of_users=3,
                    user_speed=1.4,
                    movement_profile_type="constant",
                    street_length=600.0,
                    street_width=7.0,
                    number_of_streetlights=20,
                    streetlight_spacing=30.0,
                    streetlight_height=8.0,
                    time_step=1.0,
                    duration=60.0,
                    user_initial_margin=30.0,
                    environment_name="normal",
                    environment_visibility_factor=1.0,
                ),

                ScenarioDefinition(
                    scenario_id="E07",
                    name="Four users constant speed",
                    description=(
                        "Four users moving at constant speed "
                        "on the reference street."
                    ),
                    number_of_users=4,
                    user_speed=1.4,
                    movement_profile_type="constant",
                    street_length=600.0,
                    street_width=7.0,
                    number_of_streetlights=20,
                    streetlight_spacing=30.0,
                    streetlight_height=8.0,
                    time_step=1.0,
                    duration=60.0,
                    user_initial_margin=30.0,
                    environment_name="normal",
                    environment_visibility_factor=1.0,
                ),

                ScenarioDefinition(
                    scenario_id="E08",
                    name="Five users constant speed",
                    description=(
                        "Five users moving at constant speed "
                        "on the reference street."
                    ),
                    number_of_users=5,
                    user_speed=1.4,
                    movement_profile_type="constant",
                    street_length=600.0,
                    street_width=7.0,
                    number_of_streetlights=20,
                    streetlight_spacing=30.0,
                    streetlight_height=8.0,
                    time_step=1.0,
                    duration=60.0,
                    user_initial_margin=30.0,
                    environment_name="normal",
                    environment_visibility_factor=1.0,
                ),
            ]
        )

        # ==================================================
        # GROUP 2
        # Variable movement
        # ==================================================

        variable_speeds = [
            ("E09", 1, 1.4, "One user variable speed"),
            ("E10", 2, 1.4, "Two users variable speed"),
            ("E11", 3, 1.4, "Three users variable speed"),
            ("E12", 4, 1.4, "Four users variable speed"),
            ("E13", 2, 2.0, "Two users high variable speed"),
            ("E14", 2, 0.8, "Two users low variable speed"),
            ("E15", 3, 2.0, "Three users high variable speed"),
            ("E16", 3, 0.8, "Three users low variable speed"),
        ]

        for (
            scenario_id,
            users,
            speed,
            name,
        ) in variable_speeds:

            scenarios.append(
                ScenarioDefinition(
                    scenario_id=scenario_id,
                    name=name,
                    description=(
                        "Users moving according to a variable "
                        "movement profile."
                    ),
                    number_of_users=users,
                    user_speed=speed,
                    movement_profile_type="variable",
                    street_length=600.0,
                    street_width=7.0,
                    number_of_streetlights=20,
                    streetlight_spacing=30.0,
                    streetlight_height=8.0,
                    time_step=1.0,
                    duration=60.0,
                    user_initial_margin=30.0,
                    environment_name="normal",
                    environment_visibility_factor=1.0,
                )
            )

        # ==================================================
        # GROUP 3
        # Streetlight density
        # ==================================================

        streetlight_conditions = [
            ("E17", 15, 40.0),
            ("E18", 20, 30.0),
            ("E19", 25, 24.0),
            ("E20", 30, 20.0),
            ("E21", 10, 60.0),
            ("E22", 12, 50.0),
            ("E23", 24, 25.0),
            ("E24", 40, 15.0),
        ]

        for (
            scenario_id,
            lights,
            spacing,
        ) in streetlight_conditions:

            scenarios.append(
                ScenarioDefinition(
                    scenario_id=scenario_id,
                    name=(
                        f"Streetlight configuration "
                        f"{lights} lights"
                    ),
                    description=(
                        "Two users moving at constant speed "
                        "under a different streetlight density."
                    ),
                    number_of_users=2,
                    user_speed=1.4,
                    movement_profile_type="constant",
                    street_length=600.0,
                    street_width=7.0,
                    number_of_streetlights=lights,
                    streetlight_spacing=spacing,
                    streetlight_height=8.0,
                    time_step=1.0,
                    duration=60.0,
                    user_initial_margin=30.0,
                    environment_name="normal",
                    environment_visibility_factor=1.0,
                )
            )

        # ==================================================
        # GROUP 4
        # Environmental conditions
        # ==================================================

        environments = [
            (
                "E25",
                "normal",
                1.00,
                "Normal environment",
            ),
            (
                "E26",
                "fog",
                0.80,
                "Fog environment",
            ),
            (
                "E27",
                "light_fog",
                0.90,
                "Light fog environment",
            ),
            (
                "E28",
                "dense_fog",
                0.60,
                "Dense fog environment",
            ),
            (
                "E29",
                "rain",
                0.75,
                "Rain environment",
            ),
            (
                "E30",
                "heavy_rain",
                0.55,
                "Heavy rain environment",
            ),
            (
                "E31",
                "clear",
                1.00,
                "Clear environment",
            ),
            (
                "E32",
                "reduced_visibility",
                0.70,
                "Reduced visibility environment",
            ),
        ]

        for (
            scenario_id,
            environment_name,
            visibility_factor,
            name,
        ) in environments:

            scenarios.append(
                ScenarioDefinition(
                    scenario_id=scenario_id,
                    name=name,
                    description=(
                        "Two users moving at constant speed "
                        "under a different environmental condition."
                    ),
                    number_of_users=2,
                    user_speed=1.4,
                    movement_profile_type="constant",
                    street_length=600.0,
                    street_width=7.0,
                    number_of_streetlights=20,
                    streetlight_spacing=30.0,
                    streetlight_height=8.0,
                    time_step=1.0,
                    duration=60.0,
                    user_initial_margin=30.0,
                    environment_name=environment_name,
                    environment_visibility_factor=visibility_factor,
                )
            )

        # ==================================================
        # GROUP 5
        # Street configuration
        # ==================================================

        street_configuration_conditions = [
            (
                "E33",
                300.0,
                7.0,
                10,
                30.0,
                8.0,
                "Short street",
            ),
            (
                "E34",
                600.0,
                7.0,
                20,
                30.0,
                8.0,
                "Reference street",
            ),
            (
                "E35",
                900.0,
                7.0,
                30,
                30.0,
                8.0,
                "Long street",
            ),
            (
                "E36",
                1200.0,
                7.0,
                40,
                30.0,
                8.0,
                "Very long street",
            ),
            (
                "E37",
                600.0,
                7.0,
                20,
                30.0,
                6.0,
                "Low mounting height",
            ),
            (
                "E38",
                600.0,
                7.0,
                20,
                30.0,
                10.0,
                "High mounting height",
            ),
            (
                "E39",
                600.0,
                7.0,
                20,
                30.0,
                12.0,
                "Very high mounting height",
            ),
            (
                "E40",
                600.0,
                7.0,
                20,
                30.0,
                14.0,
                "Extreme mounting height",
            ),
        ]

        for (
            scenario_id,
            street_length,
            street_width,
            lights,
            spacing,
            height,
            name,
        ) in street_configuration_conditions:

            scenarios.append(
                ScenarioDefinition(
                    scenario_id=scenario_id,
                    name=name,
                    description=(
                        "Two users moving at constant speed "
                        "under a different street scale or "
                        "streetlight mounting height."
                    ),
                    number_of_users=2,
                    user_speed=1.4,
                    movement_profile_type="constant",
                    street_length=street_length,
                    street_width=street_width,
                    number_of_streetlights=lights,
                    streetlight_spacing=spacing,
                    streetlight_height=height,
                    time_step=1.0,
                    duration=60.0,
                    user_initial_margin=30.0,
                    environment_name="normal",
                    environment_visibility_factor=1.0,
                )
            )

        return scenarios

    # --------------------------------------------------
    # Get all scenarios
    # --------------------------------------------------

    def get_all(
        self,
    ) -> list[ScenarioDefinition]:

        return list(self.scenarios)

    # --------------------------------------------------
    # Get scenario
    # --------------------------------------------------

    def get(
        self,
        scenario_id: str,
    ) -> ScenarioDefinition | None:

        for scenario in self.scenarios:

            if scenario.scenario_id == scenario_id:

                return scenario

        return None

    # --------------------------------------------------
    # Number of scenarios
    # --------------------------------------------------

    @property
    def number_of_scenarios(self) -> int:

        return len(self.scenarios)

    # --------------------------------------------------
    # IDs
    # --------------------------------------------------

    def ids(self) -> list[str]:

        return [
            scenario.scenario_id
            for scenario in self.scenarios
        ]

    # --------------------------------------------------
    # Validation
    # --------------------------------------------------

    def validate(self) -> None:
        """
        Validate catalog integrity.
        """

        if len(self.scenarios) != 40:

            raise ValueError(
                "The experimental catalog must "
                "contain exactly 40 scenarios."
            )

        expected_ids = [
            f"E{i:02d}"
            for i in range(1, 41)
        ]

        actual_ids = self.ids()

        if actual_ids != expected_ids:

            raise ValueError(
                "Scenario IDs must be exactly "
                "E01 through E40."
            )

        for scenario in self.scenarios:

            if scenario.number_of_users < 1:

                raise ValueError(
                    f"{scenario.scenario_id}: "
                    "number_of_users must be positive."
                )

            if scenario.user_speed <= 0:

                raise ValueError(
                    f"{scenario.scenario_id}: "
                    "user_speed must be positive."
                )

            if scenario.street_length <= 0:

                raise ValueError(
                    f"{scenario.scenario_id}: "
                    "street_length must be positive."
                )

            if scenario.street_width <= 0:

                raise ValueError(
                    f"{scenario.scenario_id}: "
                    "street_width must be positive."
                )

            if scenario.number_of_streetlights < 1:

                raise ValueError(
                    f"{scenario.scenario_id}: "
                    "number_of_streetlights must be positive."
                )

            if scenario.streetlight_spacing <= 0:

                raise ValueError(
                    f"{scenario.scenario_id}: "
                    "streetlight_spacing must be positive."
                )

            if scenario.streetlight_height <= 0:

                raise ValueError(
                    f"{scenario.scenario_id}: "
                    "streetlight_height must be positive."
                )

            if scenario.time_step <= 0:

                raise ValueError(
                    f"{scenario.scenario_id}: "
                    "time_step must be positive."
                )

            if scenario.duration <= 0:

                raise ValueError(
                    f"{scenario.scenario_id}: "
                    "duration must be positive."
                )

            if scenario.environment_visibility_factor <= 0:

                raise ValueError(
                    f"{scenario.scenario_id}: "
                    "environment_visibility_factor "
                    "must be positive."
                )

    # --------------------------------------------------
    # String representation
    # --------------------------------------------------

    def __str__(self) -> str:

        return (
            "ExperimentCatalog("
            f"scenarios={self.number_of_scenarios})"
        )
