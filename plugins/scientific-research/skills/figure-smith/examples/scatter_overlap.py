"""Overlapping point clouds: 2-4 groups in one 2-D space (embeddings, per-sample scores).

Translucent fills with opaque edges keep each group readable where the clouds overlap.
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # keep the skill folder free of __pycache__
# Copied elsewhere? Replace with the absolute path of the skill's scripts/ folder.
SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import pubstyle as ps

# Replace with real data: one (n, 2) array per group, in red, blue, green, purple order.
# Demo: three clouds that overlap in the middle.
GROUPS = ["Group A", "Group B", "Group C"]
rng = np.random.default_rng(0)
CENTERS = [(-0.6, 0.0), (0.6, 0.0), (0.0, 0.9)]
POINTS = [rng.normal(c, 0.6, size=(120, 2)) for c in CENTERS]
XLABEL, YLABEL = "Dimension 1", "Dimension 2"
ALPHA = ps.SCATTER_ALPHA  # For dense points, reduce marker area (s) before lowering alpha.


def draw():
    ps.apply_style()
    fig, ax = plt.subplots(figsize=(ps.SINGLE_WIDTH, 8))
    for i, (name, pts) in enumerate(zip(GROUPS, POINTS)):
        ax.scatter(*pts.T, label=name, zorder=2, **ps.scatter_kw(i, alpha=ALPHA))
    ax.set_xlabel(XLABEL)
    ax.set_ylabel(YLABEL)
    ps.pad_ylim(ax, top=0.4)  # leave room for the three-row legend above Group C
    ax.legend(
        loc="upper right", ncols=1, handlelength=1, handletextpad=0.4, labelspacing=0.3,
        frameon=True, fancybox=False, framealpha=1, facecolor="white", edgecolor="0.25",
    )
    return fig, ax


if __name__ == "__main__":
    fig, _ = draw()
    print(ps.save(fig, Path("figures") / "scatter_overlap"))
