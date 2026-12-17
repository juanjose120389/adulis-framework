# -*- coding: utf-8 -*-
"""
Created on Thu Sep 10 09:24:12 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Validation of the Context-Aware ADULIS
experimental catalog.
"""

from experiments.context_experiment_catalog import (
    ContextExperimentCatalog,
)

from control.context_aware_adulis_controller import (
    ContextAwareADULISController,
)


def test_context_catalog():

    catalog = ContextExperimentCatalog()

    assert catalog.validate()

    print()
    print(
        "Context-Aware ADULIS experimental catalog"
    )
    print(
        "Scenarios:",
        catalog.number_of_scenarios,
    )
    print(
        "Strategies:",
        catalog.number_of_strategies,
    )
    print(
        "Total runs:",
        catalog.number_of_runs,
    )

    print()
    print(
        "Environmental scenarios"
    )

    for scenario in catalog.get_all_scenarios():

        print(
            f"{scenario.scenario_id} | "
            f"{scenario.environment_name:22s} | "
            f"f_env = "
            f"{scenario.environment_visibility_factor:.2f}"
        )

    print()
    print(
        "Control strategies"
    )

    for strategy in catalog.get_all_strategies():

        print(
            f"{strategy.strategy_id:5s} | "
            f"{strategy.controller_type:8s} | "
            f"gamma = {strategy.gamma}"
        )

    print()
    print(
        "Context-dependent activation ranges"
    )

    for scenario in catalog.get_all_scenarios():

        factor = (
            scenario.environment_visibility_factor
        )

        values = []

        for gamma in [
            20.0,
            40.0,
            60.0,
        ]:

            controller = (
                ContextAwareADULISController(
                    environment_visibility_factor=(
                        factor
                    ),
                    gamma=gamma,
                )
            )

            values.append(
                controller.calculate_activation_range()
            )

        print(
            f"{scenario.scenario_id} | "
            f"f_env={factor:.2f} | "
            f"CTX20={values[0]:5.1f} m | "
            f"CTX40={values[1]:5.1f} m | "
            f"CTX60={values[2]:5.1f} m"
        )

    print()
    print(
        "Experimental run IDs"
    )

    for run in catalog.get_all_runs():

        print(
            run.experiment_id
        )

    print()
    print(
        "Context experimental catalog "
        "validation passed."
    )


if __name__ == "__main__":

    test_context_catalog()