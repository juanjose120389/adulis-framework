# -*- coding: utf-8 -*-
"""
ADULIS campaign summary.

Reads stored Baseline and ADULIS experiment results
and builds a comparative summary for the 40 scenarios.
"""

import json
from dataclasses import dataclass
from pathlib import Path


# --------------------------------------------------
# Project root
# --------------------------------------------------

PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent
)

PRIMARY_RESULTS_ROOT = (
    PROJECT_ROOT / "results"
)

ALTERNATIVE_RESULTS_ROOT = (
    PROJECT_ROOT / "analysis" / "results"
)


def _campaign_timestamp(
    results_root: Path,
) -> float:
    """
    Return the most recent modification time found in a
    complete E01-E40 campaign directory.

    A value of -1.0 means that the directory does not contain
    the expected 80 stored experiment files.
    """

    required_files = []

    for number in range(1, 41):

        scenario_id = f"E{number:02d}"

        required_files.extend(
            [
                (
                    results_root
                    / scenario_id
                    / f"{scenario_id}-BL.json"
                ),
                (
                    results_root
                    / scenario_id
                    / f"{scenario_id}-AD.json"
                ),
            ]
        )

    if not all(
        path.exists()
        for path in required_files
    ):
        return -1.0

    return max(
        path.stat().st_mtime
        for path in required_files
    )


def resolve_results_root() -> Path:
    """
    Resolve the campaign results directory.

    Two locations are checked because Spyder can execute scripts
    with ``analysis`` as the working directory while legacy
    experiment storage may use a relative ``results`` path.

    If both locations contain a complete 80-run campaign, the
    most recently modified campaign is selected.
    """

    candidates = [
        PRIMARY_RESULTS_ROOT,
        ALTERNATIVE_RESULTS_ROOT,
    ]

    valid_candidates = [
        (
            _campaign_timestamp(candidate),
            candidate,
        )
        for candidate in candidates
        if _campaign_timestamp(candidate) >= 0.0
    ]

    if not valid_candidates:

        searched = ", ".join(
            str(candidate)
            for candidate in candidates
        )

        raise FileNotFoundError(
            "No complete ADULIS campaign was found. "
            f"Checked: {searched}"
        )

    valid_candidates.sort(
        key=lambda item: item[0],
        reverse=True,
    )

    return valid_candidates[0][1]


RESULTS_ROOT = resolve_results_root()


# --------------------------------------------------
# Scenario summary
# --------------------------------------------------

@dataclass(slots=True)
class ScenarioSummary:
    """
    Comparative summary of one experimental scenario.
    """

    scenario_id: str

    baseline_energy_Wh: float
    adulis_energy_Wh: float

    energy_reduction_percentage: float

    baseline_average_power_W: float
    adulis_average_power_W: float

    baseline_average_intensity: float
    adulis_average_intensity: float

    baseline_illumination_compliance: float
    adulis_illumination_compliance: float

    baseline_intensity_changes: float
    adulis_intensity_changes: float

    baseline_safety_margin: float
    adulis_safety_margin: float

    baseline_critical_visibility_events: float
    adulis_critical_visibility_events: float

    baseline_safety_observations: float
    adulis_safety_observations: float

    baseline_critical_event_percentage: float
    adulis_critical_event_percentage: float


# --------------------------------------------------
# Campaign summary
# --------------------------------------------------

