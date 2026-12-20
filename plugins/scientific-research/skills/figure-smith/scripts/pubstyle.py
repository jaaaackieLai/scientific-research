"""Shared style for publication figures (matplotlib).

Adapted from figures4papers by Chen Liu (https://github.com/ChenLiu-1996/figures4papers),
licensed under CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/).
Changes: condensed and rewritten.
"""
from pathlib import Path
import math
import os
import warnings

import matplotlib as mpl
import numpy as np
from matplotlib import font_manager as fm
from matplotlib.colors import LinearSegmentedColormap, to_hex, to_rgb, to_rgba
from matplotlib.ft2font import FT2Font
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter
from matplotlib.transforms import Bbox

# Fixed canvas widths (inches) for CVPR column-width and full-width figures.
SINGLE_WIDTH = 10.5
DOUBLE_WIDTH = 20.5

# Inches. Match the scatter plot's frame and outer crop at column width.
PANEL_WIDTH, PANEL_HEIGHT = 7.87, 5.40
CROP_MARGIN = 0.68

# Font sizes in pt before the paper scales the exported figure.
FONT = {"title": 36, "label": 28, "tick": 28, "legend": 24, "annot": 24}

# Approved family palettes. Arrays are dark -> light: index 0 is the strongest shade, -1 the softest.
# OURS is the darkest red; REDS contains its four lighter ablation shades.
OURS = "#b62b2e"
BLUES = ["#163973", "#23629e", "#3290cb", "#6dbfe2", "#b9ebf6"]
GREENS = ["#014e31", "#1f7b42", "#83aa90", "#adccb6", "#d6e7d9"]
YELLOWS = ["#995313", "#c67d1c", "#f0a928", "#ffc95c", "#ffe091"]
REDS = ["#ce6561", "#e59a91", "#f4c7bd", "#fff1eb"]
PURPLES = ["#5d338c", "#8d56b7", "#aa94be", "#c5b5d5", "#e5dbec"]
# Lines use the second-darkest shade in each bar family. OURS precedes REDS.
LINE_COLORS = {"blue": BLUES[1], "green": GREENS[1], "yellow": YELLOWS[1], "purple": PURPLES[1]}
OURS_SECONDARY = REDS[0]
YELLOW = YELLOWS[-1]  # backward-compatible single-family color
GRAY = "#CFCECE"
# Independent baselines: soft shades from the approved families, plus neutral gray.
PASTELS = [GRAY, YELLOWS[-1], PURPLES[-1], GREENS[-1], BLUES[-1],
           YELLOWS[-2], PURPLES[-2], GREENS[-2], BLUES[-2], YELLOWS[-3]]
# Width of every data and reference line.
LINEWIDTH = 3
# Horizontal reference line, e.g. "SFT only" or "random policy".
REFERENCE = {"color": "black", "alpha": 0.3, "linewidth": LINEWIDTH, "linestyle": "--", "zorder": 1}
# Uncertainty band around a mean curve (+-1 std).
BAND_ALPHA = 0.2
# One hue per scatter group, independent of the line palettes.
# Each pair holds the fill and its opaque edge (78% of each RGB channel, rounded).
SCATTER = [
    ("#f55147", "#bf3f37"),  # vermilion
    ("#254e70", "#1d3d57"),  # ink blue
    ("#4ea881", "#3d8365"),  # jade green
    ("#b99dd8", "#907aa8"),  # purple
]
SCATTER_ALPHA = 0.9
SCATTER_SIZE = 120  # marker area in pt^2
SCATTER_EDGE = 0.8  # edge width in pt
MUTED_GRAY = 0.7  # share of GRAY in a muted group's fill and edge; the rest is its own color


def _graphik_candidates():
    for entry in fm.fontManager.ttflist:
        if entry.name in ("Graphik", "Graphik Regular"):
            yield entry.fname, True
    # A new system installation may not be in Matplotlib's on-disk cache yet.
    for path in fm.findSystemFonts():
        if "graphik" in Path(path).stem.lower():
            yield path, False
    local = os.environ.get("FIGURE_SMITH_GRAPHIK_PATH")
    if local:
        yield str(Path(local).expanduser()), False


