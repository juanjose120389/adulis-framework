# -*- coding: utf-8 -*-

from experiments.experiment_config import ExperimentConfig
from factory.street_factory import create_streetlights
from model.constant_speed_profile import ConstantSpeedProfile
from model.environment import EnvironmentalCondition
from model.street import Street
from model.user import User
from model.variable_speed_profile import VariableSpeedProfile


class ScenarioBuilder:
    """
    Builds a complete simulation scenario from an experiment configuration.
    """

    def __init__(self, config: ExperimentConfig) -> None:
        self.config = config

    def build_street(self) -> Street:
        """
        Build the street and its streetlights.
        """

        street = Street(
            length=self.config.street_length,
            width=self.config.street_width,
        )

        street.streetlights = create_streetlights(
            count=self.config.number_of_streetlights,
            spacing=self.config.streetlight_spacing,
            height=self.config.streetlight_height,
        )

        return street

    def build_environment(self) -> EnvironmentalCondition:
        """
        Build the environmental condition.
        """

        return EnvironmentalCondition(
            name=self.config.environment_name,
            visibility_factor=(
                self.config.environment_visibility_factor
            ),
        )

    def build_users(self) -> list[User]:
        """
        Build users according to the experiment configuration.
        """

        number_of_users = self.config.number_of_users
        street_length = self.config.street_length
        margin = self.config.user_initial_margin

        if number_of_users == 0:
            return []

        available_length = street_length - (2 * margin)

        if number_of_users == 1:
            positions = [margin]

        else:
            spacing = available_length / (
                number_of_users - 1
            )

            positions = [
                margin + (i * spacing)
                for i in range(number_of_users)
            ]

        users = []

        for i, position in enumerate(positions):

            if (
                self.config.movement_profile_type
                == "constant"
            ):

                movement_profile = ConstantSpeedProfile(
                    speed=self.config.user_speed
                )

            elif (
                self.config.movement_profile_type
                == "variable"
            ):

                base_speed = self.config.user_speed

                movement_profile = VariableSpeedProfile(
                    intervals=[
                        (
                            0.0,
                            3.0,
                            0.8 * base_speed,
                        ),
                        (
                            3.0,
                            6.0,
                            1.2 * base_speed,
                        ),
                        (
                            6.0,
                            self.config.duration,
                            base_speed,
                        ),
                    ]
                )

            else:
                raise ValueError(
                    f"Unknown movement profile: "
                    f"{self.config.movement_profile_type}"
                )

            users.append(
                User(
                    id=i + 1,
                    position=position,
                    movement_profile=movement_profile,
                    direction=1,
                )
            )

        return users

    def build(self) -> tuple[Street, list[User]]:
        """
        Build the complete scenario.
        """

        street = self.build_street()
        users = self.build_users()

        return street, users