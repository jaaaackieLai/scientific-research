# Checklist

Confirm item by item before delivering a figure you made; when reviewing the user's figure or code, also check item by item, and for each problem state the location, the reason, and the fix.

- Highlight the proposed method in red. Baseline lines use the second-darkest shade of their bar family. Keep data lines opaque with 10 pt markers. Use distinct scatter groups. For condition comparisons, use gray for the control and a consistent hue per condition.
- At crossings and overlapping points, the proposed method's line and markers remain above baseline/ablation lines, reference lines, and fills/error bands; explicit `zorder` preserves this even when another method is plotted later
- Gaps are visible: no row of bars at almost the same height
- The comparison the claim is about sits on one axis of variation, not split across panels
- Panels follow the order of the explanation; gaps within a group are smaller than gaps between groups
- All text in the figure is in English, including titles and legends. Keep only the values the claim needs and move other explanations to the caption.
- Check that metric arrows render. If Graphik Regular was unavailable, report the fallback font.
- Every number in the figure can be recomputed directly from the user's data; differences, cumulative values, proportions, and lead times are allowed, but no imputed values or arbitrary merging of different metrics
- Every measured axis has a name and unit, and metric direction is marked
- Every data panel has a complete rectangular frame. Only radar charts have interior guides, with dashed rings and spokes and no numeric tick labels.
- Size keys, observations and peak annotations stay clear of the data. Highlights and arrowheads identify the correct measured values.
- Very small or very large values use scientific notation according to the rules, keeping the coefficient `1 ×` before `10^n`
- The legend does not cover data, and labels do not overlap
- The whole figure uses the preset for its paper placement. Count data panels only, excluding legends, color bars and twin axes.
- Check single-column frames at their final width. Compare the axes edges with the scatter example and check for clipped labels. Keep the heatmap color bar on the right.
- At paper width, check each line or bar panel's proportions. Look for tall, narrow plots, cramped marks, and gaps that separate related panels. Compare the exported layout visually.
- Subplots meant for comparing trends use the same y range; when the y axis does not start at 0, note it in the suggested caption
- What error bars and error bands represent (standard deviation, 95% confidence interval, number of runs) is explained at least in the legend area or the suggested caption
- Colors, method roles, and layout follow the project's `figures/AGENTS.md`, so the figure matches the others in the same paper; the figure and any new decision are recorded there
- Heatmaps: every cell shows its value in the higher-contrast text color; neighboring values are distinguishable by shade; the best cell is bold and framed with a dark outer border and a white inner border inside its own area, without reaching into the white gap
- Scatter plots use a distinct `SCATTER` hue per group. For dense points, reduce marker area before lowering fill opacity (default 0.9). Keep the 0.8 pt edges opaque and in the same hue. Keep the legend inside the axes without covering points.
- After plotting, actually open the output PNG and look at it once
- Places where you decided on your own (method families, tick choices, etc.) are listed when delivering
