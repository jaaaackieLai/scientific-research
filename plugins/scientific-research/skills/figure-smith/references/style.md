# Style rules

`scripts/pubstyle.py` already implements these rules; check against this file when writing your own code or reviewing someone else's figure.

## Principles

A figure should make the data understandable at a glance, and look good enough that readers want to look at it. Three things determine the impression:
1. **Highlight the proposed method in red.** Use muted baseline fills, darker lines, and distinct scatter fills with opaque edges.
2. **Gaps must be visible**: tighten the y axis to the range where the data lies, so bars are not squeezed to the same height.
3. **Text in the figure keeps only the information the claim needs**: verifiable gaps, proportions, baselines, and events may be labeled directly on the figure; method details and secondary explanations go in the caption.

## Font sizes and canvas

Use English for all figure text. Prefer Graphik Regular (Commercial Type), then Helvetica, Arial, and DejaVu Sans. Missing glyphs such as ↑ and ↓ use the next available face.

`pubstyle.apply_style()` checks for an installed Graphik Regular first. Otherwise set `FIGURE_SMITH_GRAPHIK_PATH` to the full path of a licensed local TTF or OTF outside the repo. Matplotlib loads it for the current process only. The PostScript name must be `Graphik-Regular` to distinguish it from the 1992 display face. If no usable file is available, report the fallback named in the warning.

| Figure title | Axis title | Ticks | Legend | Value labels, event annotations |
|---|---|---|---|---|
| 36 | 28 | 28 | 24 | 24 |

Keep all four sides of the rectangular frame visible. Turn off gridlines. Only radar charts use dashed guides for the radial scale. Keep the default frame and tick widths and lengths.

