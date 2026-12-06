---
name: table-smith
description: Use when the user wants to make, modify, review, or render paper tables in LaTeX (main result comparisons, ablations, tables with multiple datasets or metrics). Produces cropped PDF and PNG previews. Trigger phrases such as "make a table for me", "organize the results into a table", "how can I improve this table", "ablation table", "this table doesn't look professional". Not for Word, Excel, or Markdown tables.
---

# table-smith

One table answers only one question (e.g. "is the proposed method best on every metric"). First decide which two directions the reader will compare (row vs. row, column vs. column), then lay it out.

## Confirm before starting

If anything is missing, ask first; when there is no one to ask, decide yourself and list what you decided when delivering:
- Whether each metric is higher-is-better or lower-is-better (determines where bold and underline go)
- Whether there are standard deviations from multiple runs
- Which row is the proposed method

## Templates

All templates use `booktabs` three rules, caption on top, `\resizebox` to scale to column width, and `mean $\pm$ std`. Copy and then change the content; read values from the raw result files, do not copy them by hand.

Save output tables as `.tex` files in the project's `tables/` folder (e.g. `tables/main_results.tex`), and include them in the paper with `\input{tables/...}`.

For a presentation, prepare the experimental results table from the same files and give `presentation` the matching `.tex`, cropped PDF, and PNG paths.

| Template | Difference |
|---|---|
| `scripts/table_template.tex` | **Use by default**. |
| `scripts/multi_dataset_template.tex` | **Multiple datasets**. Dataset in the first column with `\multirow{n}{*}{Dataset}`, methods in the second column, one row group per dataset separated by `\midrule`; includes a yes/no `\checkmark` property column |
| `scripts/ablation_template.tex` | **Ablation**, single dataset. Module columns use `\checkmark`, and upper grouped headers (Components / Metrics) are separated with `\cmidrule` instead of vertical lines |
| `scripts/ablation_multi_dataset_template.tex` | **Ablation, multiple datasets**. One block per dataset stacked vertically, separated by a thick `\midrule[\heavyrulewidth]`; each block repeats the full two-level header, with the dataset name in place of "Metrics" |

Required packages: `booktabs`, `graphicx` (`\resizebox`), `amssymb` (`\checkmark`), `multirow` (when there are merged rows).

## Compile and preview

After creating or changing a table, run [scripts/render_table.py](scripts/render_table.py). It compiles with Tectonic, crops the PDF around all visible content with **2 mm on each side**, then renders a **200 DPI PNG**. Change the resolution with `--dpi`.

Requires Python 3.10+, Tectonic, and Poppler's `pdftoppm` on `PATH`, plus `python -m pip install -r <skill-dir>/requirements.txt`. The script supports Windows and Linux. Tectonic may download support files on its first run. On Ubuntu/Debian, Poppler is available as `poppler-utils`; install Tectonic separately.

```bash
python <skill-dir>/scripts/render_table.py tables/main_results.tex
python <skill-dir>/scripts/render_table.py tables/main_results.tex --dpi 300
```

- Input is one self-contained table fragment, as in the templates. The script supplies an `article` document, the required packages, and a 170 mm text width. Paper-specific fonts or macros require adapting the wrapper before rendering.
- Output defaults to `<source-stem>.pdf` and `<source-stem>.png` beside the `.tex`; use `--output-dir` to select another directory. The source stays unchanged.
- Crop detection includes captions, symbols, and rules. The PDF stays vector-based; rasterization rounds PNG margins to pixels. Multiple-page output is rejected instead of losing pages.
- On compilation failure, inspect the reported `.log`, fix the source or dependencies, and rerun. Report the failure if unresolved. Previous PDF/PNG files remain unchanged and must not be presented as current results.
- Inspect the PNG before delivery. Confirm the title, merged cells, math symbols, and rules are complete, then show the PNG and provide the source and PDF paths.

## Row and column arrangement

