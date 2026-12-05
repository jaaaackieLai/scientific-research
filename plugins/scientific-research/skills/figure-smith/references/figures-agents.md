# Figures

Made with the figure-smith skill. Read this file before making, changing, or reviewing any figure here: it overrides figure-smith's defaults, so every figure in this project keeps one style. Record decisions, not figure-smith's defaults: a line belongs here when the next figure could otherwise be drawn differently. Add each new figure and each new decision in the same change as the figure.

## Conventions

- Proposed method: <name>, `OURS`; its ablations `REDS`, its scatter points `SCATTER[0]` (or: no proposed method; control <name>, `GRAY`)
- Colors: <where the method or condition → fill, line and scatter colors lives, e.g. `src/colors.py`, imported by every script>
- Families: <family>: <methods>, `<PALETTE>` (one line per family)
- Legend: <e.g. a separate panel with `legend_panel()`>
- Y axis: <e.g. `tight_ylim()` for method comparisons; the caption says it does not start at 0>
- Error bars and bands: <e.g. ±1 standard deviation over 5 seeds>
- Other: <any choice that differs from or is not covered by figure-smith's `style.md`>

## Figures

| Output | Script | Claim | Data | Started from |
|---|---|---|---|---|
| `<name>.pdf` | `src/<name>.py` | <the one conclusion the figure supports> | `<raw data path>` | <figure-smith template, or another script in `src/`> |
