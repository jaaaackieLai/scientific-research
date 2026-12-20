"""Compare profiles on equal radial scales inside a rectangular frame."""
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

CONDITIONS = ["Clean", "Noise", "Blur", "Shift", "Glare"]
# Each row follows CONDITIONS clockwise from the top. All scores are percentages.
SCORES = {
    "Model A": [76, 41, 78, 48, 52],
    "Model B": [81, 55, 43, 88, 38],
    "Model C": [87, 86, 62, 64, 92],
}
COLORS = [ps.LINE_COLORS["blue"], ps.LINE_COLORS["green"], ps.OURS]


def draw():
    ps.apply_style()
    fig, ax = ps.single_panel()
    # Draw the scale in data coordinates so the outer frame stays rectangular.
    angles = np.linspace(0, 2 * np.pi, len(CONDITIONS), endpoint=False)
    directions = np.column_stack((np.sin(angles), np.cos(angles)))
    guide = dict(color="0.6", ls="--", lw=1.1, zorder=0)
    for x, y in directions:
        ax.plot([0, 100 * x], [0, 100 * y], **guide)
    outline = np.vstack([directions, directions[0]])
    for level in range(20, 101, 20):
        ax.plot(*(level * outline).T, **guide)

    for (name, scores), color, marker in zip(SCORES.items(), COLORS, ["s", "^", "o"], strict=True):
        xy = directions * np.asarray(scores)[:, None]
        x, y = np.vstack([xy, xy[0]]).T
        ax.fill(x, y, color=color, alpha=0.10, zorder=1)
        ax.plot(x, y, marker=marker, label=name, color=color, zorder=ps.line_zorder(color))

    for label, (x, y) in zip(CONDITIONS, directions):
        align = "center" if abs(x) < 0.1 else "left" if x > 0 else "right"
        ax.text(108 * x, 118 * y, label, ha=align, va="center", fontsize=ps.FONT["annot"])
    # Leave a strip below the condition labels for the model legend.
    ylim = (-132, 134)
    half_width = (ylim[1] - ylim[0]) / 2 * ps.PANEL_WIDTH / ps.PANEL_HEIGHT
    ax.set(aspect="equal", xlim=(-half_width, half_width), ylim=ylim, xticks=[], yticks=[],
           xlabel="Accuracy (%) ↑")
    ax.legend(loc="center", bbox_to_anchor=(0.5, 0.041), ncols=len(SCORES),
              frameon=False, borderaxespad=0, borderpad=0, handlelength=1.4,
              columnspacing=0.9, handletextpad=0.4)
    return fig, ax


if __name__ == "__main__":
    fig, _ = draw()
    print(ps.save(fig, Path("figures") / "radar", fixed_frame=True))
