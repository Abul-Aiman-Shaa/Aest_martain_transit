"""
plot_bench_data.py

Ingests data/bench_coupling_log.csv (or a path given on the command line),
computes mean and standard deviation of RMS power across repeats for the
baseline_air and steel_backed conditions at each gap, fits a power-law decay
exponent to each condition, and plots the measured points with error bars
against the fitted curves.

Fit method: for each condition, rms_power_w = rms_voltage_v^2 / load_resistance_ohm
per row, averaged per gap. A power law P = a * gap_mm^b is fit by ordinary
least squares on ln(P) = ln(a) + b*ln(gap_mm), i.e. numpy.polyfit of degree 1
on the log-log data. This requires at least 2 distinct gap values with a
positive mean power; rows with mean power <= 0 are excluded from the fit
with a printed warning, since ln() is undefined there.

Usage:
    python3 scripts/plot_bench_data.py [path/to/bench_coupling_log.csv]

If the CSV has a header but zero data rows (the state it ships in), this
script reports that plainly and exits without producing a plot. It does not
fabricate rows to produce output.
"""

import sys
import csv
import math
from collections import defaultdict

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REQUIRED_COLUMNS = [
    "condition",
    "gap_mm",
    "load_resistance_ohm",
    "rms_voltage_v",
]

CONDITIONS = ["baseline_air", "steel_backed"]


def load_rows(csv_path):
    with open(csv_path, "r", newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(
                f"CSV at {csv_path} is missing required column(s): {missing}. "
                f"Found columns: {reader.fieldnames}"
            )
        rows = list(reader)
    return rows


def parse_float(value, field, row_index):
    try:
        return float(value)
    except (TypeError, ValueError):
        raise ValueError(
            f"Row {row_index}: could not parse '{field}' value {value!r} as a number."
        )


def compute_power_by_condition_gap(rows):
    """Returns {condition: {gap_mm: [rms_power_w, ...]}}."""
    data = {c: defaultdict(list) for c in CONDITIONS}
    for i, row in enumerate(rows):
        condition = (row.get("condition") or "").strip()
        if condition not in CONDITIONS:
            print(
                f"Row {i}: condition '{condition}' is not one of {CONDITIONS}; "
                f"skipping this row."
            )
            continue
        gap_mm = parse_float(row["gap_mm"], "gap_mm", i)
        r_load = parse_float(row["load_resistance_ohm"], "load_resistance_ohm", i)
        v_rms = parse_float(row["rms_voltage_v"], "rms_voltage_v", i)
        if r_load <= 0:
            raise ValueError(f"Row {i}: load_resistance_ohm must be positive, got {r_load}.")
        p_rms = (v_rms ** 2) / r_load
        data[condition][gap_mm].append(p_rms)
    return data


def summarize(data):
    """Returns {condition: {gap_mm: (mean_power_w, std_power_w, n)}}."""
    summary = {}
    for condition, by_gap in data.items():
        summary[condition] = {}
        for gap_mm, powers in by_gap.items():
            arr = np.array(powers, dtype=float)
            mean_p = float(np.mean(arr))
            std_p = float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0
            summary[condition][gap_mm] = (mean_p, std_p, len(arr))
    return summary


def fit_power_law(gaps_mm, mean_powers_w):
    """
    Fits P = a * gap_mm^b via least squares on ln(P) vs ln(gap_mm).
    Returns (a, b) or None if fewer than 2 usable (positive-power) points exist.
    """
    usable_gaps = []
    usable_logp = []
    for g, p in zip(gaps_mm, mean_powers_w):
        if p > 0 and g > 0:
            usable_gaps.append(math.log(g))
            usable_logp.append(math.log(p))
        else:
            print(
                f"Excluding gap_mm={g}, mean_power_w={p} from the power-law fit "
                f"(ln() requires a positive gap and a positive mean power)."
            )
    if len(usable_gaps) < 2:
        return None
    b, ln_a = np.polyfit(usable_gaps, usable_logp, 1)
    a = math.exp(ln_a)
    return a, b


def main():
    csv_path = sys.argv[1] if len(sys.argv) > 1 else "data/bench_coupling_log.csv"

    rows = load_rows(csv_path)
    if len(rows) == 0:
        print(f"{csv_path} has a header but zero data rows. No real bench data has been logged yet.")
        print("Run the measurement procedure in hardware_spec/bench_coupling_validation_kit.md, "
              "append real rows, then re-run this script.")
        return 0

    data = compute_power_by_condition_gap(rows)
    summary = summarize(data)

    fig, ax = plt.subplots(figsize=(7, 5))
    colors = {"baseline_air": "tab:blue", "steel_backed": "tab:orange"}
    any_plotted = False

    for condition in CONDITIONS:
        gap_power = summary.get(condition, {})
        if not gap_power:
            print(f"No rows found for condition '{condition}'. Skipping it in the plot.")
            continue
        gaps_sorted = sorted(gap_power.keys())
        means = [gap_power[g][0] for g in gaps_sorted]
        stds = [gap_power[g][1] for g in gaps_sorted]
        ns = [gap_power[g][2] for g in gaps_sorted]

        for g, n in zip(gaps_sorted, ns):
            if n < 5:
                print(
                    f"Warning: condition '{condition}', gap_mm={g} has only {n} repeat(s). "
                    f"The protocol in hardware_spec/bench_coupling_validation_kit.md calls for n>=5."
                )

        ax.errorbar(
            gaps_sorted, means, yerr=stds, fmt="o", color=colors[condition],
            label=f"{condition} (measured, mean +/- std)", capsize=3,
        )
        any_plotted = True

        fit = fit_power_law(gaps_sorted, means)
        if fit is not None:
            a, b = fit
            print(f"{condition}: fitted P = {a:.4g} * gap_mm^{b:.4g}")
            g_min, g_max = min(gaps_sorted), max(gaps_sorted)
            g_curve = np.linspace(g_min, g_max, 200)
            p_curve = a * np.power(g_curve, b)
            ax.plot(
                g_curve, p_curve, "--", color=colors[condition],
                label=f"{condition} fit: P = {a:.3g} * gap^{b:.3g}",
            )
        else:
            print(f"{condition}: not enough usable points to fit a power law.")

    if not any_plotted:
        print("No usable data for either condition. Nothing to plot.")
        return 0

    ax.set_xlabel("Air gap (mm)")
    ax.set_ylabel("RMS power into load (W)")
    ax.set_title("Bench coupling proxy: RMS power vs. gap")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)

    out_path = "docs/figures/bench_coupling_power_vs_gap.png"
    fig.tight_layout()
    fig.savefig(out_path, dpi=200)
    print(f"Saved {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
