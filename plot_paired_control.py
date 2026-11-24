"""Plot paired offline torque and closed-loop tracking RMSE from a CSV."""

import argparse
import csv
import math
from pathlib import Path
from statistics import median

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator


METRICS = (
    ("torque_rmse_nm", "Offline torque prediction", "Nm"),
    ("tracking_rmse_mrad", "Closed-loop tracking", "mrad"),
)


def read_pairs(path):
    cases = []
    differences = {metric: [] for metric, _, _ in METRICS}
    required = {"case"}
    for metric, _, _ in METRICS:
        required.update({f"baseline_{metric}", f"learned_{metric}"})

    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"Required CSV columns: {', '.join(sorted(required))}")
        for row in reader:
            case = (row["case"] or "").strip()
            if not case or case in cases:
                raise ValueError(f"Missing or duplicated case in row {reader.line_num}")
            cases.append(case)
            for metric, _, _ in METRICS:
                try:
                    baseline = float(row[f"baseline_{metric}"])
                    learned = float(row[f"learned_{metric}"])
                except (TypeError, ValueError) as error:
                    raise ValueError(f"{case}: expected numeric values for {metric}") from error
                if not all(math.isfinite(value) and value >= 0 for value in (baseline, learned)):
                    raise ValueError(f"{case}: expected finite, nonnegative values for {metric}")
                differences[metric].append(learned - baseline)
    if not cases:
        raise ValueError("No paired conditions were found")
    return cases, differences


def plot_pairs(cases, differences, output_path):
    row_positions = list(range(len(cases)))
    ink, muted, improved, increased = "#1d3445", "#667d88", "#057d7e", "#9c4f28"
    figure, axes = plt.subplots(
        1, 2, sharey=True, figsize=(9.2, 1.8 + 0.29 * len(cases)), layout="constrained"
    )
    figure.suptitle("Paired comparison · synthetic robot trials", x=0.02, ha="left", color=ink)
    for axis, (metric, title, unit) in zip(axes, METRICS):
        values = differences[metric]
        axis.axvline(0, color=muted, linewidth=1)
        axis.hlines(row_positions, 0, values, color="#abbcc1", linewidth=1.7)
        for row, difference in zip(row_positions, values):
            if difference < 0:
                color, marker = improved, "<"
            elif difference > 0:
                color, marker = increased, ">"
            else:
                color, marker = muted, "o"
            axis.scatter(difference, row, marker=marker, s=49, c=color, zorder=3)
        span = max(abs(value) for value in values) or 1
        axis.set_xlim(-1.2 * span, 1.2 * span)
        axis.set_title(title, loc="left", weight="bold", color=ink)
        axis.set_xlabel(f"Learned − baseline RMSE ({unit})", color=ink)
        axis.spines[["top", "right", "left"]].set_visible(False)
        axis.spines["bottom"].set_color("#abbcc1")
        axis.tick_params(length=0, pad=5, colors=ink)
        axis.xaxis.set_major_locator(MaxNLocator(nbins=5))
        axis.grid(axis="x", color="#e1e8eb", linewidth=0.7)
        axis.set_axisbelow(True)
    axes[0].set_yticks(row_positions, cases)
    axes[0].set_ylim(len(cases) - 0.45, -0.55)
    figure.savefig(output_path, dpi=220, facecolor="white")
    plt.close(figure)


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_csv", nargs="?", type=Path, default=here / "paired_control_metrics.csv")
    parser.add_argument("--output", type=Path, default=here / "paired_control.png")
    args = parser.parse_args()
    cases, differences = read_pairs(args.input_csv)
    plot_pairs(cases, differences, args.output)
    for metric, title, unit in METRICS:
        values = differences[metric]
        print(
            f"{title}: n={len(values)}, lower={sum(value < 0 for value in values)}, "
            f"equal={values.count(0)}, higher={sum(value > 0 for value in values)}, "
            f"median paired difference={median(values):g} {unit}"
        )
