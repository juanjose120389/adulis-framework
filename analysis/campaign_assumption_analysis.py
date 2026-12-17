# -*- coding: utf-8 -*-
"""
Created on Wed Sep  9 09:39:28 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Statistical assumption and robustness analysis
for the ADULIS experimental campaign.

This module evaluates:

    - normality of paired differences using Shapiro-Wilk
    - non-parametric paired comparison using Wilcoxon

It does not execute experiments.
It does not modify stored results.
"""

from dataclasses import dataclass
from statistics import mean, median, stdev
from typing import Optional

from scipy.stats import shapiro
from scipy.stats import wilcoxon

from analysis.campaign_matrix import CampaignMatrix


# --------------------------------------------------
# Normality result
# --------------------------------------------------

@dataclass(slots=True)
class NormalityTestResult:
    """
    Result of a Shapiro-Wilk normality test.
    """

    variable: str

    number_of_pairs: int

    mean_difference: float
    median_difference: float
    standard_deviation_difference: float

    shapiro_statistic: float
    p_value: float

    alpha: float
    normality_not_rejected: bool


# --------------------------------------------------
# Wilcoxon result
# --------------------------------------------------

@dataclass(slots=True)
class WilcoxonTestResult:
    """
    Result of a paired Wilcoxon signed-rank test.
    """

    variable: str

    number_of_pairs: int

    statistic: float
    p_value: float

    alpha: float
    significant_difference: bool

    mean_difference: float
    median_difference: float

    zero_difference_case: bool


# --------------------------------------------------
# Assumption analysis
# --------------------------------------------------

