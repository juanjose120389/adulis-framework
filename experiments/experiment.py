# -*- coding: utf-8 -*-

from dataclasses import dataclass

from engine.simulation import Simulation

from experiments.experiment_config import ExperimentConfig
from experiments.experiment_result import ExperimentResult

from factory.scenario_builder import ScenarioBuilder

from metrics.visibility_metrics import (
    calculate_visibility_metrics,
)

from metrics.trajectory_metrics import (
    calculate_trajectory_metrics,
)

from metrics.illumination_metrics import (
    calculate_illumination_metrics,
)

from metrics.safety_metrics import (
    calculate_safety_metrics,
)

from metrics.energy_metrics import (
    calculate_energy_metrics,
)

from metrics.metric_set import MetricSet

from metrics.control_metrics import (
    calculate_control_metrics,
)


@dataclass(slots=True)
class Experiment:
    """
    Represents one experiment.
    """

    experiment_id: str
    name: str
    description: str
    config: ExperimentConfig
    controller: object

    def build_simulation(self) -> Simulation:
        """
        Build the simulation associated with this experiment.
        """

        builder = ScenarioBuilder(self.config)

        street = builder.build_street()
        users = builder.build_users()
        environment = builder.build_environment()

        simulation = Simulation(
            street=street,
            users=users,
            environment=environment,
            controller=self.controller,
        )

        return simulation

    def run(self) -> ExperimentResult:
        """
        Run the experiment and return its results.
        """

        simulation = self.build_simulation()

        simulation.initialize()

        duration = self.config.duration
        time_step = self.config.time_step

        number_of_steps = int(
            duration / time_step
        )

        for _ in range(number_of_steps):
            simulation.step()

        # -------------------------------------------------
        # Trajectory metrics
        # -------------------------------------------------

        trajectory_metrics = (
            calculate_trajectory_metrics(
                simulation.history.user_states
            )
        )

        # -------------------------------------------------
        # Visibility metrics
        # -------------------------------------------------

        visibility_metrics = (
            calculate_visibility_metrics(
                simulation.history.visibility_history
            )
        )

        # -------------------------------------------------
        # Illumination metrics
        # -------------------------------------------------

        illumination_metrics = (
            calculate_illumination_metrics(
                simulation.history.illumination_history
            )
        )

        # -------------------------------------------------
        # Safety metrics
        # -------------------------------------------------

        safety_metrics = (
            calculate_safety_metrics(
                simulation.history.effective_visibility_history,
                simulation.history.user_states,
            )
        )

        # -------------------------------------------------
        # Energy metrics
        # -------------------------------------------------

        energy_metrics = (
            calculate_energy_metrics(
                simulation.history.streetlight_states,
                simulation.history.times,
            )
        )
        control_metrics = (
            calculate_control_metrics(
                simulation.history.streetlight_states
            )
        )
        # -------------------------------------------------
        # Metric set
        # -------------------------------------------------

        metrics = MetricSet(
            trajectory=trajectory_metrics,
            visibility=visibility_metrics,
            illumination=illumination_metrics,
            safety=safety_metrics,
            energy=energy_metrics,
            control=control_metrics,
        )


        # -------------------------------------------------
        # Experiment result
        # -------------------------------------------------

        return ExperimentResult(
            experiment_id=self.experiment_id,
            name=self.name,
            description=self.description,
            config=self.config,
            history=simulation.history,
            final_time=simulation.clock.current_time,
            metrics=metrics,
        )