class CampaignSummary:
    """
    Loads and summarizes the stored results of
    the complete ADULIS experimental campaign.
    """

    def __init__(
        self,
        results_root: Path = RESULTS_ROOT,
    ):
        self.results_root = Path(
            results_root
        )

    # --------------------------------------------------
    # Load JSON
    # --------------------------------------------------

    def _load_result(
        self,
        experiment_id: str,
    ) -> dict:
        """
        Load one stored experiment result.
        """

        scenario_id = (
            experiment_id[:3]
        )

        path = (
            self.results_root
            / scenario_id
            / f"{experiment_id}.json"
        )

        if not path.exists():

            raise FileNotFoundError(
                f"Result not found: {path}"
            )

        with path.open(
            "r",
            encoding="utf-8",
        ) as file:

            return json.load(
                file
            )

    # --------------------------------------------------
    # Metric extraction
    # --------------------------------------------------

    @staticmethod
    def _metric(
        result: dict,
        group: str,
        name: str,
    ) -> float:
        """
        Extract one metric from a stored result.
        """

        try:

            return float(
                result[
                    "metrics"
                ][
                    group
                ][
                    name
                ]
            )

        except KeyError as error:

            raise KeyError(
                f"Metric not found: "
                f"{group}.{name}"
            ) from error

    # --------------------------------------------------
    # Safety observations
    # --------------------------------------------------

    @staticmethod
    def _safety_observations(
        result: dict,
    ) -> float:
        """
        Calculate the number of user-time safety
        observations from stored user states.

        One observation corresponds to one user
        at one recorded simulation time step.
        """

        try:

            user_states = (
                result[
                    "history"
                ][
                    "user_states"
                ]
            )

        except KeyError as error:

            raise KeyError(
                "history.user_states not found."
            ) from error

        observations = sum(
            len(time_step)
            for time_step in user_states
        )

        return float(
            observations
        )

    # --------------------------------------------------
    # Critical event percentage
    # --------------------------------------------------

    @staticmethod
    def _critical_event_percentage(
        critical_events: float,
        observations: float,
    ) -> float:
        """
        Calculate the percentage of critical
        visibility events.
        """

        if observations <= 0.0:
            return 0.0

        return (
            critical_events
            / observations
            * 100.0
        )

    # --------------------------------------------------
    # Build one scenario summary
    # --------------------------------------------------

    def summarize_scenario(
        self,
        scenario_id: str,
    ) -> ScenarioSummary:
        """
        Build a comparison between Baseline and ADULIS.
        """

        baseline_id = (
            f"{scenario_id}-BL"
        )

        adulis_id = (
            f"{scenario_id}-AD"
        )

        baseline = self._load_result(
            baseline_id
        )

        adulis = self._load_result(
            adulis_id
        )

        baseline_energy = self._metric(
            baseline,
            "energy",
            "total_energy_Wh",
        )

        adulis_energy = self._metric(
            adulis,
            "energy",
            "total_energy_Wh",
        )

        if baseline_energy > 0.0:

            energy_reduction = (
                (
                    baseline_energy
                    - adulis_energy
                )
                / baseline_energy
                * 100.0
            )

        else:

            energy_reduction = 0.0

        # --------------------------------------------------
        # Safety
        # --------------------------------------------------

        baseline_critical_events = (
            self._metric(
                baseline,
                "safety",
                "critical_visibility_events",
            )
        )

        adulis_critical_events = (
            self._metric(
                adulis,
                "safety",
                "critical_visibility_events",
            )
        )

        baseline_safety_observations = (
            self._safety_observations(
                baseline
            )
        )

        adulis_safety_observations = (
            self._safety_observations(
                adulis
            )
        )

        baseline_critical_percentage = (
            self._critical_event_percentage(
                baseline_critical_events,
                baseline_safety_observations,
            )
        )

        adulis_critical_percentage = (
            self._critical_event_percentage(
                adulis_critical_events,
                adulis_safety_observations,
            )
        )

        # --------------------------------------------------
        # Summary
        # --------------------------------------------------

        return ScenarioSummary(

            scenario_id=(
                scenario_id
            ),

            baseline_energy_Wh=(
                baseline_energy
            ),

            adulis_energy_Wh=(
                adulis_energy
            ),

            energy_reduction_percentage=(
                energy_reduction
            ),

            baseline_average_power_W=(
                self._metric(
                    baseline,
                    "energy",
                    "average_power_W",
                )
            ),

            adulis_average_power_W=(
                self._metric(
                    adulis,
                    "energy",
                    "average_power_W",
                )
            ),

            baseline_average_intensity=(
                self._metric(
                    baseline,
                    "control",
                    "average_intensity",
                )
            ),

            adulis_average_intensity=(
                self._metric(
                    adulis,
                    "control",
                    "average_intensity",
                )
            ),

            baseline_illumination_compliance=(
                self._metric(
                    baseline,
                    "illumination",
                    "reference_compliance_percentage",
                )
            ),

            adulis_illumination_compliance=(
                self._metric(
                    adulis,
                    "illumination",
                    "reference_compliance_percentage",
                )
            ),

            baseline_intensity_changes=(
                self._metric(
                    baseline,
                    "control",
                    "intensity_changes",
                )
            ),

            adulis_intensity_changes=(
                self._metric(
                    adulis,
                    "control",
                    "intensity_changes",
                )
            ),

            baseline_safety_margin=(
                self._metric(
                    baseline,
                    "safety",
                    "average_safety_margin",
                )
            ),

            adulis_safety_margin=(
                self._metric(
                    adulis,
                    "safety",
                    "average_safety_margin",
                )
            ),

            baseline_critical_visibility_events=(
                baseline_critical_events
            ),

            adulis_critical_visibility_events=(
                adulis_critical_events
            ),

            baseline_safety_observations=(
                baseline_safety_observations
            ),

            adulis_safety_observations=(
                adulis_safety_observations
            ),

            baseline_critical_event_percentage=(
                baseline_critical_percentage
            ),

            adulis_critical_event_percentage=(
                adulis_critical_percentage
            ),
        )

    # --------------------------------------------------
    # Complete campaign
    # --------------------------------------------------

    def summarize_campaign(
        self,
    ) -> list[ScenarioSummary]:
        """
        Summarize E01-E40.
        """

        summaries = []

        for number in range(
            1,
            41,
        ):

            scenario_id = (
                f"E{number:02d}"
            )

            summaries.append(
                self.summarize_scenario(
                    scenario_id
                )
            )

        return summaries

    # --------------------------------------------------
    # Campaign statistics
    # --------------------------------------------------

    @staticmethod
    def calculate_statistics(
        summaries: list[ScenarioSummary],
    ) -> dict[str, float]:
        """
        Calculate global campaign statistics.
        """

        if not summaries:

            return {
                "number_of_scenarios": 0.0,
                "average_energy_reduction_percentage": 0.0,
                "minimum_energy_reduction_percentage": 0.0,
                "maximum_energy_reduction_percentage": 0.0,
            }

        reductions = [
            summary.energy_reduction_percentage
            for summary in summaries
        ]

        return {
            "number_of_scenarios": float(
                len(
                    summaries
                )
            ),

            "average_energy_reduction_percentage": (
                sum(
                    reductions
                )
                / len(
                    reductions
                )
            ),

            "minimum_energy_reduction_percentage": (
                min(
                    reductions
                )
            ),

            "maximum_energy_reduction_percentage": (
                max(
                    reductions
                )
            ),
        }