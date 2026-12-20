"""Orthographic view of 3-D vectors on a translucent unit sphere."""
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
from matplotlib.colors import to_rgba
from matplotlib.lines import Line2D
from matplotlib.patches import Arc, Circle, Ellipse

import pubstyle as ps

TITLE = "Latent vectors"
GROUPS = ["Group A", "Group B", "Group C", "Group D"]
EQUATOR, MERIDIAN = 0.42, 0.46

# Replace the demo with one (n, 3) array of nonzero vectors per group.
rng = np.random.default_rng(267)
POINTS = []
for near, far in [
    ((-0.56, 0.47), (-0.76, -0.07)),
    ((0.53, 0.35), (0.04, 0.70)),
    ((-0.28, -0.53), (-0.13, 0.01)),
    ((0.62, -0.43), (0.33, -0.13)),
]:
    samples = []
    for (x, y), sign, n in [(near, 1, 35), (far, -1, 25)]:
        center = [x, y, sign * np.sqrt(1 - x*x - y*y)]
        samples.append(rng.normal(center, [0.186, 0.164, 0.18], (n, 3)))
    POINTS.append(np.vstack(samples))


def sphere(ax):
    # Offset discs shade the sphere without rasterizing the PDF.
    for t in np.linspace(0, 1, 180, endpoint=False):
        rgb = 1 - (1 - t)**1.6 * np.array([0.114, 0.112, 0.102])
        ax.add_patch(Circle((-0.42*t, 0.47*t), 1-t, color=rgb, lw=0, zorder=0))
    for w, h, start in [(2, 2*EQUATOR, 0), (2*MERIDIAN, 2, 90)]:
        ax.add_patch(Arc((0, 0), w, h, theta1=start, theta2=start+180,
                         color="#bfc5cd", lw=1.55, zorder=1))
        ax.add_patch(Arc((0, 0), w, h, theta1=start-180, theta2=start,
                         color="#c3c9d0", lw=1.45, zorder=5))
    ax.add_patch(Ellipse((0, 0), 2, 2*EQUATOR, fc="#c5d6e9", alpha=0.34, lw=0, zorder=3))
    ax.add_patch(Circle((0, 0), 1, fc="white", alpha=0.32, lw=0, zorder=4))
    ax.add_patch(Circle((0, 0), 1, fill=False, ec="#c9cdd2", lw=1.5, zorder=6))


def scatter(ax):
    points = np.vstack(POINTS)
    norms = np.linalg.norm(points, axis=1, keepdims=True)
    if points.shape[1] != 3 or not np.all(np.isfinite(norms) & (norms > 0)):
        raise ValueError("Expected finite, nonzero 3-D vectors.")
    points = points / norms
    groups = np.repeat(np.arange(len(GROUPS)), [len(p) for p in POINTS])
    # Draw from back to front, with the translucent surface between hemispheres.
    order = np.argsort(points[:, 2])
    back, front = np.split(order, [np.count_nonzero(points[:, 2] < 0)])
    for idx, alpha, edge_alpha, layer in [(back, 0.62, 0.68, 2), (front, ps.SCATTER_ALPHA, 1, 7)]:
        if not idx.size:
            continue
        x, y, z = points[idx].T
        colors = [ps.SCATTER[i] for i in groups[idx]]
        ax.scatter(x, y, s=76 * (1 + 0.27*z)**2, linewidths=ps.SCATTER_EDGE, zorder=layer,
                   facecolors=[to_rgba(fill, alpha) for fill, _ in colors],
                   edgecolors=[to_rgba(edge, edge_alpha) for _, edge in colors])


def draw():
    ps.apply_style()
    fig, ax = plt.subplots(figsize=(ps.SINGLE_WIDTH, 8.5))
    ax.set_aspect("equal")
    ax.set(xlim=(-1.575, 1.575), ylim=(-1.20, 1.07), xticks=[], yticks=[])
    for spine in ax.spines.values():
        spine.set_color("black")
        spine.set_linewidth(1.2)
    ax.set_title(TITLE, color="black", pad=10)
    sphere(ax)
    scatter(ax)
    handles = [Line2D([], [], linestyle="", marker="o", ms=12, mfc=fill, mec=edge, label=name)
               for name, (fill, edge) in zip(GROUPS, ps.SCATTER)]
    ax.legend(handles=handles, loc="center", bbox_to_anchor=(0.5, 0.041), ncols=len(GROUPS),
              frameon=False, handlelength=1, handletextpad=0.42, columnspacing=0.69,
              borderaxespad=0, borderpad=0, labelcolor="#24394b")
    return fig, ax


if __name__ == "__main__":
    fig, _ = draw()
    print(ps.save(fig, Path("figures") / "scatter_sphere"))
