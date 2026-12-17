# -*- coding: utf-8 -*-
"""
Created on Fri Sep  4 15:08:48 2026

@author: Administrador
"""

# -*- coding: utf-8 -*-
"""
Persistent storage for ADULIS experiment results.

Experiment results are stored as JSON files so that experimental
runs can be preserved, inspected, compared, and analyzed later.
"""

import json
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any

from experiments.experiment_result import ExperimentResult


class ExperimentResultStore:
    """
    Stores and retrieves experiment results in JSON format.

    Directory structure:

        results/
            E03/
                E03-BL.json
                E03-AD.json

    Parameters
    ----------
    root_directory:
        Root directory where experiment results are stored.
    """

    def __init__(
        self,
        root_directory: str | Path = "results",
    ) -> None:

        self.root_directory = Path(
            root_directory
        )

        self.root_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

    # ---------------------------------------------------------
    # Save
    # ---------------------------------------------------------

    def save(
        self,
        result: ExperimentResult,
    ) -> Path:
        """
        Save one experiment result as JSON.

        Returns
        -------
        Path
            Path of the generated JSON file.
        """

        experiment_id = result.experiment_id

        scenario_id = self._get_scenario_id(
            experiment_id
        )

        scenario_directory = (
            self.root_directory / scenario_id
        )

        scenario_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        output_path = (
            scenario_directory
            / f"{experiment_id}.json"
        )

        data = self._convert_to_json_compatible(
            result
        )

        with output_path.open(
            "w",
            encoding="utf-8",
        ) as file:

            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False,
            )

        return output_path

    # ---------------------------------------------------------
    # Load
    # ---------------------------------------------------------

    def load(
        self,
        experiment_id: str,
    ) -> dict[str, Any]:
        """
        Load an experiment result from JSON.

        Returns
        -------
        dict
            Stored experiment data.
        """

        scenario_id = self._get_scenario_id(
            experiment_id
        )

        file_path = (
            self.root_directory
            / scenario_id
            / f"{experiment_id}.json"
        )

        if not file_path.exists():

            raise FileNotFoundError(
                f"Experiment result not found: "
                f"{file_path}"
            )

        with file_path.open(
            "r",
            encoding="utf-8",
        ) as file:

            return json.load(file)

    # ---------------------------------------------------------
    # Exists
    # ---------------------------------------------------------

    def exists(
        self,
        experiment_id: str,
    ) -> bool:
        """
        Check whether an experiment result exists.
        """

        scenario_id = self._get_scenario_id(
            experiment_id
        )

        file_path = (
            self.root_directory
            / scenario_id
            / f"{experiment_id}.json"
        )

        return file_path.exists()

    # ---------------------------------------------------------
    # Delete
    # ---------------------------------------------------------

    def delete(
        self,
        experiment_id: str,
    ) -> None:
        """
        Delete one stored experiment result.
        """

        scenario_id = self._get_scenario_id(
            experiment_id
        )

        file_path = (
            self.root_directory
            / scenario_id
            / f"{experiment_id}.json"
        )

        if file_path.exists():

            file_path.unlink()

    # ---------------------------------------------------------
    # List
    # ---------------------------------------------------------

    def list_experiments(self) -> list[str]:
        """
        Return all stored experiment IDs.
        """

        if not self.root_directory.exists():
            return []

        experiment_ids = []

        for scenario_directory in sorted(
            self.root_directory.iterdir()
        ):

            if not scenario_directory.is_dir():
                continue

            for file_path in sorted(
                scenario_directory.glob("*.json")
            ):

                experiment_ids.append(
                    file_path.stem
                )

        return experiment_ids

    # ---------------------------------------------------------
    # JSON conversion
    # ---------------------------------------------------------

    def _convert_to_json_compatible(
        self,
        value: Any,
    ) -> Any:
        """
        Convert Python objects recursively into JSON-compatible
        values.
        """

        # None
        if value is None:
            return None

        # Primitive values
        if isinstance(
            value,
            (str, int, float, bool),
        ):
            return value

        # Dataclass
        if is_dataclass(value):

            return self._convert_to_json_compatible(
                asdict(value)
            )

        # Dictionary
        if isinstance(value, dict):

            return {
                str(key): self._convert_to_json_compatible(
                    item
                )
                for key, item in value.items()
            }

        # List / tuple
        if isinstance(
            value,
            (list, tuple),
        ):

            return [
                self._convert_to_json_compatible(
                    item
                )
                for item in value
            ]

        # Set
        if isinstance(value, set):

            return [
                self._convert_to_json_compatible(
                    item
                )
                for item in value
            ]

        # Objects with __dict__
        if hasattr(value, "__dict__"):

            return self._convert_to_json_compatible(
                vars(value)
            )

        # Fallback
        return str(value)

    # ---------------------------------------------------------
    # Scenario ID
    # ---------------------------------------------------------

    @staticmethod
    def _get_scenario_id(
        experiment_id: str,
    ) -> str:
        """
        Extract the scenario ID from an experiment ID.

        Examples
        --------
        E03-BL -> E03
        E03-AD -> E03
        E12-BL -> E12
        E12-AD -> E12
        """

        if "-" in experiment_id:

            return experiment_id.split(
                "-",
                maxsplit=1,
            )[0]

        return experiment_id