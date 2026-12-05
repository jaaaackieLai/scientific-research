"""Two-hyperparameter sweep as a heatmap: alpha on x, beta on y, one score per cell.

Read it for the trend: which direction the score improves in, where it peaks, and which
region is unstable. Every cell prints its value; the best cell is bold and framed.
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
from matplotlib.cm import ScalarMappable
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import Rectangle

import pubstyle as ps

# Replace with real data. VALUES[i][j] is the score at BETAS[i] and ALPHAS[j];
# row 0 is drawn at the bottom so beta grows upward.
ALPHAS = [1e-4, 1e-3, 1e-2, 1e-1]
BETAS = [0.1, 0.2, 0.5, 1.0]
VALUES = [
    [0.712, 0.748, 0.761, 0.703],
    [0.731, 0.772, 0.785, 0.719],
    [0.725, 0.766, 0.779, 0.708],
    [0.694, 0.733, 0.742, 0.671],
]
XLABEL, YLABEL = r"$\alpha$", r"$\beta$"
METRIC = "Accuracy ↑"
FMT = "{:.3f}"
CELL_FONT = 32  # cell values are the data here, so larger than other annotations (24)
TITLE_FONT = 32  # axis titles and the color bar title match the cell values
# Light = low, dark = high. Passing through every REDS shade keeps the luminance falling
# steadily, so neighboring values stay distinguishable.
CMAP = LinearSegmentedColormap.from_list("sweep", [*ps.REDS[::-1], ps.OURS])
GAP = 0.04  # white gap between cells, as a fraction of a cell
# The best cell gets a pure red band along the inside of its own area, so it stands out
# against the dark red cells. Its color starts right at the band, and the band never
# reaches into the gap. Width is a fraction of a cell, like GAP.
FRAME = {"color": "#ff0000", "width": 0.05}


def draw():
    ps.apply_style()
    values = np.asarray(VALUES, dtype=float)
    n_rows, n_cols = values.shape
    fig, ax = plt.subplots(figsize=(15, 12))  # cells wide enough for 1×10^n tick labels
    norm = Normalize(values.min(), values.max())
    best = np.unravel_index(np.argmax(values), values.shape)

    def square(x, y, size, color):
        ax.add_patch(Rectangle((x, y), size, size, facecolor=color, linewidth=0))

    # Each cell is a square inset by GAP/2, so neighbors keep a white gap of GAP.
    for i in range(n_rows):
        for j in range(n_cols):
            v, color = values[i, j], CMAP(norm(values[i, j]))
            x, y, size = j + GAP / 2, i + GAP / 2, 1 - GAP
            if (i, j) == best:
                square(x, y, size, FRAME["color"])  # band = the cell's own outer area
                w = FRAME["width"]
                x, y, size = x + w, y + w, size - 2 * w
            square(x, y, size, color)
            ax.text(j + 0.5, i + 0.5, FMT.format(v), ha="center", va="center",
                    fontsize=CELL_FONT, fontweight="bold" if (i, j) == best else "normal",
                    color="white" if ps.is_dark(color[:3]) else "black")
    ax.set_xlim(0, n_cols)
    ax.set_ylim(0, n_rows)
    ax.set_aspect("equal")  # square cells

    ax.set_xticks(np.arange(n_cols) + 0.5, ps.axis_labels(ALPHAS))
    ax.set_yticks(np.arange(n_rows) + 0.5, ps.axis_labels(BETAS))
    ax.tick_params(length=0)  # the cells already mark the grid
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_xlabel(XLABEL, fontsize=TITLE_FONT)
    ax.set_ylabel(YLABEL, fontsize=TITLE_FONT, rotation=0, labelpad=24)

    bar = fig.colorbar(ScalarMappable(norm, CMAP), ax=ax, fraction=0.06, pad=0.04)
    bar.set_label(METRIC, fontsize=TITLE_FONT)
    bar.outline.set_visible(False)
    return fig, ax


if __name__ == "__main__":
    fig, _ = draw()
    print(ps.save(fig, Path("figures") / "heatmap_sweep"))
