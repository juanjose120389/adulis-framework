# -*- coding: utf-8 -*-
"""
Created on Wed Sep  9 20:30:24 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Validation of the ADULIS relative illumination reference.
"""

from model.illumination_reference import (
    calculate_reference_illumination,
    DEFAULT_REFERENCE_ILLUMINATION,
)


def main() -> None:

    expected_value = 0.00788257

    calculated_value = (
        calculate_reference_illumination()
    )

    print()
    print(
        "Calculated reference illumination:"
    )
    print(
        calculated_value
    )

    print()
    print(
        "Rounded reference illumination:"
    )
    print(
        round(
            calculated_value,
            8,
        )
    )

    print()
    print(
        "Expected historical value:"
    )
    print(
        expected_value
    )

    print()
    print(
        "Default reference illumination:"
    )
    print(
        DEFAULT_REFERENCE_ILLUMINATION
    )

    assert (
        round(
            calculated_value,
            8,
        )
        == expected_value
    )

    print()
    print(
        "VALIDATION: PASSED"
    )


if __name__ == "__main__":
    main()
