"""Confirmatory campaign for the communication-aware ADULIS study.

The design tests four pre-registered-style hypotheses across geometry and
movement families.  Stochastic packet loss is repeated with independent seeds;
deterministic comparisons use scenario as the experimental block.
"""

from csv import DictWriter
from dataclasses import replace
from pathlib import Path

from control.adulis_controller import ADULISController
from control.communication_aware_adulis_controller import (
    CommunicationAwareADULISController,
)
from experiments.experiment import Experiment
from experiments.experiment_definitions import get_experiment_definition
from model.variable_speed_profile import VariableSpeedProfile


RESULTS_DIR = Path(__file__).with_name("communication_confirmatory_results")
RESULTS_FILE = RESULTS_DIR / "confirmatory_raw.csv"
SEEDS = (1103, 2207, 3301, 4409, 5519)


class ProfileExperiment(Experiment):
    """Experiment with an optional signed-speed profile per user."""

    profiles: list[list[tuple[float, float, float]]] | None = None
    directions: list[int] | None = None

    def build_simulation(self):
        simulation = super().build_simulation()
        if self.profiles:
            for user, intervals in zip(simulation.users, self.profiles):
                user.movement_profile = VariableSpeedProfile(intervals=intervals)
        if self.directions:
            for user, direction in zip(simulation.users, self.directions):
                user.direction = direction
        return simulation


def scenario_catalog() -> list[dict]:
    base = get_experiment_definition("E03")
    duration = base["config"].duration
    return [
        {"id": "N30", "family": "geometry", "name": "Nominal 30 m", "config": base["config"]},
        {
            "id": "D15", "family": "geometry", "name": "Dense 15 m",
            "config": replace(base["config"], number_of_streetlights=40, streetlight_spacing=15.0),
        },
        {
            "id": "S45", "family": "geometry", "name": "Sparse 45 m",
            "config": replace(base["config"], number_of_streetlights=14, streetlight_spacing=45.0),
        },
        {
            "id": "VAR", "family": "movement", "name": "Variable speed",
            "config": replace(base["config"], movement_profile_type="variable"),
        },
        {
            "id": "STOP", "family": "movement", "name": "Stop and restart",
            "config": replace(base["config"], number_of_users=1),
            "profiles": [[(0.0, 20.0, 1.4), (20.0, 30.0, 0.0), (30.0, duration, 1.4)]],
        },
        {
            "id": "REV", "family": "movement", "name": "Direction reversal",
            "config": replace(base["config"], number_of_users=1),
            "profiles": [[(0.0, 25.0, 1.4), (25.0, duration, -1.4)]],
        },
        {
            "id": "OPP", "family": "movement", "name": "Opposing users",
            "config": base["config"], "directions": [1, -1],
        },
        {
            "id": "SLOW", "family": "movement", "name": "Two slow users",
            "config": replace(base["config"], user_speed=0.8),
        },
        {
            "id": "FAST", "family": "movement", "name": "Two fast users",
            "config": replace(base["config"], user_speed=2.0),
        },
        {
            "id": "U3", "family": "demand", "name": "Three-user demand",
            "config": replace(base["config"], number_of_users=3),
        },
        {
            "id": "U5", "family": "demand", "name": "Five-user demand",
            "config": replace(base["config"], number_of_users=5),
        },
        {
            "id": "D15VAR", "family": "combined", "name": "Dense variable-speed",
            "config": replace(base["config"], number_of_streetlights=40,
                              streetlight_spacing=15.0, movement_profile_type="variable"),
        },
        {
            "id": "S45VAR", "family": "combined", "name": "Sparse variable-speed",
            "config": replace(base["config"], number_of_streetlights=14,
                              streetlight_spacing=45.0, movement_profile_type="variable"),
        },
    ]


def controller_for(case: dict):
    if case["policy"] == "ideal-global":
        return ADULISController()
    return CommunicationAwareADULISController(
        neighbor_count=case["neighbors"],
        periodic_interval=case.get("periodic_interval"),
        latency_seconds=case["latency_s"],
        packet_loss_probability=case["packet_loss"],
        event_position_delta=5.0,
        message_ttl=case.get("message_ttl", 30.0),
        random_seed=case["seed"],
        outage_start=case.get("outage_start"),
        outage_end=case.get("outage_end"),
    )


