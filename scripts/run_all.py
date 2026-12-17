"""Run the complete reproducibility workflow for ADULIS.

The workflow regenerates the base, contextual, communication, and ROC-derived
results from the project root. Generated files are intentionally ignored by
Git; compact reference outputs are kept in ``reference_results``.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent


COMMANDS = (
    ("Base campaign (40 scenarios x 2 strategies)",
     (sys.executable, "experiments/test_full_campaign.py")),
    ("Contextual campaign (6 scenarios x 5 strategies)",
     (sys.executable, "test/test_context_full_campaign.py")),
    ("Communication campaign (715 runs)",
     (sys.executable, "-m", "analysis.communication_confirmatory_campaign")),
    ("Communication statistical analysis",
     (sys.executable, "-m", "analysis.communication_confirmatory_analysis")),
    ("ROC operating-point calibration",
     (sys.executable, "-m", "analysis.roc_operating_point_analysis",
      "results/E10/E10-BL.json")),
    ("ROC calibration and transfer",
     (sys.executable, "-m", "analysis.roc_generalization_analysis",
      "--project-root", ".")),
    ("ROC predictive generalization panel",
     (sys.executable, "-m", "analysis.roc_predictive_generalization_analysis",
      "--project-root", ".")),
    ("ROC-to-control replay",
     (sys.executable, "-m", "analysis.roc_control_replay_analysis",
      "--project-root", ".")),
    ("ROC trajectory-stress campaign",
     (sys.executable, "-m", "analysis.roc_trajectory_stress_analysis")),
)


def main() -> None:
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(PROJECT_ROOT)

    for index, (label, command) in enumerate(COMMANDS, start=1):
        print("\n" + "=" * 78)
        print(f"[{index}/{len(COMMANDS)}] {label}")
        print("=" * 78)
        subprocess.run(
            command,
            cwd=PROJECT_ROOT,
            env=environment,
            check=True,
        )

    print("\nADULIS reproducibility workflow completed successfully.")


if __name__ == "__main__":
    main()
