"""Sensitivity curves: data fraction and a hyperparameter per panel, plus a twin-axis panel
for one method scored on two metrics.

Adapted from figures4papers by Chen Liu (https://github.com/ChenLiu-1996/figures4papers),
licensed under CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/).
Changes: condensed and rewritten.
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

# Replace with real data. Last method is ours.
METHODS = ["Baseline A", "Baseline B", "Ours"]
COLORS = [ps.LINE_COLORS["blue"], ps.LINE_COLORS["green"], ps.OURS]
MARKERS = ["s", "^", "o"]  # second cue when two colors are close
METRIC = "Score ↑"
REFERENCE = ("No post-training", 82.1)
FRACTION = {"x": [0.1, 0.25, 0.5, 1.0],
            "y": [[82.8, 83.2, 85.1, 85.7], [84.0, 85.5, 87.1, 87.8], [86.7, 88.2, 89.2, 89.8]]}
OURS_MARK = 1  # dotted line at ours with FRACTION["x"][1]: how much data others need to catch up
BETA = {"x": [0.05, 0.1, 0.2, 0.5],
        "y": [[79.5, 82.8, 81.0, 76.2], [83.2, 84.2, 83.5, 81.0], [86.8, 86.9, 86.5, 85.8]]}
TWIN = {"x": [0.1, 0.5, 1.0, 2.0], "left": ("Metric 1 ↑", [84.5, 86.1, 86.9, 87.2]),
        "right": ("Metric 2 ↑", [49.8, 49.6, 49.5, 48.8])}


def curves(ax, xs, ys):
    """Evenly spaced x positions for irregular grids (say so in the caption).
    Geometric grids (1e-5, 1e-4, ...): plot real values with ax.set_xscale("log") instead."""
    pos = np.arange(len(xs))
    for y, method, color, marker in zip(ys, METHODS, COLORS, MARKERS):
        ax.plot(pos, y, color=color, marker=marker, label=method, zorder=ps.line_zorder(color))
    ax.set_xticks(pos)
    return pos


def draw():
    ps.apply_style()
    fig, axes = plt.subplots(1, 3, figsize=(ps.DOUBLE_WIDTH, 5.9), layout="constrained")
    fig.get_layout_engine().set(w_pad=0.28, h_pad=0.68)

    ax = axes[0]
    pos = curves(ax, FRACTION["x"], FRACTION["y"])
    ax.axhline(REFERENCE[1], label=REFERENCE[0], **ps.REFERENCE)
    ax.hlines(FRACTION["y"][-1][OURS_MARK], pos[0] - 0.1, pos[-1] + 0.1, color=ps.OURS, linestyle=":", zorder=1)
    ax.set_xticklabels([f"{100*v:g}" for v in FRACTION["x"]])
    ax.set_xlabel("Training data (%)")
    ax.set_ylabel(METRIC)
    # Share the method key across the first two panels.
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.335, 0.89),
               ncols=4, handlelength=1.6, handletextpad=0.5, columnspacing=1.2)

    ax = axes[1]
    ax.sharey(axes[0])
    ax.tick_params(labelleft=False)
    curves(ax, BETA["x"], BETA["y"])
    ax.set_xticklabels([str(v) for v in BETA["x"]])
    ax.set_xlabel(r"Hyperparameter $\beta$")

    # Twin axis: same method, two metrics. Left metric muted, right metric deep red,
    # each axis label colored like its line so the reader can pair them.
    ax = axes[2]
    pos = np.arange(len(TWIN["x"]))
    (name_l, y_l), (name_r, y_r) = TWIN["left"], TWIN["right"]
    line_l, = ax.plot(pos, y_l, color=ps.OURS_SECONDARY, marker="o", label=f"{name_l} (left)",
                      zorder=ps.line_zorder(ps.OURS))
    ax.set_ylabel(name_l, color=ps.OURS_SECONDARY)
    ax2 = ax.twinx()
    line_r, = ax2.plot(pos, y_r, color=ps.OURS, marker="o", label=f"{name_r} (right)",
                       zorder=ps.line_zorder(ps.OURS))
    ax2.set_ylabel(name_r, color=ps.OURS, rotation=270, labelpad=37)
    ax2.locator_params(axis="y", nbins=4, min_n_ticks=3)
    ax.set_xticks(pos, [str(v) for v in TWIN["x"]])
    ax.set_xlabel(r"Hyperparameter $\lambda$")
    fig.legend(handles=[line_l, line_r], loc="lower center", bbox_to_anchor=(0.80, 0.89),
               ncols=2, handlelength=1.2, handletextpad=0.4, columnspacing=1)

    return fig


if __name__ == "__main__":
    fig = draw()
    print(ps.save(fig, "figures/line_sensitivity"))