Use a fixed canvas width for the whole figure. The defaults target the [CVPR template](https://github.com/cvpr-org/author-kit/blob/main/cvpr.sty) (10 pt body, 6.875 in text width, 0.3125 in column gap).

| Layout | Matplotlib canvas width | Paper placement |
|---|---|---|
| One data panel, including its legend or color bar | `ps.SINGLE_WIDTH` (10.5 in) | `figure` at `\columnwidth` (3.28125 in) |
| Multiple data panels | `ps.DOUBLE_WIDTH` (20.5 in total) | `figure*` at `\textwidth` (6.875 in) |

These canvas widths keep 28 pt ticks near 10 pt after cropping and placement. Use the presets directly. If labels crowd, adjust height, share legends, or wrap panels into rows. Keep the width and font sizes fixed.

For single-column plots, use `fig, ax = ps.single_panel()` and `ps.save(fig, path, fixed_frame=True)` to match the scatter plot's frame. Keep its height for horizontal bars with long category names and its width for beeswarms. For radar and spherical scatter plots, keep equal scaling and center the legend in one row inside the bottom of the frame. Omit the spherical scatter plot title.

Use one opaque color per data line, a 3 pt line width and 10 pt markers. Dashed reference lines are 3 pt wide. Scatter markers default to 120 pt² in area with a 0.8 pt edge (`SCATTER_SIZE`, `SCATTER_EDGE`).

## Colors

| Role | `pubstyle` constant |
|---|---|
| Proposed method | `OURS` for bars and lines, `SCATTER[0]` for points |
| Ablation variants | `REDS`, lighter as more components are removed |
| Related baseline bars | `BLUES`, `GREENS`, `YELLOWS`, or `PURPLES`. Use light shades for smaller models and darker shades for larger ones. |
| Unrelated baseline bars | `PASTELS` in order |
| Baseline lines | `LINE_COLORS` uses the second-darkest bar shade (index 1) for blue, green, yellow and purple. |
| Two metrics for the proposed method | `OURS` and `OURS_SECONDARY` (`REDS[0]`). Match each axis label to its line. |
| A group of baseline methods ranked by performance | `ranked(n)`: one hue from dark to light |
| Unranked bars without a proposed method | `BLUES[2]` for emphasis, `GRAY` for context |
| Largest cost in a ranked horizontal bar chart | `OURS` for the maximum, darker grays for larger remaining costs |
| Several conditions, each with its own meaning, and no proposed method (analysis or phenomenon papers) | See "Condition palette" below |
| Reference baseline line | `REFERENCE` (black dashed line at 30% opacity) |
| Error band of a mean curve | Same-color `fill_between`, ±1 standard deviation, `BAND_ALPHA` |

- Use the values in `scripts/pubstyle.py`. Family scales run from dark to light. Reserve red for the proposed method and its ablations when comparing methods.
- When a family has more than 5 members, use `ranked(n, dark=darkest color of the family, light=lightest color of the family)` to generate n steps of the same hue, dark to light like the arrays.
- Keep each method in the same color family across the paper. Within each plot type, reuse its exact colors.
- When several lines from the same family appear together, use different markers (`o`, `s`, `^`) and line styles (solid, dashed, dash-dot) in addition to color; do not rely on color shades alone.
- Condition palette (no proposed method, several meaningful conditions such as no intervention / intervention A / intervention B):
  - The control or no-intervention condition is `GRAY` (outline: black at 30% opacity, as `REFERENCE`); every other condition gets its own family, so hues differ widely and conditions stay apart at a glance.
  - Comparable elements use the same shade level in every family: fills `family[2]`, outlines `family[0]`, lines `LINE_COLORS` (e.g. `YELLOWS[2]` with a `YELLOWS[0]` outline). With no proposed method in the paper, red is free to use: fill `REDS[0]`, outline `OURS`.
  - Define the mapping once (e.g. `CONDITION_COLORS` in `figures/src/colors.py`) and import it in every figure script, so a condition keeps its color across the whole paper.

### Scatter plots

- Give each group a distinct hue. The four `scatter_kw(i)` colors are vermilion, ink blue, jade green and purple, in that order. Reserve vermilion for the proposed method when present.
- Use `alpha=0.9` for fills by default. Keep the thin edge opaque and in a darker shade of the same hue.
- If dense points obscure the distribution, reduce marker area (`s`) first. Lower fill opacity only if the points are still hard to distinguish.
- For overlapping groups and split distributions, put each panel's legend in the upper right with one entry per row. Use an opaque white background and a dark gray rectangular border to separate the legend markers from the data.
- For a split distribution, omit panel titles. Show all points in purple, then emphasize each subgroup in red or blue. Draw the other subgroup underneath with `scatter_muted_kw()`.
- Use `pad_ylim()` to leave room for the legend inside the axes.

### Choosing an encoding

- Bubble charts encode the third quantity by area. Keep a rectangular white legend in the upper right. Show only the circles and their values with units (e.g. 10M, 40M, 90M).
- Beeswarms preserve measured coordinates. Offset dots only across the unmeasured axis and hide its ticks. Name the observations and their count at the top left. For latency, mark the slowest request in red and point to it with its number alone. Put the unit on the axis.
- Radar charts use closed profiles on one shared scale. Draw thin dashed spokes and five equally spaced dashed rings without numeric labels. Put the metric, unit and direction below the frame (e.g. Accuracy (%) ↑).
- Horizontal bars start at zero. For ranked costs, highlight the largest in red and shade the rest from dark to light gray as values decrease.
- Stacked bars add only non-overlapping components in the same units. Keep their order fixed.
- Area charts fill from zero to the measured curve. For peak usage, mark the maximum in red and point to it with a matching arrow and value.

### Heatmaps

- Keep square cells and a vertical color bar aligned with the right edge of the grid. Use the annotation size for long scientific-notation ticks.

- For one score, map low to high through reversed `REDS` and then `OURS`. For signed values, center `RdBu` at zero. Use `GRAY` for cells with a separate meaning.
- Leave white gaps. Label every cell. Use 32 pt for values, axis titles and the color bar title. Use `is_dark()` to choose the higher-contrast text color (white if true, black otherwise).
- Bold the best value. Draw a dark outer border and a white inner border inside that cell, preserving the gap and the data fill. See `heatmap_sweep.py`.

## Layout

- Arrangement serves the comparison:
  - Put the comparison the claim is about on the axis of variation within one panel: bars or lines side by side are easier to compare than the same quantity in separate panels. When the claim compares conditions at the end of training, grouped bars beat training curves.
  - In a multi-panel figure, order panels by the explanation the reader should follow (what changed, then where, then what it implies), not by the order the experiments were run or by which result is the application.
  - Judge each panel by its plotting area inside the axes. Keep side-by-side line and bar panels wider than tall. Share repeated scales and labels, and move a wide legend above the row before reducing panel height. Leave more space between groups than within them.
  - For multiple panels, use `layout="constrained"` to give each gap only the room its labels need. `save()` preserves constrained and fixed layouts.
- y axis:
  - Bar charts comparing methods: when the claim is about ranking or gaps, use `tight_ylim()` to tighten to the data range and note in the caption that the y axis does not start at 0; fix it to 0 to 1 only when the claim is about absolute probabilities or proportions.
  - When two or more subplots are meant for readers to compare trends or levels, the y axes use the same range; split into subplots only when a single figure would be too cluttered. When each subplot's claim is compared only within that subplot, each uses its own range.
  - When line values span more than one order of magnitude, use a log scale and note (log) in the axis title. Bar charts do not use log scales.
  - When values in the same subplot differ greatly in size and the claim depends on the small values, move the large group into the caption or into another subplot.
- x axis (hyperparameters, data size): geometric sequences (1e-5, 1e-4, …) use a log axis with actual values; irregular grids are spaced evenly, noted in the caption. Scientific notation is applied uniformly per axis and cannot switch partway along the same axis: if any nonzero value satisfies `abs(x) < 0.01`, or all nonzero values satisfy `abs(x) >= 10^3`, use `axis_labels()` to show all ticks in scientific notation; otherwise keep all as regular numbers. So learning-rate axes consistently use scientific notation, and batch-size axes like `[64, 256, 1024, 4096]` consistently use integers. A coefficient of 1 is still written as `1 × 10^n`, not shortened to `10^n`. For actual continuous scientific-notation axes, use `set_sci_axis()`.
- Text in the figure:
  - With 10 bars or fewer, you may label values with `label_bars()`; label gaps only when the proposed method's winning margin is the point of the claim. Use only one main type of numeric label per figure.
  - Differences, cumulative values, proportions, and lead times that can be recomputed directly from the input data may be labeled; do not impute values or combine quantities with no scientific meaning.
  - If information such as the error bar definition or reference values is necessary for reading the figure, it may go in a separate legend area; the full definition still goes in the caption.
  - Event annotations label only the events the claim needs; when dense, specify each label's coordinates individually.
- Legend: when method names are in the legend, the x axis has no tick labels. The legend does not cover data: put it in a separate subplot (`legend_panel()`), in blank space at the top (`pad_ylim()`), or in a full column on the right.
- Lines:
  - Keep the proposed method's line and markers on top at crossings and overlapping points. Use `zorder=1` for fills, error bands and reference lines. Use `line_zorder(color)` for method lines and markers (2 for baselines and ablations, 3 for the proposed method).
- Add ↑ or ↓ after metric names to mark direction.
- Do not put numbers on the figure that cannot be verified from the input data, and do not arbitrarily average metrics of different natures; differences, cumulative values, and proportions may be derived from the raw columns.
- Font sizes, line widths, and color mappings are exactly consistent across a row of subplots.

## Output

- `save(fig, path)` writes a vector PDF for the paper and a 300 dpi PNG preview to open and check. The PDF embeds fonts as TrueType (`pdf.fonttype` 42), so text stays selectable and sharp when zoomed; put the PDF in the paper, not the PNG. When compressing the paper's PDF later, keep vectors and fonts rather than downsampling them to images.
- Figures are saved to the project's `figures/`, and the code that produces them goes in `figures/src/`.
- When running in an environment without a display, call `matplotlib.use("Agg")` before importing `pyplot` (the templates already do this).
