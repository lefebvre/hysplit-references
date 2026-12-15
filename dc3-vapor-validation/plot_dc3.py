#!/usr/bin/env python3
"""Plot observed ranges and modeled DC3 gas scavenging by storm and species."""

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from dc3 import SPECIES, optional_number, read_csv


CASE_LABELS = {
    "oklahoma": "Oklahoma, May 29–30",
    "alabama": "Alabama, May 21",
    "colorado_june_6": "Colorado, June 6–7",
    "colorado_southern_june_22": "Colorado south, June 22–23",
}
GAS_LABELS = {"H2O2": "Hydrogen peroxide", "HNO3": "Nitric acid"}


def plot(rows, output, title):
    panels = [gas for gas in SPECIES if any(row["species"] == gas for row in rows)]
    if not panels:
        raise ValueError("score file contains no supported vapour results")
    cases = [case for case in CASE_LABELS if any(row["case"] == case for row in rows)]
    runs = list(dict.fromkeys(row["run"] for row in rows))
    palette = plt.get_cmap("tab10").colors
    colors = {run: palette[i % len(palette)] for i, run in enumerate(runs)}
    markers = ("o", "s", "^", "D", "v", "P")
    marks = {run: markers[i % len(markers)] for i, run in enumerate(runs)}
    offsets = {run: (i - (len(runs) - 1) / 2) * min(0.20, 0.70 / len(runs)) for i, run in enumerate(runs)}

    fig, axes = plt.subplots(
        1, len(panels), sharex=True, sharey=True, squeeze=False,
        figsize=(4.1 * len(panels) + 2.4, max(3.6, 0.8 * len(cases) + 2.1)),
        layout="constrained",
    )
    fig.suptitle(title, fontsize=15, x=0.5)
    for ax, gas in zip(axes[0], panels):
        ax.set_title(GAS_LABELS[gas], fontsize=11, weight="bold")
        for i, case in enumerate(cases):
            event = [row for row in rows if row["case"] == case and row["species"] == gas]
            if not event:
                continue
            target = float(event[0]["observed_scavenging_pct"])
            band = optional_number(event[0]["reported_uncertainty_pp"])
            if band is not None:
                ax.fill_betweenx([i - 0.43, i + 0.43], target - band, target + band, color="#d8dee7", lw=0)
            ax.vlines(target, i - 0.43, i + 0.43, color="#465366", lw=1.4)
            for row in event:
                name = row["run"]
                ax.errorbar(
                    float(row["scavenging_pct"]), i + offsets[name],
                    xerr=optional_number(row["model_uncertainty_pp"]), fmt=marks[name],
                    color=colors[name], ecolor=colors[name], linewidth=1.2, markersize=5, capsize=3,
                )
        ax.set_yticks(range(len(cases)), [CASE_LABELS[case] for case in cases])
        ax.set_ylim(len(cases) - 0.5, -0.5)
        ax.set_xlabel("Scavenging efficiency (%)")
        ax.axvline(100, color="#8591a0", linestyle="--", lw=0.8)
        ax.grid(axis="x", color="#e8ecf2", linewidth=0.75)
        ax.set_axisbelow(True)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
    has_band = any(row["reported_uncertainty_pp"] for row in rows)
    target_label = "Observed target and uncertainty" if has_band else "Matched observed target"
    handles = [Line2D([0], [0], color="#465366", linewidth=4, label=target_label)]
    handles.extend(
        Line2D([0], [0], color=colors[run], marker=marks[run], linewidth=1, label=run) for run in runs
    )
    fig.legend(handles=handles, loc="outside lower center", ncols=min(4, len(handles)), frameon=False)
    fig.savefig(output, dpi=180)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scores", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--title", default="DC3 soluble-vapour scavenging")
    args = parser.parse_args()
    plot(list(read_csv(args.scores)), args.output, args.title)


if __name__ == "__main__":
    main()
