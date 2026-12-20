"""Show one observation per dot, preserving the measured x coordinate."""
import random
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

# Replace with individual observations, including repeated measurements.
rng = random.Random(56)
LATENCIES = [round(rng.gauss(24.5, 3.6), 1) for _ in range(86)] + [35.9, 37.7, 41.6, 46.8]


def draw():
    ps.apply_style()
    fig, ax = plt.subplots(figsize=(ps.SINGLE_WIDTH, 6))
    values = np.sort(LATENCIES)
    ax.set(xlabel="Latency (ms) ↓", xlim=(10, 50), yticks=[])
    fig.tight_layout(pad=2)

    # Pack in physical points after layout. Only vertical position can change.
    pitch = np.sqrt(ps.SCATTER_SIZE) + ps.SCATTER_EDGE + 2
    width, height = ax.get_window_extent().size * 72 / fig.dpi
    ax.set_ylim(-height / 2, height / 2)
    slots = [0]
    for row in range(1, int(height / (2 * pitch))):
        slots.extend([row, -row])
    last = dict.fromkeys(slots, -np.inf)
    offsets = []
    for x in values * width / np.ptp(ax.get_xlim()):
        slot = next((k for k in slots if x - last[k] >= pitch), None)
        if slot is None:
            raise ValueError("Crowded swarm: widen the panel or reduce SCATTER_SIZE.")
        last[slot] = x
        offsets.append(slot * pitch)
    regular, slow = ps.scatter_kw(1), ps.scatter_kw(0)
    for key in ("facecolors", "edgecolors"):
        regular[key] = [slow[key] if v == values[-1] else regular[key] for v in values]
    ax.scatter(values, offsets, **regular)
    ax.text(0.025, 0.95, f"Requests (n = {len(values)})", transform=ax.transAxes,
            va="top", fontsize=ps.FONT["annot"])
    ax.annotate(f"{values[-1]:g}", (values[-1], offsets[-1]),
                xytext=(0.83, 0.76), textcoords="axes fraction", ha="center", va="center",
                color=slow["edgecolors"], fontsize=ps.FONT["annot"],
                arrowprops=dict(arrowstyle="->", color=slow["edgecolors"], lw=2, shrinkB=8))
    return fig, ax


if __name__ == "__main__":
    fig, _ = draw()
    print(ps.save(fig, Path("figures") / "beeswarm"))