class CampaignAssumptionAnalysis:
    """
    Evaluates distributional assumptions and performs
    non-parametric paired comparisons.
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
    # Obtain paired differences
    # --------------------------------------------------

    def _get_differences(
        self,
        baseline_attribute: str,
        adulis_attribute: str,
    ) -> list[float]:

        matrix = (
            self.matrix_builder.build()
        )

        self.matrix_builder.validate(
            matrix
        )

        differences = []

        for row in matrix:

            baseline_value = float(
                getattr(
                    row,
                    baseline_attribute,
                )
            )

            adulis_value = float(
                getattr(
                    row,
                    adulis_attribute,
                )
            )

            differences.append(
                adulis_value
                - baseline_value
            )

        return differences

    # --------------------------------------------------
    # Normality test
    # --------------------------------------------------

    def normality_test(
        self,
        variable: str,
        baseline_attribute: str,
        adulis_attribute: str,
        alpha: float = 0.05,
    ) -> NormalityTestResult:

        differences = self._get_differences(
            baseline_attribute,
            adulis_attribute,
        )

        n = len(
            differences
        )

        if n < 3:

            raise ValueError(
                "Shapiro-Wilk requires at least "
                "three observations."
            )

        mean_difference = mean(
            differences
        )

        median_difference = median(
            differences
        )

        standard_deviation_difference = stdev(
            differences
        )

        # --------------------------------------------------
        # Constant differences
        # --------------------------------------------------

        if standard_deviation_difference == 0.0:

            shapiro_statistic = 1.0

            p_value = 1.0

            normality_not_rejected = True

        else:

            result = shapiro(
                differences
            )

            shapiro_statistic = float(
                result.statistic
            )

            p_value = float(
                result.pvalue
            )

            normality_not_rejected = (
                p_value >= alpha
            )

        return NormalityTestResult(

            variable=variable,

            number_of_pairs=n,

            mean_difference=(
                mean_difference
            ),

            median_difference=(
                median_difference
            ),

            standard_deviation_difference=(
                standard_deviation_difference
            ),

            shapiro_statistic=(
                shapiro_statistic
            ),

            p_value=p_value,

            alpha=alpha,

            normality_not_rejected=(
                normality_not_rejected
            ),
        )

    # --------------------------------------------------
    # Wilcoxon test
    # --------------------------------------------------

    def wilcoxon_test(
        self,
        variable: str,
        baseline_attribute: str,
        adulis_attribute: str,
        alpha: float = 0.05,
    ) -> WilcoxonTestResult:

        differences = self._get_differences(
            baseline_attribute,
            adulis_attribute,
        )

        n = len(
            differences
        )

        if n < 1:

            raise ValueError(
                "At least one paired observation "
                "is required."
            )

        mean_difference = mean(
            differences
        )

        median_difference = median(
            differences
        )

        # --------------------------------------------------
        # Detect case where all differences are zero
        # --------------------------------------------------

        all_zero = all(
            abs(value) < 1e-12
            for value in differences
        )

        if all_zero:

            statistic = 0.0

            p_value = 1.0

            significant_difference = False

            zero_difference_case = True

        else:

            result = wilcoxon(
                differences,
                alternative="two-sided",
                zero_method="wilcox",
            )

            statistic = float(
                result.statistic
            )

            p_value = float(
                result.pvalue
            )

            significant_difference = (
                p_value < alpha
            )

            zero_difference_case = False

        return WilcoxonTestResult(

            variable=variable,

            number_of_pairs=n,

            statistic=statistic,

            p_value=p_value,

            alpha=alpha,

            significant_difference=(
                significant_difference
            ),

            mean_difference=(
                mean_difference
            ),

            median_difference=(
                median_difference
            ),

            zero_difference_case=(
                zero_difference_case
            ),
        )

    # --------------------------------------------------
    # Energy normality
    # --------------------------------------------------

    def energy_normality(
        self,
    ) -> NormalityTestResult:

        return self.normality_test(

            variable="Energy consumption",

            baseline_attribute=(
                "baseline_energy_Wh"
            ),

            adulis_attribute=(
                "adulis_energy_Wh"
            ),
        )

    # --------------------------------------------------
    # Energy Wilcoxon
    # --------------------------------------------------

    def energy_wilcoxon(
        self,
    ) -> WilcoxonTestResult:

        return self.wilcoxon_test(

            variable="Energy consumption",

            baseline_attribute=(
                "baseline_energy_Wh"
            ),

            adulis_attribute=(
                "adulis_energy_Wh"
            ),
        )

    # --------------------------------------------------
    # Illumination normality
    # --------------------------------------------------

    def illumination_normality(
        self,
    ) -> NormalityTestResult:

        return self.normality_test(

            variable="Illumination compliance",

            baseline_attribute=(
                "baseline_illumination_compliance"
            ),

            adulis_attribute=(
                "adulis_illumination_compliance"
            ),
        )

    # --------------------------------------------------
    # Illumination Wilcoxon
    # --------------------------------------------------

    def illumination_wilcoxon(
        self,
    ) -> WilcoxonTestResult:

        return self.wilcoxon_test(

            variable="Illumination compliance",

            baseline_attribute=(
                "baseline_illumination_compliance"
            ),

            adulis_attribute=(
                "adulis_illumination_compliance"
            ),
        )

    # --------------------------------------------------
    # Intensity normality
    # --------------------------------------------------

    def intensity_normality(
        self,
    ) -> NormalityTestResult:

        return self.normality_test(

            variable="Average intensity",

            baseline_attribute=(
                "baseline_average_intensity"
            ),

            adulis_attribute=(
                "adulis_average_intensity"
            ),
        )

    # --------------------------------------------------
    # Intensity Wilcoxon
    # --------------------------------------------------

    def intensity_wilcoxon(
        self,
    ) -> WilcoxonTestResult:

        return self.wilcoxon_test(

            variable="Average intensity",

            baseline_attribute=(
                "baseline_average_intensity"
            ),

            adulis_attribute=(
                "adulis_average_intensity"
            ),
        )

    # --------------------------------------------------
    # Safety normality
    # --------------------------------------------------

    def safety_normality(
        self,
    ) -> NormalityTestResult:

        return self.normality_test(

            variable="Safety margin",

            baseline_attribute=(
                "baseline_safety_margin"
            ),

            adulis_attribute=(
                "adulis_safety_margin"
            ),
        )

    # --------------------------------------------------
    # Safety Wilcoxon
    # --------------------------------------------------

    def safety_wilcoxon(
        self,
    ) -> WilcoxonTestResult:

        return self.wilcoxon_test(

            variable="Safety margin",

            baseline_attribute=(
                "baseline_safety_margin"
            ),

            adulis_attribute=(
                "adulis_safety_margin"
            ),
        )

    # --------------------------------------------------
    # String representation
    # --------------------------------------------------

    def __str__(
        self,
    ) -> str:

        return (
            "CampaignAssumptionAnalysis("
            "paired_scenarios=40)"
        )