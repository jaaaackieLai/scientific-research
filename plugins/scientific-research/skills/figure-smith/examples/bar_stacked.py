"""Compare total batch latency and its mutually exclusive components."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
# Copied elsewhere? Replace with the absolute path of the skill's scripts/ folder.
SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import pubstyle as ps

BATCH_SIZES = [1, 2, 4, 8]
# One duration (ms) per batch size. Do not stack overlapping intervals.
DURATIONS = {"Input": [4, 6, 8, 12], "Compute": [12, 18, 32, 50], "Output": [4, 6, 8, 10]}
COLORS = [ps.GREENS[2], ps.BLUES[2], ps.YELLOWS[3]]


def draw():
    ps.apply_style()
    fig, ax = plt.subplots(figsize=(ps.SINGLE_WIDTH, 8))
    x = np.arange(len(BATCH_SIZES))
    totals = np.zeros(len(x))
    for (name, durations), color in zip(DURATIONS.items(), COLORS, strict=True):
        bars = ax.bar(x, durations, bottom=totals, width=0.62, label=name, color=color)
        totals += durations
    ax.set_xticks(x, BATCH_SIZES)
    ax.set(xlabel="Batch size", ylabel="Batch latency (ms) ↓", ylim=(0, totals.max() * 1.28))
    ps.label_bars(ax, bars, totals, fmt="{:g}")
    ax.legend(loc="upper center", ncols=3, handlelength=1.3, columnspacing=1)
    return fig, ax


if __name__ == "__main__":
    fig, _ = draw()
    print(ps.save(fig, Path("figures") / "bar_stacked"))
