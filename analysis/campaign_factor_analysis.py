# -*- coding: utf-8 -*-
"""
Created on Wed Sep  9 09:44:13 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Experimental factor analysis for the ADULIS campaign.

This module links the independent variables defined in the
experimental catalog with the observed trade-off results.

The purpose is exploratory:

    - identify conditions associated with high energy savings
    - identify conditions associated with low illumination loss
    - inspect the experimental factors of relevant scenarios

This module does not execute simulations.
It does not modify stored results.
"""

from dataclasses import dataclass
from statistics import mean

from experiments.experiment_catalog import (
    ExperimentCatalog,
)

from analysis.campaign_tradeoff_analysis import (
    CampaignTradeoffAnalysis,
    ScenarioTradeoff,
)


# --------------------------------------------------
# Scenario factor result
# --------------------------------------------------

@dataclass(slots=True)
class ScenarioFactorResult:
    """
    Experimental factors and observed results
    for one scenario.
    """

    scenario_id: str
    group: str

    # --------------------------------------------------
    # User / movement factors
    # --------------------------------------------------

    number_of_users: int
    user_speed: float
    movement_profile_type: str

    # --------------------------------------------------
    # Streetlight factors
    # --------------------------------------------------

    number_of_streetlights: int
    streetlight_spacing: float
    streetlight_height: float

    # --------------------------------------------------
    # Street geometry
    # --------------------------------------------------

    street_length: float
    street_width: float

    # --------------------------------------------------
    # Environment
    # --------------------------------------------------

    environment_name: str
    environment_visibility_factor: float

    # --------------------------------------------------
    # Experimental results
    # --------------------------------------------------

    energy_reduction_percentage: float

    illumination_difference: float
    illumination_loss: float

    safety_difference: float

    energy_gain_per_illumination_loss: float | None


# --------------------------------------------------
# Factor summary
# --------------------------------------------------

@dataclass(slots=True)
class FactorGroupSummary:
    """
    Average experimental results for one group.
    """

    group: str
    number_of_scenarios: int

    mean_energy_reduction_percentage: float
    mean_illumination_loss: float

    minimum_energy_reduction_percentage: float
    maximum_energy_reduction_percentage: float

    minimum_illumination_loss: float
    maximum_illumination_loss: float


# --------------------------------------------------
# Campaign factor analysis
# --------------------------------------------------