- **Metrics always go on the top horizontal axis**: metrics such as ACC and F1 are columns and methods are rows, so the reader compares the same metric vertically. Do not move metrics to rows.
- **Multiple datasets go in the first column**, not in grouped headers (except ablations, see below): add a `Dataset` column before `Method`, write each dataset once with `\multirow{n}{*}{APAVA}` (n = number of methods), leave that cell empty in the group's other rows, and separate dataset groups with `\midrule`. Use `scripts/multi_dataset_template.tex`.
- **Binary attributes get their own `\checkmark` column**: when rows differ by a yes/no property (e.g. channelwise or not, with or without pretraining, a module on or off), do not encode it as a suffix in the method name such as `SoftCLT (channelwise)`. Keep the base method name and add one column per property (header = property name), with `\checkmark` if it applies and blank if not. The same applies to ablations, where each module is such a property.
- **The proposed method always goes in the last row** (of every dataset group); in ablations the full model is the proposed method, and also goes in the last row. The proposed method's name may be bold (e.g. `\textbf{Ours}`).

## Layout rules (Püschel, *Small Guide to Making Nice Tables*)

1. **No vertical lines**.
2. **No boxed cells**: use only three horizontal rules, `\toprule` (table top), `\midrule` (below the header), `\bottomrule` (table bottom).
3. **No double rules**, no `\hline`; always use booktabs commands.
4. **Increase row spacing**: `\renewcommand{\arraystretch}{1.2}` (or 1.3), placed after `\centering`.
5. **When unsure, align left**: text columns align left (`l`); numeric columns center or right, with consistent decimal places within a column.
6. **The first column also needs a header**; do not leave it blank.
7. **Remove left and right edge padding**: `\begin{tabular}{@{}l...@{}}`.
8. **Grouped headers**: upper level uses `\multicolumn{n}{c}{...}`, followed by `\cmidrule(lr){a-b}` drawn only under that group; groups can be separated by an empty column (`\phantom{abc}`).
9. **Grouped rows**: the group name gets its own row (e.g. `\textit{CNN-based}`); use `\midrule` or `\addlinespace` between groups, do not add a rule to every row.
10. **Caption above the table**, with units when needed; supplementary notes go in footnotes below the table, not stuffed into cells.
11. When math symbols are needed, use the default roman font; do not switch to sans serif.

## Highlighting rules

- Use regular weight for column headers, grouped headers (`Components`, `Metrics`), module names, and dataset names. Reserve bold for the proposed method's name (e.g. `Ours`) and best numeric results.
- **Best**: `\textbf{}`; **second best**: `\underline{}`. Compare each column (each metric) separately, according to that metric's direction; with multiple datasets, compare only within the same dataset group.
- With standard deviations, mark the whole cell: `\textbf{0.694 $\pm$ 0.001}`.
- When tied for best, bold all of them, and do not mark a second best in that case.
- **Ablations**: one column per module, `\checkmark` if used, blank if not; the full model goes in the last row. See `scripts/ablation_template.tex`.
- **Ablations on multiple datasets**: stack one block per dataset vertically (not side by side, not a `Dataset` column), separating blocks with `\midrule[\heavyrulewidth]` so they stand out from the thinner header `\midrule`; each block repeats the two-level header with the dataset name as the upper metric header, and the full model is the last row of every block. Compare bold/underline within each block only. See `scripts/ablation_multi_dataset_template.tex`.

## Checks before delivery

- Metrics on the top horizontal axis, proposed method in the last row (of every dataset group)
- Multiple datasets: `Dataset` first column with `\multirow`, groups separated by `\midrule`; for ablations, vertically stacked blocks with the dataset name in each block's header
- Yes/no properties are `\checkmark` columns, not suffixes in method names
- No extra vertical lines, `\hline`, or double rules
- Bold and underline in each column follow that metric's direction, with only one best (unless tied)
- Consistent decimal places within a column, with spaces around `$\pm$`
- `\caption` comes before `\label`, and `\label` starts with `tab:`
- Table files go in `tables/`
- Compile the current source and inspect the cropped PNG using the workflow above
