from dataclasses import dataclass, field

from engine.history import SimulationHistory
from experiments.experiment_config import ExperimentConfig
from metrics.metric_set import MetricSet


@dataclass(slots=True)
class ExperimentResult:
    """
    Stores the complete results produced by one experiment.
    """

    experiment_id: str
    name: str
    description: str

    config: ExperimentConfig
    history: SimulationHistory

    final_time: float

    metrics: MetricSet = field(
        default_factory=MetricSet
    )

    def __str__(self) -> str:
        return (
            f"ExperimentResult("
            f"id={self.experiment_id}, "
            f"name='{self.name}', "
            f"final_time={self.final_time:.1f}s)"
        )