def cases() -> list[dict]:
    output = [
        {"id": "IDEAL", "test": "benchmark", "policy": "ideal-global", "neighbors": -1,
         "latency_s": 0.0, "packet_loss": 0.0, "seed": 0},
        {"id": "LOCAL", "test": "H1", "policy": "local", "neighbors": 0,
         "latency_s": 0.0, "packet_loss": 0.0, "seed": 0},
    ]
    # H1/H2: bounded scope under ideal communication.
    for neighbors in (1, 2, 4):
        output.append({"id": f"EV-K{neighbors}", "test": "H1-H2", "policy": "event",
                       "neighbors": neighbors, "latency_s": 0.0, "packet_loss": 0.0, "seed": 0})
    # H4: degradation surface, with independent seeds where loss is stochastic.
    for latency in (0.0, 1.0, 2.0):
        for loss in (0.0, 0.10, 0.20):
            if latency == 0.0 and loss == 0.0:
                continue
            for seed in (SEEDS if loss else (0,)):
                output.append({"id": f"EV-NET-L{latency:g}-P{int(loss*100):02d}-S{seed}",
                               "test": "H4", "policy": "event", "neighbors": 1,
                               "latency_s": latency, "packet_loss": loss, "seed": seed})
    # H3: periodic reference under nominal and representative impaired links.
    for policy, periodic in (("event", None), ("periodic", 1.0)):
        for latency, loss in ((0.0, 0.0), (1.0, 0.10)):
            for seed in (SEEDS if loss else (0,)):
                output.append({"id": f"{policy.upper()}-CMP-L{latency:g}-P{int(loss*100):02d}-S{seed}",
                               "test": "H3", "policy": policy, "neighbors": 1,
                               "latency_s": latency, "packet_loss": loss, "seed": seed,
                               "periodic_interval": periodic})
    for ttl in (5.0, 30.0):
        for duration in (10.0, 20.0, 30.0):
            start = (60.0 - duration) / 2.0
            end = start + duration
            output.append({
                "id": f"EV-BLACKOUT-D{int(duration)}-TTL{int(ttl)}",
                "test": "H4-blackout", "policy": "event", "neighbors": 1,
                "latency_s": 0.0, "packet_loss": 0.0, "seed": 0,
                "outage_start": start, "outage_end": end, "message_ttl": ttl,
            })
    return output


def run_one(scenario: dict, case: dict) -> dict:
    controller = controller_for(case)
    experiment = ProfileExperiment(
        experiment_id=f"{scenario['id']}-{case['id']}", name=scenario["name"],
        description="Communication-aware ADULIS confirmatory campaign.",
        config=scenario["config"], controller=controller,
    )
    experiment.profiles = scenario.get("profiles")
    experiment.directions = scenario.get("directions")
    result = experiment.run()
    metrics = result.metrics
    observations = sum(len(step) for step in result.history.user_states)
    critical = metrics.safety["critical_visibility_events"]
    communication = {
        "messages_sent": 0.0, "messages_delivered": 0.0, "messages_lost": 0.0,
        "messages_expired_before_delivery": 0.0, "mean_delivery_delay_s": 0.0,
        "messages_blocked_by_outage": 0.0,
        "communicated_decision_ratio": 0.0, "fallback_decisions": 0.0,
        "stale_messages_removed": 0.0,
    }
    if isinstance(controller, CommunicationAwareADULISController):
        communication.update(controller.communication_metrics())
    return {
        "scenario_id": scenario["id"], "scenario_family": scenario["family"],
        "scenario_name": scenario["name"], "strategy_id": case["id"],
        "hypothesis_test": case["test"], "message_policy": case["policy"],
        "neighbor_count": case["neighbors"], "latency_s": case["latency_s"],
        "packet_loss": case["packet_loss"], "seed": case["seed"],
        "outage_start": case.get("outage_start", ""),
        "outage_end": case.get("outage_end", ""),
        "message_ttl": case.get("message_ttl", 30.0),
        "spacing_m": scenario["config"].streetlight_spacing,
        "movement_profile": scenario["id"],
        "energy_Wh": metrics.energy["total_energy_Wh"],
        "reference_attainment_pct": metrics.illumination["reference_compliance_percentage"],
        "average_margin_m": metrics.safety["average_safety_margin"],
        "critical_events_pct": critical / observations * 100.0 if observations else 0.0,
        **communication,
    }


def main() -> None:
    rows = [run_one(scenario, case) for scenario in scenario_catalog() for case in cases()]
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    with RESULTS_FILE.open("w", newline="", encoding="utf-8") as stream:
        writer = DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} confirmatory runs to {RESULTS_FILE}")


if __name__ == "__main__":
    main()
