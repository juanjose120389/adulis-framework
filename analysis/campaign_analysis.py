# -*- coding: utf-8 -*-
"""
Created on Tue Sep  8 08:09:21 2026

@author: Administrador
"""


# -*- coding: utf-8 -*-
"""
Analysis of the complete ADULIS experimental campaign.

Reads stored JSON results for E01-E40 and compares:

    Baseline vs ADULIS

The module does not execute experiments.
It only reads stored results and performs analysis.
"""


import json
from dataclasses import dataclass
from pathlib import Path


# ============================================================
# Project paths
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RESULTS_ROOT = PROJECT_ROOT / "results"


# ============================================================
# Scenario comparison
# ============================================================

@dataclass(slots=True)
class ScenarioComparison:
    """
    Comparison between Baseline and ADULIS for one scenario.
    """

    scenario_id: str

    name: str

    baseline_energy_Wh: float
    adulis_energy_Wh: float

    energy_reduction_percentage: float

    baseline_power_W: float
    adulis_power_W: float

    baseline_illumination_compliance: float
    adulis_illumination_compliance: float

    baseline_illumination_deficit: float
    adulis_illumination_deficit: float

    baseline_below_threshold_events: float
    adulis_below_threshold_events: float

    baseline_average_intensity: float
    adulis_average_intensity: float

    baseline_intensity_changes: float
    adulis_intensity_changes: float

    baseline_safety_margin: float
    adulis_safety_margin: float

    baseline_critical_visibility_events: float
    adulis_critical_visibility_events: float


# ============================================================
# Campaign analyzer
# ============================================================

