"""Generate the README figure from pooled out-of-fold results."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

m = pd.read_csv("reports/metrics.csv").set_index(["view", "model", "split"])
fig, ax = plt.subplots(figsize=(11, 5.5))
fig.subplots_adjust(left=0.26, right=0.91, bottom=0.2, top=0.76)
navy = "#142D45"
fig.text(
    0.04,
    0.89,
    "False alarms rise when the cooler block changes",
    fontsize=19,
    weight="bold",
    color=navy,
)
fig.text(
    0.04,
    0.82,
    "False alarms per 100 reference cycles   /   1,965 negatives per evaluation   /   UCI 447",
    color=navy,
    fontsize=11,
)
for i, (view, model) in enumerate(m.index.droplevel(2).unique()):
    y = 5 - i
    a, b = [100 * m.loc[(view, model, k), "far"] for k in ["random", "cooler"]]
    ax.plot([a, b], [y, y], lw=3, color="#ccd9df")
    for x, c, ha, dx in [(a, "#00746b", "right", -1.5), (b, "#ac4013", "left", 1.5)]:
        ax.scatter(x, y, color=c, s=70, zorder=4)
        ax.text(x + dx, y, f"{x:.2f}", va="center", ha=ha, color=c, weight="bold")
    ax.text(
        -9,
        y,
        ("Motor" if view == "power" else "14 sensors")
        + "   /   "
        + dict(IF="Isolation Forest", PCA="PCA", threshold="Threshold")[model],
        ha="right",
        va="center",
        color=navy,
    )
ax.set(xlim=(-7, 105), ylim=(-0.45, 5.45), yticks=[], xticks=range(0, 101, 20))
ax.tick_params(colors=navy, length=0)
ax.axhline(2.5, color="#ccd9df", lw=0.8)
ax.grid(axis="x", color="#edf0f1")
ax.set_axisbelow(True)
ax.spines[:].set_visible(False)
fig.text(0.04, 0.065, "●   Random cycles", color="#00746b", weight="bold")
fig.text(0.235, 0.065, "●   Held-out cooler", color="#ac4013", weight="bold")
fig.text(
    0.46,
    0.065,
    "All positives occur in one block. See recall in the table.",
    color=navy,
)
fig.savefig("reports/false_alarms.png", dpi=170)
