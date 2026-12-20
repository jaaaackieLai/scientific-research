"""Look inside one distribution: the whole in purple, then each subgroup emphasized in turn.

Panel 1 shows every point in purple. Panels 2 and 3 emphasize one subgroup in its own color
(red, then blue: red plus blue makes purple) and keep the other subgroup as muted context,
its color blended toward gray.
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

# Replace with real data: one (n, 2) array per subgroup of the same distribution.
WHOLE = "All samples"
GROUPS = ["Group 1", "Group 2"]
rng = np.random.default_rng(0)
POINTS = [rng.normal((-0.5, -0.2), 0.55, size=(120, 2)), rng.normal((0.5, 0.3), 0.55, size=(120, 2))]
XLABEL, YLABEL = "Dimension 1", "Dimension 2"
PURPLE, GROUP_COLORS = 3, (0, 1)  # SCATTER indices: whole purple; groups red and blue


def draw():
    ps.apply_style()
    fig, axes = plt.subplots(1, 3, figsize=(ps.DOUBLE_WIDTH, 8), sharex=True, sharey=True)

    axes[0].scatter(*np.vstack(POINTS).T, label=WHOLE, zorder=2, **ps.scatter_kw(PURPLE))

    for k, ax in enumerate(axes[1:]):
        for j, (name, pts) in enumerate(zip(GROUPS, POINTS)):
            if j == k:  # emphasized group on top
                ax.scatter(*pts.T, label=name, zorder=2, **ps.scatter_kw(GROUP_COLORS[j]))
            else:  # context group underneath, blended toward gray
                ax.scatter(*pts.T, label=name, zorder=1, **ps.scatter_muted_kw(GROUP_COLORS[j]))

    for ax in axes:
        ax.set_xlabel(XLABEL)
    axes[0].set_ylabel(YLABEL)
    ps.pad_ylim(axes[0], top=0.25)  # shared y: pads every panel; legends sit in this band
    for ax in axes:
        ax.legend(
            loc="upper right", ncols=1, handlelength=1, handletextpad=0.4, labelspacing=0.3,
            frameon=True, fancybox=False, framealpha=1, facecolor="white", edgecolor="0.25",
        )
    return fig, axes


if __name__ == "__main__":
    fig, _ = draw()
    print(ps.save(fig, Path("figures") / "scatter_split"))