class CampaignAnalyzer:
    """
    Analyze the stored results of the ADULIS campaign.
    """

    def __init__(
        self,
        results_root: Path | None = None,
    ) -> None:

        self.results_root = (
            results_root
            if results_root is not None
            else RESULTS_ROOT
        )

    # --------------------------------------------------------
    # Load JSON
    # --------------------------------------------------------

    def load_result(
        self,
        experiment_id: str,
    ) -> dict:

        scenario_id = experiment_id[:3]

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

            return json.load(file)

    # --------------------------------------------------------
    # Compare one scenario
    # --------------------------------------------------------

    def compare_scenario(
        self,
        scenario_id: str,
    ) -> ScenarioComparison:

        baseline = self.load_result(
            f"{scenario_id}-BL"
        )

        adulis = self.load_result(
            f"{scenario_id}-AD"
        )

        baseline_energy = (
            baseline["metrics"]["energy"]
            ["total_energy_Wh"]
        )

        adulis_energy = (
            adulis["metrics"]["energy"]
            ["total_energy_Wh"]
        )

        if baseline_energy > 0:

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

        return ScenarioComparison(

            scenario_id=scenario_id,

            name=baseline["name"],

            baseline_energy_Wh=baseline_energy,

            adulis_energy_Wh=adulis_energy,

            energy_reduction_percentage=(
                energy_reduction
            ),

            baseline_power_W=(
                baseline["metrics"]["energy"]
                ["average_power_W"]
            ),

            adulis_power_W=(
                adulis["metrics"]["energy"]
                ["average_power_W"]
            ),

            baseline_illumination_compliance=(
                baseline["metrics"]["illumination"]
                ["reference_compliance_percentage"]
            ),

            adulis_illumination_compliance=(
                adulis["metrics"]["illumination"]
                ["reference_compliance_percentage"]
            ),

            baseline_illumination_deficit=(
                baseline["metrics"]["illumination"]
                ["average_illumination_deficit"]
            ),

            adulis_illumination_deficit=(
                adulis["metrics"]["illumination"]
                ["average_illumination_deficit"]
            ),

            baseline_below_threshold_events=(
                baseline["metrics"]["illumination"]
                ["reference_below_threshold_events"]
            ),

            adulis_below_threshold_events=(
                adulis["metrics"]["illumination"]
                ["reference_below_threshold_events"]
            ),

            baseline_average_intensity=(
                baseline["metrics"]["control"]
                ["average_intensity"]
            ),

            adulis_average_intensity=(
                adulis["metrics"]["control"]
                ["average_intensity"]
            ),

            baseline_intensity_changes=(
                baseline["metrics"]["control"]
                ["intensity_changes"]
            ),

            adulis_intensity_changes=(
                adulis["metrics"]["control"]
                ["intensity_changes"]
            ),

            baseline_safety_margin=(
                baseline["metrics"]["safety"]
                ["average_safety_margin"]
            ),

            adulis_safety_margin=(
                adulis["metrics"]["safety"]
                ["average_safety_margin"]
            ),

            baseline_critical_visibility_events=(
                baseline["metrics"]["safety"]
                ["critical_visibility_events"]
            ),

            adulis_critical_visibility_events=(
                adulis["metrics"]["safety"]
                ["critical_visibility_events"]
            ),
        )

    # --------------------------------------------------------
    # Analyze all scenarios
    # --------------------------------------------------------

    def analyze_all(
        self,
    ) -> list[ScenarioComparison]:

        comparisons = []

        for number in range(1, 41):

            scenario_id = f"E{number:02d}"

            comparison = self.compare_scenario(
                scenario_id
            )

            comparisons.append(
                comparison
            )

        return comparisons

    # --------------------------------------------------------
    # Print campaign analysis
    # --------------------------------------------------------

    def print_analysis(
        self,
        comparisons: list[ScenarioComparison],
    ) -> None:

        print(
            "\n"
            + "=" * 100
        )

        print(
            "ADULIS CAMPAIGN ANALYSIS"
        )

        print(
            "=" * 100
        )

        print(
            f"{'ID':<6}"
            f"{'BL Energy':>12}"
            f"{'AD Energy':>12}"
            f"{'Reduction':>12}"
            f"{'BL Comp.':>11}"
            f"{'AD Comp.':>11}"
        )

        print(
            "-" * 100
        )

        for result in comparisons:

            print(
                f"{result.scenario_id:<6}"
                f"{result.baseline_energy_Wh:>12.4f}"
                f"{result.adulis_energy_Wh:>12.4f}"
                f"{result.energy_reduction_percentage:>11.2f}%"
                f"{result.baseline_illumination_compliance:>10.2f}%"
                f"{result.adulis_illumination_compliance:>10.2f}%"
            )

    # --------------------------------------------------------
    # Summary
    # --------------------------------------------------------

    def summarize(
        self,
        comparisons: list[ScenarioComparison],
    ) -> dict[str, float]:

        if not comparisons:

            return {
                "number_of_scenarios": 0.0,
                "average_energy_reduction": 0.0,
                "average_baseline_compliance": 0.0,
                "average_adulis_compliance": 0.0,
            }

        average_energy_reduction = (
            sum(
                item.energy_reduction_percentage
                for item in comparisons
            )
            / len(comparisons)
        )

        average_baseline_compliance = (
            sum(
                item.baseline_illumination_compliance
                for item in comparisons
            )
            / len(comparisons)
        )

        average_adulis_compliance = (
            sum(
                item.adulis_illumination_compliance
                for item in comparisons
            )
            / len(comparisons)
        )

        return {
            "number_of_scenarios": float(
                len(comparisons)
            ),
            "average_energy_reduction": (
                average_energy_reduction
            ),
            "average_baseline_compliance": (
                average_baseline_compliance
            ),
            "average_adulis_compliance": (
                average_adulis_compliance
            ),
        }


# ============================================================
# Test
# ============================================================

def main() -> None:

    print(
        "\n"
        + "=" * 70
    )

    print(
        "ADULIS EXPERIMENT ANALYSIS TEST"
    )

    print(
        "=" * 70
    )

    analyzer = CampaignAnalyzer()

    print(
        "\nLoading stored campaign results..."
    )

    comparisons = analyzer.analyze_all()

    print(
        f"\nScenarios analyzed: "
        f"{len(comparisons)}"
    )

    analyzer.print_analysis(
        comparisons
    )

    summary = analyzer.summarize(
        comparisons
    )

    print(
        "\n"
        + "=" * 70
    )

    print(
        "CAMPAIGN SUMMARY"
    )

    print(
        "=" * 70
    )

    print(
        f"Scenarios analyzed: "
        f"{int(summary['number_of_scenarios'])}"
    )

    print(
        f"Average energy reduction: "
        f"{summary['average_energy_reduction']:.2f}%"
    )

    print(
        f"Average Baseline compliance: "
        f"{summary['average_baseline_compliance']:.2f}%"
    )

    print(
        f"Average ADULIS compliance: "
        f"{summary['average_adulis_compliance']:.2f}%"
    )

    print(
        "\nTest completed successfully."
    )


if __name__ == "__main__":
    main()

