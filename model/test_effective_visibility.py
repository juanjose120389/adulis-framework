# -*- coding: utf-8 -*-
"""
Created on Wed Sep  9 10:22:42 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Test EffectiveVisibilityModel.

This test validates the normalized relationship between:

    environmental visibility
    relative illumination
    effective visibility
"""

import sys
from pathlib import Path


# --------------------------------------------------
# Project root
# --------------------------------------------------

PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent
)

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(
        0,
        str(PROJECT_ROOT)
    )


from model.effective_visibility import (
    EffectiveVisibilityModel,
)


LINE = "=" * 90
SUBLINE = "-" * 90


def main() -> None:

    print()
    print(LINE)
    print(
        "ADULIS EFFECTIVE VISIBILITY MODEL TEST"
    )
    print(LINE)

    model = EffectiveVisibilityModel()

    reference = (
        model.reference_illumination
    )

    print()
    print(
        f"Reference illumination: "
        f"{reference:.8f}"
    )

    # --------------------------------------------------
    # Test scenarios
    # --------------------------------------------------

    tests = [

        (
            "Reference illumination",
            100.0,
            reference,
            1.0,
            100.0,
        ),

        (
            "Above reference",
            100.0,
            reference * 1.50,
            1.0,
            100.0,
        ),

        (
            "75 percent illumination",
            100.0,
            reference * 0.75,
            0.75,
            75.0,
        ),

        (
            "50 percent illumination",
            100.0,
            reference * 0.50,
            0.50,
            50.0,
        ),

        (
            "25 percent illumination",
            100.0,
            reference * 0.25,
            0.25,
            25.0,
        ),

        (
            "No illumination",
            100.0,
            0.0,
            0.0,
            0.0,
        ),

        (
            "Fog + reference illumination",
            60.0,
            reference,
            1.0,
            60.0,
        ),

        (
            "Fog + 50 percent illumination",
            60.0,
            reference * 0.50,
            0.50,
            30.0,
        ),

    ]

    print()
    print(LINE)
    print(
        "NORMALIZED EFFECTIVE VISIBILITY"
    )
    print(LINE)

    print(
        f"{'TEST':<34}"
        f"{'ENV VIS':>12}"
        f"{'ILLUMINATION':>16}"
        f"{'FACTOR':>12}"
        f"{'EFF VIS':>12}"
    )

    print(SUBLINE)

    for (
        name,
        environmental_visibility,
        illumination,
        expected_factor,
        expected_visibility,
    ) in tests:

        factor = (
            model.illumination_factor(
                illumination
            )
        )

        effective_visibility = (
            model.calculate(
                environmental_visibility=(
                    environmental_visibility
                ),
                illumination=illumination,
            )
        )

        print(
            f"{name:<34}"
            f"{environmental_visibility:>12.2f}"
            f"{illumination:>16.8f}"
            f"{factor:>12.4f}"
            f"{effective_visibility:>12.2f}"
        )

        if abs(
            factor
            - expected_factor
        ) > 1e-9:

            raise AssertionError(
                f"{name}: unexpected "
                "illumination factor."
            )

        if abs(
            effective_visibility
            - expected_visibility
        ) > 1e-9:

            raise AssertionError(
                f"{name}: unexpected "
                "effective visibility."
            )

    # --------------------------------------------------
    # Approximate E03 average values
    # --------------------------------------------------

    print()
    print(LINE)
    print(
        "E03 AVERAGE-VALUE EXAMPLE"
    )
    print(LINE)

    baseline_illumination = (
        0.007022
    )

    adulis_illumination = (
        0.006567
    )

    environmental_visibility = (
        100.0
    )

    baseline_factor = (
        model.illumination_factor(
            baseline_illumination
        )
    )

    adulis_factor = (
        model.illumination_factor(
            adulis_illumination
        )
    )

    baseline_visibility = (
        model.calculate(
            environmental_visibility=(
                environmental_visibility
            ),
            illumination=(
                baseline_illumination
            ),
        )
    )

    adulis_visibility = (
        model.calculate(
            environmental_visibility=(
                environmental_visibility
            ),
            illumination=(
                adulis_illumination
            ),
        )
    )

    print(
        f"Environmental visibility: "
        f"{environmental_visibility:.2f} m"
    )

    print()

    print(
        f"Baseline illumination: "
        f"{baseline_illumination:.6f}"
    )

    print(
        f"Baseline illumination factor: "
        f"{baseline_factor:.4f}"
    )

    print(
        f"Baseline effective visibility: "
        f"{baseline_visibility:.2f} m"
    )

    print()

    print(
        f"ADULIS illumination: "
        f"{adulis_illumination:.6f}"
    )

    print(
        f"ADULIS illumination factor: "
        f"{adulis_factor:.4f}"
    )

    print(
        f"ADULIS effective visibility: "
        f"{adulis_visibility:.2f} m"
    )

    print()

    print(
        f"Effective visibility difference "
        f"(ADULIS - Baseline): "
        f"{adulis_visibility - baseline_visibility:.2f} m"
    )

    # --------------------------------------------------
    # Validation
    # --------------------------------------------------

    print()
    print(LINE)
    print(
        "VALIDATION"
    )
    print(LINE)

    print(
        "Reference illumination factor: PASSED"
    )

    print(
        "Maximum factor limitation: PASSED"
    )

    print(
        "Low illumination response: PASSED"
    )

    print(
        "Environmental visibility interaction: PASSED"
    )

    print(
        "Zero illumination behavior: PASSED"
    )

    print()

    print(
        "Test completed successfully."
    )


if __name__ == "__main__":
    main()