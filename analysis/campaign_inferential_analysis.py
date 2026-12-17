# -*- coding: utf-8 -*-
"""
Inferential statistical analysis for the ADULIS campaign.

This module performs paired statistical analysis between
Baseline and ADULIS for the 40 experimental scenarios.

It does not execute simulations.
It does not modify stored JSON results.
It only consumes CampaignMatrix data.
"""

from dataclasses import dataclass
from math import sqrt
from statistics import mean, stdev
from typing import Optional

from scipy.stats import t as student_t
from scipy.stats import ttest_rel

from analysis.campaign_matrix import CampaignMatrix


# --------------------------------------------------
# Statistical result
# --------------------------------------------------

@dataclass(slots=True)
class PairedTestResult:
    """
    Result of a paired statistical comparison.
    """

    variable: str

    number_of_pairs: int

    mean_baseline: float
    mean_adulis: float

    mean_difference: float
    standard_deviation_difference: float

    standard_error_difference: float

    confidence_interval_lower: float
    confidence_interval_upper: float

    t_statistic: float
    degrees_of_freedom: int

    p_value: float

    cohens_d: float


# --------------------------------------------------
# Inferential analysis
# --------------------------------------------------

class CampaignInferentialAnalysis:
    """
    Performs paired inferential analysis for the
    ADULIS experimental campaign.
    """

    def __init__(
        self,
        matrix_builder: Optional[CampaignMatrix] = None,
    ):
        if matrix_builder is None:

            self.matrix_builder = (
                CampaignMatrix()
            )

        else:

            self.matrix_builder = (
                matrix_builder
            )

    # --------------------------------------------------
    # Obtain paired values
    # --------------------------------------------------

    def _get_paired_values(
        self,
        baseline_attribute: str,
        adulis_attribute: str,
    ) -> tuple[list[float], list[float]]:

        matrix = (
            self.matrix_builder.build()
        )

        self.matrix_builder.validate(
            matrix
        )

        baseline_values = []
        adulis_values = []

        for row in matrix:

            baseline_value = getattr(
                row,
                baseline_attribute,
            )

            adulis_value = getattr(
                row,
                adulis_attribute,
            )

            baseline_values.append(
                float(
                    baseline_value
                )
            )

            adulis_values.append(
                float(
                    adulis_value
                )
            )

        return (
            baseline_values,
            adulis_values,
        )

    # --------------------------------------------------
    # Paired analysis
    # --------------------------------------------------

    def paired_analysis(
        self,
        variable: str,
        baseline_attribute: str,
        adulis_attribute: str,
    ) -> PairedTestResult:
        """
        Perform a paired statistical comparison between
        Baseline and ADULIS.

        Difference is defined as:

            ADULIS - Baseline

        The analysis includes:

            - paired Student's t-test
            - 95% confidence interval
            - Cohen's dz for paired samples
        """

        (
            baseline_values,
            adulis_values,
        ) = self._get_paired_values(
            baseline_attribute,
            adulis_attribute,
        )

        # --------------------------------------------------
        # Validate observations
        # --------------------------------------------------

        if len(baseline_values) != len(
            adulis_values
        ):

            raise ValueError(
                "Baseline and ADULIS must contain "
                "the same number of observations."
            )

        n = len(
            baseline_values
        )

        if n < 2:

            raise ValueError(
                "At least two paired observations "
                "are required."
            )

        # --------------------------------------------------
        # Paired differences
        #
        # ADULIS - Baseline
        # --------------------------------------------------

        differences = [
            adulis - baseline
            for baseline, adulis
            in zip(
                baseline_values,
                adulis_values,
            )
        ]

        # --------------------------------------------------
        # Descriptive statistics
        # --------------------------------------------------

        mean_baseline = mean(
            baseline_values
        )

        mean_adulis = mean(
            adulis_values
        )

        mean_difference = mean(
            differences
        )

        standard_deviation_difference = stdev(
            differences
        )

        degrees_of_freedom = (
            n - 1
        )

        # --------------------------------------------------
        # Zero-variance case
        # --------------------------------------------------

        if standard_deviation_difference == 0.0:

            standard_error_difference = 0.0

            # ----------------------------------------------
            # No difference in any pair
            # ----------------------------------------------

            if mean_difference == 0.0:

                t_statistic = 0.0

                p_value = 1.0

                cohens_d = 0.0

                confidence_interval_lower = 0.0

                confidence_interval_upper = 0.0

            # ----------------------------------------------
            # Constant non-zero difference
            # ----------------------------------------------

            else:

                if mean_difference > 0:

                    t_statistic = float(
                        "inf"
                    )

                    cohens_d = float(
                        "inf"
                    )

                else:

                    t_statistic = float(
                        "-inf"
                    )

                    cohens_d = float(
                        "-inf"
                    )

                p_value = 0.0

                confidence_interval_lower = (
                    mean_difference
                )

                confidence_interval_upper = (
                    mean_difference
                )

        # --------------------------------------------------
        # Standard paired statistical analysis
        # --------------------------------------------------

        else:

            standard_error_difference = (
                standard_deviation_difference
                / sqrt(n)
            )

            # ----------------------------------------------
            # Paired Student's t-test
            #
            # ADULIS is first so the sign of t corresponds
            # to ADULIS - Baseline.
            # ----------------------------------------------

            test_result = ttest_rel(
                adulis_values,
                baseline_values,
            )

            t_statistic = float(
                test_result.statistic
            )

            p_value = float(
                test_result.pvalue
            )

            # ----------------------------------------------
            # Cohen's dz
            # ----------------------------------------------

            cohens_d = (
                mean_difference
                / standard_deviation_difference
            )

            # ----------------------------------------------
            # Exact critical t for 95% CI
            # ----------------------------------------------

            critical_value = float(
                student_t.ppf(
                    0.975,
                    degrees_of_freedom,
                )
            )

            margin_of_error = (
                critical_value
                * standard_error_difference
            )

            confidence_interval_lower = (
                mean_difference
                - margin_of_error
            )

            confidence_interval_upper = (
                mean_difference
                + margin_of_error
            )

        # --------------------------------------------------
        # Return result
        # --------------------------------------------------

        return PairedTestResult(

            variable=variable,

            number_of_pairs=n,

            mean_baseline=mean_baseline,

            mean_adulis=mean_adulis,

            mean_difference=mean_difference,

            standard_deviation_difference=(
                standard_deviation_difference
            ),

            standard_error_difference=(
                standard_error_difference
            ),

            confidence_interval_lower=(
                confidence_interval_lower
            ),

            confidence_interval_upper=(
                confidence_interval_upper
            ),

            t_statistic=t_statistic,

            degrees_of_freedom=(
                degrees_of_freedom
            ),

            p_value=p_value,

            cohens_d=cohens_d,
        )

    # --------------------------------------------------
    # Energy analysis
    # --------------------------------------------------

    def energy_analysis(
        self,
    ) -> PairedTestResult:

        return self.paired_analysis(

            variable=(
                "Energy consumption"
            ),

            baseline_attribute=(
                "baseline_energy_Wh"
            ),

            adulis_attribute=(
                "adulis_energy_Wh"
            ),
        )

    # --------------------------------------------------
    # Power analysis
    # --------------------------------------------------

    def power_analysis(
        self,
    ) -> PairedTestResult:

        return self.paired_analysis(

            variable=(
                "Average power"
            ),

            baseline_attribute=(
                "baseline_average_power_W"
            ),

            adulis_attribute=(
                "adulis_average_power_W"
            ),
        )

    # --------------------------------------------------
    # Illumination compliance analysis
    # --------------------------------------------------

    def illumination_compliance_analysis(
        self,
    ) -> PairedTestResult:

        return self.paired_analysis(

            variable=(
                "Illumination compliance"
            ),

            baseline_attribute=(
                "baseline_illumination_compliance"
            ),

            adulis_attribute=(
                "adulis_illumination_compliance"
            ),
        )

    # --------------------------------------------------
    # Average intensity analysis
    # --------------------------------------------------

    def intensity_analysis(
        self,
    ) -> PairedTestResult:

        return self.paired_analysis(

            variable=(
                "Average intensity"
            ),

            baseline_attribute=(
                "baseline_average_intensity"
            ),

            adulis_attribute=(
                "adulis_average_intensity"
            ),
        )

    # --------------------------------------------------
    # Safety analysis
    # --------------------------------------------------

    def safety_analysis(
        self,
    ) -> PairedTestResult:

        return self.paired_analysis(

            variable=(
                "Safety margin"
            ),

            baseline_attribute=(
                "baseline_safety_margin"
            ),

            adulis_attribute=(
                "adulis_safety_margin"
            ),
        )

    # --------------------------------------------------
    # Complete analysis
    # --------------------------------------------------

    def complete_analysis(
        self,
    ) -> dict[str, PairedTestResult]:

        return {

            "energy": (
                self.energy_analysis()
            ),

            "power": (
                self.power_analysis()
            ),

            "illumination_compliance": (
                self.illumination_compliance_analysis()
            ),

            "average_intensity": (
                self.intensity_analysis()
            ),

            "safety_margin": (
                self.safety_analysis()
            ),
        }

    # --------------------------------------------------
    # String representation
    # --------------------------------------------------

    def __str__(
        self,
    ) -> str:

        return (
            "CampaignInferentialAnalysis("
            "paired_scenarios=40)"
        )