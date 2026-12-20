"""Compare latency and accuracy. Bubble area encodes model size."""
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

# Model, latency (ms), accuracy (%), parameter count (millions).
MODELS = [
    ("A", 8, 76, 8), ("B", 14, 81, 18), ("C", 24, 87, 30), ("D", 31, 82, 42),
    ("E", 43, 88, 68), ("F", 50, 79, 54), ("G", 65, 89, 96), ("H", 72, 84, 76),
]
PROPOSED = "C"
AREA_PER_MILLION = 22  # scatter's s is an area in points squared.


def draw():
    ps.apply_style()
    fig, ax = plt.subplots(figsize=(ps.SINGLE_WIDTH, 8))
    for name, latency, accuracy, params in MODELS:
        proposed = name == PROPOSED
        style = ps.scatter_kw(0 if proposed else 1)
        style["s"] = AREA_PER_MILLION * params
        ax.scatter(latency, accuracy, zorder=3 if proposed else 2, **style)
        ax.annotate(name, (latency, accuracy), (np.sqrt(style["s"]) / 2 + 5, 0),
                    textcoords="offset points", va="center", fontsize=ps.FONT["annot"])
    # Neutral size keys keep parameter count independent of the method colors.
    keys = [10, 40, 90]
    handles = [plt.Line2D([], [], ls="none", marker="o", color=ps.GRAY,
                          markersize=np.sqrt(AREA_PER_MILLION * n)) for n in keys]
    ax.legend(handles, [f"{n}M" for n in keys], loc="upper right", ncols=3,
              handletextpad=0.35, columnspacing=0.7, borderpad=0.75,
              frameon=True, fancybox=False, framealpha=1, facecolor="white", edgecolor="0.25")
    ax.set(xlabel="Latency (ms) ↓", ylabel="Accuracy (%) ↑", xlim=(0, 84), ylim=(72, 97))
    ax.set_yticks(np.arange(72, 97, 4))
    ax.tick_params(axis="y", pad=8)
    return fig, ax


if __name__ == "__main__":
    fig, _ = draw()
    print(ps.save(fig, Path("figures") / "bubble"))