def _graphik_family():
    for path, registered in _graphik_candidates():
        try:
            face = FT2Font(path)
            # The 1992 display face shares the family name but has PS name "Graphik".
            if face.postscript_name != "Graphik-Regular":
                continue
            if not registered:
                fm.fontManager.addfont(path)
            return face.family_name
        except (OSError, RuntimeError, ValueError):
            continue


def apply_style():
    graphik = _graphik_family()
    fallbacks = ["Helvetica", "Arial", "DejaVu Sans"]
    available = {font.name for font in fm.fontManager.ttflist}
    # A generic "sans-serif" entry resolves to just one face for glyph fallback.
    families = [name for name in [graphik, *fallbacks] if name in available]
    mpl.rcParams.update({
        "font.family": families,
        "font.sans-serif": fallbacks,
        "font.size": FONT["tick"],
        "axes.titlesize": FONT["title"],
        "axes.titlepad": 24,
        "axes.labelsize": FONT["label"],
        "axes.labelpad": 12,
        "xtick.labelsize": FONT["tick"],
        "ytick.labelsize": FONT["tick"],
        "legend.fontsize": FONT["legend"],
        "legend.frameon": False,
        "axes.grid": False,
        "axes.spines.left": True,
        "axes.spines.bottom": True,
        "axes.spines.top": True,
        "axes.spines.right": True,
        "lines.linewidth": LINEWIDTH,
        "lines.markersize": 10,
        "pdf.fonttype": 42,  # embed TrueType so PDF text stays selectable text
    })
    if not graphik:
        warnings.warn(
            f"Graphik Regular unavailable. Using {fm.FontProperties().get_name()}. "
            "Set FIGURE_SMITH_GRAPHIK_PATH to a licensed local font file."
        )


def sci_label(value):
    """Format one tick in normalized scientific notation with an explicit coefficient."""
    value = float(value)
    if value == 0:
        return "0"
    magnitude = abs(value)
    exponent = math.floor(math.log10(magnitude))
    coefficient = value / (10 ** exponent)
    if math.isclose(coefficient, round(coefficient), rel_tol=0, abs_tol=1e-12):
        coefficient = round(coefficient)
    coefficient = float(f"{coefficient:.4g}")
    if abs(coefficient) >= 10:
        coefficient /= 10
        exponent += 1
    return rf"${coefficient:g}\times 10^{{{exponent}}}$"


def axis_labels(values):
    """Format all values on one axis consistently, never switching notation mid-axis."""
    values = [float(value) for value in values]
    magnitudes = [abs(value) for value in values if value != 0]
    use_science = any(value < 0.01 for value in magnitudes)
    use_science = use_science or bool(magnitudes) and all(value >= 1e3 for value in magnitudes)
    return [sci_label(value) if use_science and value != 0 else f"{value:g}" for value in values]


def set_sci_axis(ax, axis="x", minor=False):
    """Apply ``sci_label`` to a numeric x or y axis; optionally include minor ticks."""
    axis_obj = ax.xaxis if axis == "x" else ax.yaxis
    formatter = FuncFormatter(lambda value, _position: sci_label(value))
    axis_obj.set_major_formatter(formatter)
    if minor:
        axis_obj.set_minor_formatter(formatter)


def ranked(n, dark=BLUES[0], light=BLUES[-1]):
    """n soft shades of one hue, dark -> light, for baselines listed best to worst."""
    if n == 1:
        return [dark]
    cmap = LinearSegmentedColormap.from_list("ranked", [dark, light])
    return [to_hex(cmap(i / (n - 1))) for i in range(n)]


def is_dark(color):
    """Return True when white text has higher contrast than black on an sRGB fill."""
    rgb = np.asarray(to_rgb(color))
    linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    luminance = float(linear @ [0.2126, 0.7152, 0.0722])
    return 1.05 / (luminance + 0.05) > (luminance + 0.05) / 0.05


def patches(colors):
    """Legend handles for bars: one colored box per color."""
    return [Patch(facecolor=c, edgecolor=c, linewidth=0) for c in colors]


def legend_panel(ax, handles, labels, ncols=1):
    """Turn ``ax`` into a legend-only panel.

    ``handles`` may be ready-made artists (lines, scatter points or ``patches()`` output),
    or a list of colors, which become ``patches()``.
    """
    if handles and all(mpl.colors.is_color_like(item) for item in handles):
        handles = patches(handles)
    ax.legend(handles, labels, loc="center", ncols=ncols)
    ax.set_axis_off()


