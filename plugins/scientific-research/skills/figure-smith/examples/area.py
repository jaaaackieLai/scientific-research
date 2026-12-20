"""Show memory usage over time, shading the magnitude above zero."""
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

# One measurement per second. Keep the actual timestamps if sampling is irregular.
MEMORY_GB = np.array([3, 4, 5, 8, 10, 11, 12, 12, 11, 10, 8, 11, 14, 17, 19, 21, 20, 15, 12, 8, 6])
SECONDS = np.arange(len(MEMORY_GB))


def draw():
    ps.apply_style()
    fig, ax = plt.subplots(figsize=(ps.SINGLE_WIDTH, 7))
    color = ps.LINE_COLORS["blue"]
    ax.fill_between(SECONDS, 0, MEMORY_GB, color=color, alpha=ps.BAND_ALPHA)
    ax.plot(SECONDS, MEMORY_GB, color=color, marker="o", zorder=ps.line_zorder(color))
    ax.set(xlabel="Time (s)", ylabel="GPU memory (GB) ↓",
           ylim=(0, MEMORY_GB.max() * 1.25))
    i = np.argmax(MEMORY_GB)
    peak = (SECONDS[i], MEMORY_GB[i])
    ax.plot(*peak, "o", color=ps.OURS, markersize=14, markeredgecolor="white",
            zorder=ps.line_zorder(ps.OURS))
    ax.annotate(f"Peak {MEMORY_GB[i]:g} GB", peak, xytext=(0.42, 0.89),
                textcoords="axes fraction", ha="center", va="center",
                color=ps.OURS, fontsize=ps.FONT["annot"],
                arrowprops=dict(arrowstyle="->", color=ps.OURS, lw=2, shrinkB=10))
    return fig, ax


if __name__ == "__main__":
    fig, _ = draw()
    print(ps.save(fig, Path("figures") / "area"))
