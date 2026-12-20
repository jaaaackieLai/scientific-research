"""Rank components with long names by their shares of inference time."""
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

# Mutually exclusive component times (ms).
TIMES = {"Attention": 36, "Projection": 23, "Embedding": 17,
         "Output head": 12, "Norm": 8, "Pooling": 4}


def draw():
    ps.apply_style()
    fig, ax = ps.single_panel(width=6.39)  # Reserve space for category names.
    labels = sorted(TIMES, key=TIMES.get, reverse=True)
    times = np.array([TIMES[name] for name in labels])
    shares = times / times.sum() * 100
    # Darker grays indicate larger shares. Keep small bars visible on white.
    colors = matplotlib.colormaps["Greys"](0.2 + 0.8 * shares / shares.max())
    colors[shares == shares.max()] = matplotlib.colors.to_rgba(ps.OURS)
    bars = ax.barh(labels, shares, color=colors, height=0.7)
    ax.invert_yaxis()
    ax.set(xlabel="Share of inference time (%)", xlim=(0, shares.max() * 1.24))
    ax.bar_label(bars, fmt="%.3g%%", padding=7, fontsize=ps.FONT["annot"])
    return fig, ax


if __name__ == "__main__":
    fig, _ = draw()
    print(ps.save(fig, Path("figures") / "bar_horizontal", fixed_frame=True))