class CampaignFactorAnalysis:
    """
    Links experimental independent variables with
    ADULIS performance results.
    """

    def __init__(
        self,
        catalog: ExperimentCatalog | None = None,
        tradeoff_analysis: CampaignTradeoffAnalysis | None = None,
    ):
        if catalog is None:

            self.catalog = (
                ExperimentCatalog()
            )

        else:

            self.catalog = catalog

        if tradeoff_analysis is None:

            self.tradeoff_analysis = (
                CampaignTradeoffAnalysis()
            )

        else:

            self.tradeoff_analysis = (
                tradeoff_analysis
            )

    # --------------------------------------------------
    # Catalog scenarios
    # --------------------------------------------------

    def _get_catalog_scenarios(
        self,
    ):

        if hasattr(
            self.catalog,
            "get_all",
        ):

            return (
                self.catalog.get_all()
            )

        return (
            self.catalog.scenarios
        )

    # --------------------------------------------------
    # Scenario lookup
    # --------------------------------------------------

    def _get_catalog_scenario(
        self,
        scenario_id: str,
    ):

        scenarios = (
            self._get_catalog_scenarios()
        )

        for scenario in scenarios:

            if (
                scenario.scenario_id
                == scenario_id
            ):

                return scenario

        raise ValueError(
            f"Scenario not found in catalog: "
            f"{scenario_id}"
        )

    # --------------------------------------------------
    # Configuration lookup
    # --------------------------------------------------

    @staticmethod
    def _get_config(
        scenario,
    ):
        """
        Obtain the configuration parameters associated
        with a ScenarioDefinition.

        ScenarioDefinition may either:

            1. contain an ExperimentConfig object in
               scenario.config

        or

            2. expose the experimental configuration
               attributes directly.

        The ADULIS catalog currently uses the second
        structure.
        """

        # --------------------------------------------------
        # Configuration stored as an ExperimentConfig
        # --------------------------------------------------

        if hasattr(
            scenario,
            "config",
        ):

            return scenario.config

        # --------------------------------------------------
        # Configuration stored directly in the scenario
        # --------------------------------------------------

        required_attributes = [

            "number_of_users",
            "user_speed",
            "movement_profile_type",

            "number_of_streetlights",
            "streetlight_spacing",
            "streetlight_height",

            "street_length",
            "street_width",

            "environment_name",
            "environment_visibility_factor",
        ]

        missing_attributes = [

            attribute
            for attribute in required_attributes
            if not hasattr(
                scenario,
                attribute,
            )
        ]

        if missing_attributes:

            raise AttributeError(
                f"Scenario {scenario.scenario_id} "
                f"is missing configuration attributes: "
                f"{missing_attributes}"
            )

        return scenario
    # --------------------------------------------------
    # Build one result
    # --------------------------------------------------

    def _build_scenario_result(
        self,
        tradeoff: ScenarioTradeoff,
    ) -> ScenarioFactorResult:

        scenario = (
            self._get_catalog_scenario(
                tradeoff.scenario_id
            )
        )

        config = (
            self._get_config(
                scenario
            )
        )

        illumination_loss = max(
            0.0,
            -tradeoff.illumination_difference,
        )

        return ScenarioFactorResult(

            scenario_id=(
                tradeoff.scenario_id
            ),

            group=(
                tradeoff.group
            ),

            number_of_users=(
                config.number_of_users
            ),

            user_speed=(
                config.user_speed
            ),

            movement_profile_type=(
                config.movement_profile_type
            ),

            number_of_streetlights=(
                config.number_of_streetlights
            ),

            streetlight_spacing=(
                config.streetlight_spacing
            ),

            streetlight_height=(
                config.streetlight_height
            ),

            street_length=(
                config.street_length
            ),

            street_width=(
                config.street_width
            ),

            environment_name=(
                config.environment_name
            ),

            environment_visibility_factor=(
                config.environment_visibility_factor
            ),

            energy_reduction_percentage=(
                tradeoff.energy_reduction_percentage
            ),

            illumination_difference=(
                tradeoff.illumination_difference
            ),

            illumination_loss=(
                illumination_loss
            ),

            safety_difference=(
                tradeoff.safety_difference
            ),

            energy_gain_per_illumination_loss=(
                tradeoff.energy_gain_per_illumination_loss
            ),
        )

    # --------------------------------------------------
    # Build complete campaign
    # --------------------------------------------------

    def build(
        self,
    ) -> list[ScenarioFactorResult]:

        tradeoffs = (
            self.tradeoff_analysis.build()
        )

        return [
            self._build_scenario_result(
                tradeoff
            )
            for tradeoff in tradeoffs
        ]

    # --------------------------------------------------
    # Scenario lookup
    # --------------------------------------------------

    def get_scenario(
        self,
        scenario_id: str,
    ) -> ScenarioFactorResult | None:

        for scenario in self.build():

            if (
                scenario.scenario_id
                == scenario_id
            ):

                return scenario

        return None

    # --------------------------------------------------
    # Group lookup
    # --------------------------------------------------

    def get_group(
        self,
        group: str,
    ) -> list[ScenarioFactorResult]:

        return [
            scenario
            for scenario in self.build()
            if scenario.group == group
        ]

    # --------------------------------------------------
    # Group summaries
    # --------------------------------------------------

    def summarize_group(
        self,
        group: str,
    ) -> FactorGroupSummary:

        scenarios = (
            self.get_group(
                group
            )
        )

        if not scenarios:

            raise ValueError(
                f"No scenarios found for group: "
                f"{group}"
            )

        energy_values = [
            scenario.energy_reduction_percentage
            for scenario in scenarios
        ]

        illumination_losses = [
            scenario.illumination_loss
            for scenario in scenarios
        ]

        return FactorGroupSummary(

            group=group,

            number_of_scenarios=(
                len(scenarios)
            ),

            mean_energy_reduction_percentage=mean(
                energy_values
            ),

            mean_illumination_loss=mean(
                illumination_losses
            ),

            minimum_energy_reduction_percentage=min(
                energy_values
            ),

            maximum_energy_reduction_percentage=max(
                energy_values
            ),

            minimum_illumination_loss=min(
                illumination_losses
            ),

            maximum_illumination_loss=max(
                illumination_losses
            ),
        )

    def summarize_groups(
        self,
    ) -> list[FactorGroupSummary]:

        return [
            self.summarize_group(
                group
            )
            for group
            in self.tradeoff_analysis.matrix_builder.group_names()
        ]

    # --------------------------------------------------
    # Scenarios without illumination loss
    # --------------------------------------------------

    def no_illumination_loss_scenarios(
        self,
        tolerance: float = 1e-9,
    ) -> list[ScenarioFactorResult]:

        return [
            scenario
            for scenario in self.build()
            if (
                scenario.illumination_loss
                <= tolerance
            )
        ]

    # --------------------------------------------------
    # High energy / low illumination loss
    # --------------------------------------------------

    def efficient_scenarios(
        self,
        minimum_energy_reduction: float = 10.0,
        maximum_illumination_loss: float = 2.0,
    ) -> list[ScenarioFactorResult]:
        """
        Exploratory filter.

        The thresholds are not normative.
        They are used only to identify scenarios worthy
        of closer inspection.
        """

        scenarios = [
            scenario
            for scenario in self.build()
            if (
                scenario.energy_reduction_percentage
                >= minimum_energy_reduction
                and scenario.illumination_loss
                <= maximum_illumination_loss
            )
        ]

        return sorted(
            scenarios,
            key=lambda scenario: (
                scenario.energy_reduction_percentage
            ),
            reverse=True,
        )

    # --------------------------------------------------
    # Best energy scenarios
    # --------------------------------------------------

    def best_energy_scenarios(
        self,
        limit: int = 5,
    ) -> list[ScenarioFactorResult]:

        return sorted(
            self.build(),
            key=lambda scenario: (
                scenario.energy_reduction_percentage
            ),
            reverse=True,
        )[:limit]

    # --------------------------------------------------
    # Streetlight density scenarios
    # --------------------------------------------------

    def streetlight_density_scenarios(
        self,
    ) -> list[ScenarioFactorResult]:

        return (
            self.get_group(
                "streetlight_density"
            )
        )

    # --------------------------------------------------
    # Validation
    # --------------------------------------------------

    @staticmethod
    def validate(
        scenarios: list[ScenarioFactorResult],
    ) -> None:

        if len(scenarios) != 40:

            raise ValueError(
                "Factor analysis must contain "
                "exactly 40 scenarios."
            )

        expected_ids = [
            f"E{i:02d}"
            for i in range(1, 41)
        ]

        actual_ids = [
            scenario.scenario_id
            for scenario in scenarios
        ]

        if actual_ids != expected_ids:

            raise ValueError(
                "Scenario IDs must be exactly "
                "E01 through E40."
            )

    # --------------------------------------------------
    # String representation
    # --------------------------------------------------

    def __str__(
        self,
    ) -> str:

        return (
            "CampaignFactorAnalysis("
            "scenarios=40)"
        )