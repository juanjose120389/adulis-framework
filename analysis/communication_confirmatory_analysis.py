"""Statistical analysis and figures for the confirmatory communication study."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import rankdata, wilcoxon


RESULTS_DIR = Path(__file__).with_name("communication_confirmatory_results")
RAW_FILE = RESULTS_DIR / "confirmatory_raw.csv"


def bootstrap_mean_ci(values, seed=20260922, repetitions=10000):
    values = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    samples = rng.choice(values, size=(repetitions, len(values)), replace=True).mean(axis=1)
    return np.quantile(samples, [0.025, 0.975])


def paired_test(a, b):
    differences = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    nonzero = differences[differences != 0]
    if not len(nonzero):
        return 0.0, 1.0, 0.0
    statistic, p_value = wilcoxon(nonzero, alternative="two-sided", method="auto")
    ranks = rankdata(abs(nonzero))
    rank_biserial = (
        ranks[nonzero > 0].sum() - ranks[nonzero < 0].sum()
    ) / ranks.sum()
    return float(statistic), float(p_value), float(rank_biserial)


def paired_rows(frame, left_query, right_query, metric, keys=("scenario_id",)):
    left = frame.query(left_query)[list(keys) + [metric]].rename(columns={metric: "left"})
    right = frame.query(right_query)[list(keys) + [metric]].rename(columns={metric: "right"})
    return left.merge(right, on=list(keys), validate="one_to_one")


def add_result(results, hypothesis, contrast, metric, pairs):
    differences = pairs["left"] - pairs["right"]
    low, high = bootstrap_mean_ci(differences)
    statistic, p_value, effect = paired_test(pairs["left"], pairs["right"])
    results.append({
        "hypothesis": hypothesis, "contrast": contrast, "metric": metric,
        "n_pairs": len(pairs), "left_mean": pairs["left"].mean(),
        "right_mean": pairs["right"].mean(), "mean_difference": differences.mean(),
        "difference_ci95_low": low, "difference_ci95_high": high,
        "wilcoxon_W": statistic, "p_value_unadjusted": p_value,
        "rank_biserial": effect,
    })


def hypothesis_tests(frame):
    results = []
    for metric in ("reference_attainment_pct", "energy_Wh"):
        pairs = paired_rows(frame, "strategy_id == 'EV-K1'", "strategy_id == 'LOCAL'", metric)
        add_result(results, "H1", "Event K1 minus local-only", metric, pairs)
    for metric in ("reference_attainment_pct", "messages_sent"):
        pairs = paired_rows(frame, "strategy_id == 'EV-K4'", "strategy_id == 'EV-K1'", metric)
        add_result(results, "H2", "Event K4 minus event K1", metric, pairs)
    for metric in ("reference_attainment_pct", "messages_sent"):
        pairs = paired_rows(
            frame,
            "strategy_id == 'EVENT-CMP-L0-P00-S0'",
            "strategy_id == 'PERIODIC-CMP-L0-P00-S0'",
            metric,
        )
        add_result(results, "H3", "Event minus periodic (nominal)", metric, pairs)

    # H4 uses the mean over packet-loss seeds for every scenario/network state,
    # avoiding treatment of repeated seeds as independent scenario evidence.
    impaired = frame.query("hypothesis_test == 'H4'").copy()
    impaired["network_state"] = (
        "L" + impaired["latency_s"].astype(str) + "-P" + impaired["packet_loss"].astype(str)
    )
    impaired = impaired.groupby(["scenario_id", "network_state"], as_index=False)[
        ["reference_attainment_pct", "messages_delivered"]
    ].mean()
    impaired = impaired.groupby("scenario_id", as_index=False)[
        ["reference_attainment_pct", "messages_delivered"]
    ].mean()
    ideal = frame.query("strategy_id == 'EV-K1'")[["scenario_id", "reference_attainment_pct"]]
    ideal = ideal.rename(columns={"reference_attainment_pct": "ideal"})
    joined = impaired.merge(ideal, on="scenario_id")
    h4_pairs = pd.DataFrame({"left": joined["reference_attainment_pct"], "right": joined["ideal"]})
    add_result(results, "H4", "Impaired event K1 minus nominal event K1", "reference_attainment_pct", h4_pairs)
    blackout_pairs = paired_rows(
        frame,
        "strategy_id == 'EV-BLACKOUT-D30-TTL5'",
        "strategy_id == 'EV-K1'",
        "reference_attainment_pct",
    )
    add_result(
        results,
        "H4-blackout",
        "Thirty-second blackout (TTL 5 s) minus nominal event K1",
        "reference_attainment_pct",
        blackout_pairs,
    )
    output = pd.DataFrame(results)
    order = np.argsort(output["p_value_unadjusted"].to_numpy())
    adjusted_sorted = []
    running = 0.0
    count = len(output)
    for rank, index in enumerate(order):
        candidate = min(1.0, (count - rank) * output.loc[index, "p_value_unadjusted"])
        running = max(running, candidate)
        adjusted_sorted.append(running)
    adjusted = np.empty(count)
    for index, value in zip(order, adjusted_sorted):
        adjusted[index] = value
    output["p_value_holm"] = adjusted
    output["holm_significant_0_05"] = output["p_value_holm"] < 0.05
    output.to_csv(RESULTS_DIR / "hypothesis_tests.csv", index=False)
    return output


def summaries(frame):
    summary = frame.groupby(
        ["hypothesis_test", "message_policy", "neighbor_count", "latency_s", "packet_loss"],
        as_index=False,
    ).agg(
        runs=("scenario_id", "size"),
        energy_Wh_mean=("energy_Wh", "mean"),
        reference_attainment_pct_mean=("reference_attainment_pct", "mean"),
        critical_events_pct_mean=("critical_events_pct", "mean"),
        messages_sent_mean=("messages_sent", "mean"),
        messages_delivered_mean=("messages_delivered", "mean"),
    )
    summary.to_csv(RESULTS_DIR / "confirmatory_summary.csv", index=False)

    # Parametric radio-cost sensitivity; it is deliberately not a hardware claim.
    sensitivity = frame.query("messages_sent > 0").copy()
    for cost_mj in (0.1, 1.0, 10.0):
        column = f"communication_energy_Wh_at_{cost_mj:g}mJ"
        sensitivity[column] = sensitivity["messages_sent"] * cost_mj / 3_600_000.0
        sensitivity[f"overhead_pct_at_{cost_mj:g}mJ"] = 100 * sensitivity[column] / sensitivity["energy_Wh"]
    sensitivity.to_csv(RESULTS_DIR / "communication_energy_sensitivity.csv", index=False)


def figures(frame):
    fig, axes = plt.subplots(2, 2, figsize=(11.2, 8.0))

    scope = frame.query("strategy_id in ['LOCAL', 'EV-K1', 'EV-K2', 'EV-K4']")
    labels = ["Local", "K=1", "K=2", "K=4"]
    ids = ["LOCAL", "EV-K1", "EV-K2", "EV-K4"]
    service = [scope.query("strategy_id == @key")["reference_attainment_pct"].mean() for key in ids]
    messages = [scope.query("strategy_id == @key")["messages_sent"].mean() for key in ids]
    axis = axes[0, 0]
    axis.plot(labels, service, marker="o", color="#1769aa", linewidth=2)
    axis.set_ylabel("Reference attainment (%)")
    twin = axis.twinx()
    twin.bar(labels, messages, color="#ef6c00", alpha=0.25)
    twin.set_ylabel("Messages sent")
    axis.set_title("A. Neighborhood scope")

    network = frame.query("hypothesis_test == 'H4'").groupby(
        ["latency_s", "packet_loss"], as_index=False
    )["reference_attainment_pct"].mean()
    axis = axes[0, 1]
    for loss, group in network.groupby("packet_loss"):
        axis.plot(group["latency_s"], group["reference_attainment_pct"], marker="o",
                  label=f"Loss {loss:.0%}")
    axis.set_xlabel("Latency (s)")
    axis.set_ylabel("Reference attainment (%)")
    axis.set_title("B. Network degradation")
    axis.legend(frameon=False)

    comparison = frame.query(
        "strategy_id in ['EVENT-CMP-L0-P00-S0', 'PERIODIC-CMP-L0-P00-S0']"
    ).groupby("message_policy", as_index=False).agg(
        service=("reference_attainment_pct", "mean"), messages=("messages_sent", "mean")
    )
    axis = axes[1, 0]
    x = np.arange(len(comparison))
    axis.bar(x - 0.18, comparison["service"], 0.36, color="#2a9d8f")
    axis.set_xticks(x, comparison["message_policy"].str.title())
    axis.set_ylabel("Reference attainment (%)")
    twin = axis.twinx()
    twin.bar(x + 0.18, comparison["messages"], 0.36, color="#e9c46a")
    twin.set_ylabel("Messages sent")
    axis.set_title("C. Event vs periodic")

    geometry = frame.query("strategy_id == 'EV-K1' and scenario_family == 'geometry'")
    axis = axes[1, 1]
    axis.scatter(geometry["messages_sent"], geometry["reference_attainment_pct"], s=75, color="#6a4c93")
    for row in geometry.itertuples():
        axis.annotate(row.scenario_id, (row.messages_sent, row.reference_attainment_pct), xytext=(4, 4),
                      textcoords="offset points")
    axis.set_xlabel("Messages sent")
    axis.set_ylabel("Reference attainment (%)")
    axis.set_title("D. Geometry sensitivity")

    for axis in axes.flat:
        axis.grid(axis="y", alpha=0.2)
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "Figure_confirmatory_overview.png", dpi=300)
    fig.savefig(RESULTS_DIR / "Figure_confirmatory_overview.pdf")
    plt.close(fig)

    blackout = paired_rows(
        frame,
        "strategy_id == 'EV-BLACKOUT-D30-TTL5'",
        "strategy_id == 'EV-K1'",
        "reference_attainment_pct",
    )
    blackout["change"] = blackout["left"] - blackout["right"]
    blackout = blackout.sort_values("change")
    fig, axis = plt.subplots(figsize=(8.2, 4.8))
    colors = np.where(blackout["change"] < 0, "#c44e52", "#4c956c")
    axis.bar(blackout["scenario_id"], blackout["change"], color=colors)
    axis.axhline(0, color="#333333", linewidth=0.8)
    axis.set_ylabel("Change in reference attainment (percentage points)")
    axis.set_xlabel("Scenario block")
    axis.set_title("Thirty-second blackout (TTL 5 s) versus nominal K=1 exchange")
    axis.tick_params(axis="x", rotation=45)
    axis.grid(axis="y", alpha=0.2)
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "Figure_blackout_robustness.png", dpi=300)
    fig.savefig(RESULTS_DIR / "Figure_blackout_robustness.pdf")
    plt.close(fig)

    blackout_grid = frame.query("hypothesis_test == 'H4-blackout'").copy()
    blackout_grid["duration_s"] = blackout_grid["outage_end"] - blackout_grid["outage_start"]
    baseline = frame.query("strategy_id == 'EV-K1'")[["scenario_id", "reference_attainment_pct"]]
    baseline = baseline.rename(columns={"reference_attainment_pct": "baseline"})
    blackout_grid = blackout_grid.merge(baseline, on="scenario_id")
    blackout_grid["change"] = blackout_grid["reference_attainment_pct"] - blackout_grid["baseline"]
    surface = blackout_grid.groupby(["message_ttl", "duration_s"])["change"].mean().unstack()
    fig, axis = plt.subplots(figsize=(6.8, 3.8))
    image = axis.imshow(surface.values, cmap="RdYlGn", aspect="auto", vmin=surface.values.min(), vmax=0)
    axis.set_xticks(range(len(surface.columns)), [f"{value:g}" for value in surface.columns])
    axis.set_yticks(range(len(surface.index)), [f"{value:g}" for value in surface.index])
    axis.set_xlabel("Blackout duration (s)")
    axis.set_ylabel("Message TTL (s)")
    axis.set_title("Mean change in reference attainment")
    for row in range(surface.shape[0]):
        for column in range(surface.shape[1]):
            axis.text(column, row, f"{surface.iloc[row, column]:.2f}", ha="center", va="center")
    fig.colorbar(image, ax=axis, label="Percentage-point change")
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "Figure_blackout_ttl_surface.png", dpi=300)
    fig.savefig(RESULTS_DIR / "Figure_blackout_ttl_surface.pdf")
    plt.close(fig)


def main():
    frame = pd.read_csv(RAW_FILE)
    summaries(frame)
    tests = hypothesis_tests(frame)
    figures(frame)
    print(tests.to_string(index=False))


if __name__ == "__main__":
    main()