def label_bars(ax, bars, values, errs=None, fmt="{:.2f}"):
    """Print each value just above its bar (and error bar)."""
    errs = np.zeros(len(values)) if errs is None else np.asarray(errs)
    lo, hi = ax.get_ylim()
    for bar, v, e in zip(bars, values, errs):
        ax.text(bar.get_x() + bar.get_width() / 2, v + e + 0.01 * (hi - lo), fmt.format(v),
                ha="center", va="bottom", fontsize=FONT["annot"])


def tight_ylim(ax, values, errs=None, pad=0.25):
    """Zoom the y-axis onto the data so small differences show; say so in the caption."""
    values = np.asarray(values, dtype=float)
    errs = np.zeros_like(values) if errs is None else np.asarray(errs, dtype=float)
    lo, hi = (values - errs).min(), (values + errs).max()
    span = hi - lo
    ax.set_ylim(max(0.0, lo - pad * span) if lo >= 0 else lo - pad * span, hi + pad * span)


def scatter_kw(i, alpha=SCATTER_ALPHA):
    """Keyword arguments for ``ax.scatter``: SCATTER[i] fill at ``alpha``, opaque edge."""
    fill, edge = SCATTER[i]
    return {"facecolors": to_rgba(fill, alpha), "edgecolors": edge,
            "linewidths": SCATTER_EDGE, "s": SCATTER_SIZE}


def scatter_muted_kw(i, alpha=SCATTER_ALPHA, gray=MUTED_GRAY):
    """Like ``scatter_kw`` but SCATTER[i] blended toward GRAY: a group kept as context
    while another group is emphasized. It still hints at its own hue."""
    gray_rgb = np.array(to_rgb(GRAY))

    def blend(color):
        return tuple((1 - gray) * np.array(to_rgb(color)) + gray * gray_rgb)

    fill, edge = SCATTER[i]
    return {"facecolors": (*blend(fill), alpha), "edgecolors": blend(edge),
            "linewidths": SCATTER_EDGE, "s": SCATTER_SIZE}


def line_zorder(color):
    """Keep the proposed method (OURS) above baseline and ablation curves."""
    return 3 if to_hex(color).lower() == OURS else 2


def pad_ylim(ax, top=0.0, bottom=0.0):
    """Extend y-limits by a fraction of the current range (in log space on log axes)."""
    lo, hi = ax.get_ylim()
    if ax.get_yscale() == "log":
        lo, hi = np.log10(lo), np.log10(hi)
        span = hi - lo
        ax.set_ylim(10 ** (lo - bottom * span), 10 ** (hi + top * span))
    else:
        span = hi - lo
        ax.set_ylim(lo - bottom * span, hi + top * span)


def single_panel(*, width=PANEL_WIDTH, height=PANEL_HEIGHT, top=0.10):
    """Align single-column frames at the right edge. Dimensions are in inches."""
    import matplotlib.pyplot as plt

    canvas_height = 8 + height - PANEL_HEIGHT
    right = SINGLE_WIDTH - CROP_MARGIN - 0.10
    upper = canvas_height - CROP_MARGIN - top
    fig, ax = plt.subplots(figsize=(SINGLE_WIDTH, canvas_height))
    fig.subplots_adjust(left=(right - width) / SINGLE_WIDTH, right=right / SINGLE_WIDTH,
                        bottom=(upper - height) / canvas_height, top=upper / canvas_height)
    ax.yaxis.labelpad = 4
    return fig, ax


def save(fig, path, formats=("pdf", "png"), dpi=300, *, fixed_frame=False):
    """Pass fixed_frame=True for single_panel() to preserve its geometry.

    The PDF is the vector file for the paper; the PNG is the preview to open and check.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    bbox = "tight"
    if fixed_frame:
        # Tight cropping would rescale the frame differently for each set of labels.
        bbox = Bbox.from_bounds(0, 0, *fig.get_size_inches()).padded(-CROP_MARGIN)
        # Keep longer project-specific labels visible even if they exceed the preset.
        bbox = Bbox.union([bbox, fig.get_tightbbox().padded(0.03)])
    elif not fig.get_constrained_layout():
        fig.tight_layout(pad=2)
    out = [path.with_suffix(f".{ext}") for ext in formats]
    for p in out:
        fig.savefig(p, dpi=dpi, bbox_inches=bbox, pad_inches=0.1)
    return out
