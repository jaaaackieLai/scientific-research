---
name: figure-smith
description: Use when the user wants to make, modify, or review matplotlib data figures for papers or slides (bar, horizontal bar, stacked bar, line, area, scatter, spherical scatter plots of latent vectors, bubble, beeswarm, radar, heatmap, or multi-panel), or asks you to check existing figures and plotting code. Trigger phrases such as "make a plot for me", "make a comparison figure", "how can I improve this figure", "this figure doesn't look professional". Not for interactive or web charts (Plotly, Altair, Bokeh), and not for schematic diagrams such as architecture or flow diagrams.
---

# figure-smith

One figure supports only one claim. First write down the conclusion the reader should draw from it, then choose what to start from.

Write all text in the figure in English, including titles, legends, axis and tick labels, color bar labels, panel labels and annotations.

Call `pubstyle.apply_style()` before creating axes. It prefers Graphik Regular (Commercial Type). If the font is not installed, use `FIGURE_SMITH_GRAPHIK_PATH` for a licensed local file outside the repo. Never download, install, or bundle the font automatically. If Graphik is unavailable, continue plotting and tell the user which fallback was used.

For experimental results in a presentation, produce the figure from the result files and supply the PNG in `figures/` for placement by the `presentation` skill.

## Follow the project's figures/AGENTS.md

All figures in one project share one style. The project's `figures/AGENTS.md` records how its figures are drawn; read it first, whether plotting or reviewing.

- It exists: follow it. Its conventions (colors, method roles, legend placement, layout, y axis) override the defaults in `style.md` and the templates; the data rules in `checklist.md` still apply. Start from the closest script the project already has in `figures/src/`, not from `examples/`; take a template only for a figure type the project has not drawn yet, and restyle it to the recorded conventions.
- It does not exist: create it from `references/figures-agents.md` in the same change as the first figure. If `figures/src/` already holds plotting scripts, fill it from them before plotting, recording the colors, method roles, and layout they already use.
- Every new figure, and every new decision (a new method and its color, a new figure type, a changed convention), goes into it in the same change as the figure. When a convention changes, list the figures still drawn the old way when delivering.


## Confirm before starting

If anything is missing and `figures/AGENTS.md` does not already answer it, ask first; when there is no one to ask, decide yourself and list what you decided when delivering:
- Which claim this figure supports
- Whether there are standard deviations from multiple runs; whether each metric is higher-is-better or lower-is-better
- Which is the proposed method, and which baseline methods belong to the same family; if there is no proposed method, which conditions the figures compare and which one is the control

## Templates

Use `ps.single_panel()` with `ps.save(..., fixed_frame=True)` for one column. Heatmaps use `ps.SINGLE_WIDTH` with a separate color bar on the right. Use `ps.DOUBLE_WIDTH` for the entire multi-panel figure across both columns. Keep the template font sizes. See [Font sizes and canvas](references/style.md#font-sizes-and-canvas).

Every file in `examples/` runs as is, with demo data written at the top of the file. Copy the starting point chosen above (a script from the project, or the closest template) and then modify it:
- Read data from the raw files; do not copy values by hand
- Put plotting code in the project's `figures/src/` and output figures in `figures/` (e.g. `figures/src/bar_grid.py` produces `figures/bar_grid.pdf` for the paper and `figures/bar_grid.png` to preview)
- Change `SCRIPTS` at the top of the file to the absolute path of this skill's `scripts/`; derive the path for `save()` from the script's own location (`Path(__file__).resolve().parent.parent / "name"`), without depending on the working directory at run time

| To show | Template |
|---|---|
| Multiple methods' performance across multiple categories | `bar_grid.py` |
| Multi-metric comparison plus ablation | `bar_metrics.py` |
| Rank categories with long labels (horizontal bar chart) | `bar_horizontal.py` |
| Compare totals and their additive components (stacked bar chart) | `bar_stacked.py` |
| Sensitivity to hyperparameters or training data size | `line_sensitivity.py` |
| Magnitude over time relative to zero (area chart) | `area.py` |
| Profiles across criteria on a common scale (radar chart) | `radar.py` |
| Trend over a grid of two hyperparameters (one score per pair) | `heatmap_sweep.py` |
| Several groups of points in one 2-D space, overlapping (embeddings, per-sample scores) | `scatter_overlap.py` |
| Directions of 3-D latent vectors or embeddings on a translucent unit sphere | `scatter_sphere.py` |
| What happens inside one distribution: the whole, then each of its two subgroups emphasized | `scatter_split.py` |
| Two measurements and a third quantity encoded by marker area (bubble chart) | `bubble.py` |
| Individual observations along one measured axis (beeswarm plot) | `beeswarm.py` |

For spherical scatter plots, supply one `(n, 3)` array of finite, nonzero vectors per group (up to four groups). The template normalizes each vector to unit length. If you project higher-dimensional embeddings to 3-D first, name the projection in the caption. Center the sphere in the black frame, draw distant points smaller and fainter, and place the group legend in one row inside the bottom of the frame.

When there is no matching template (e.g. confusion matrices, training curves, class distributions), adapt the closest template following `style.md` and the project's `figures/AGENTS.md`.

Bars and lines share color families. Use `LINE_COLORS` for baseline lines and `SCATTER` for points. See the color rules in `references/style.md`.

All templates import `scripts/pubstyle.py` (font sizes, color constants, `ranked()`, `sci_label()`, `axis_labels()`, `set_sci_axis()`, `patches()`, `legend_panel()`, `label_bars()`, `tight_ylim()`, `line_zorder()`, `scatter_kw()`, `scatter_muted_kw()`, `pad_ylim()`, `is_dark()`, `save()`).

## Files to read

| Situation | Read |
|---|---|
| Every time you plot or review | `references/style.md` |
| Creating the project's `figures/AGENTS.md` | `references/figures-agents.md` |
| Before delivering, or when reviewing someone else's figure | `references/checklist.md` |

## Attribution

Adapted from figures4papers by Chen Liu (https://github.com/ChenLiu-1996/figures4papers),
licensed under CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/).
Changes: condensed and rewritten.
