# Batch validation and visual review

The main agent runs the tools and corrects the artwork. Run the commands below from the skill directory. After each correction, validate, export, and render the affected slides again, then ask the reviewer to recheck them.

## 1. Validate SVGs for export

Prepare the slides according to the [SVG specification](svg.md). The validator checks SVGs directly inside the specified directory in filename order. Use the same canvas size throughout a batch. Each dimension must be between 96 and 5376 px. For method diagrams, the default minimum font size is 20 pt, the size of secondary annotations. For full slides with citations and slide numbers, use `--min-font-pt 12` as the layout requires. Check the final font size of each element against its role separately.

```sh
python scripts/validate.py "<work>/pages" --json "<work>/validation.json"
```

Check only explicitly specified alignments. When the task requires these checks, add `--align "<work>/align.json"`. The example checks the horizontal centers of squares in two rows, column by column. Specify distances in SVG pixels. The default tolerance is 0. Supported axes are `left`, `cx`, `right`, `top`, `cy`, and `bottom`.

```json
{
  "001.svg": [
    {"axis":"cx", "reference":"a", "targets":["c"], "tolerance":1},
    {"axis":"cx", "reference":"b", "targets":["d"], "tolerance":1}
  ]
}
```

- The validator identifies elements by filename and ID. For elements without IDs, it uses the tag and document order. Fix every ERROR before export. Errors include blank or duplicate IDs, missing images, unsupported export formats, shapes outside the canvas, and failed alignment checks.
- Send each WARNING to the reviewer. The validator uses bounding boxes to estimate text bounds, curve control point and stroke overflow, and occlusion. It estimates line contrast against the nearest underlying solid rectangle that contains the element, or against white. It warns below 3:1. Inspect the actual rendering for images and complex backgrounds.
- Exit code 0 means no confirmed errors, though warnings may remain. Code 1 indicates file errors. Code 2 indicates invalid arguments or rules. You may reuse the report path after corrections.

## 2. Render

Install dependencies from `requirements.txt`. SVG rendering uses resvg-py. PPTX rendering requires Windows, PowerPoint, and pywin32. Use `--pair` only when the SVGs and PPTX slides match one to one in the same order.

```sh
python scripts/render.py "<work>/pages" "<work>/review" --pptx "<work>/deck.pptx" --pair
```

For SVG-only review, omit `--pptx` and `--pair`. For an existing presentation without SVGs, omit the pages directory and `--pair`. For local edits, review only the requested slides. Use related slides solely as references in round 2. When placing artwork in a template, use the work log to map each image to its slide number.

Each run creates a new directory. Use only PNGs listed in the current `render.json`. Resolve paths relative to the report. Check the rendering tools, slide numbers, failures, and `unverified` entries. If a renderer is missing, keep successful results and list outstanding checks. Inspect native tables and equations in the final PowerPoint output.

## 3. Request independent review

1. Start `scientific-research:presentation-reviewer` without conversation history. In Codex or any environment without this role, start a fresh general-purpose sub-agent with read-only access and give it the [reviewer instructions](../roles/presentation-reviewer.md). For round 1, supply only figure numbers and PNG paths. Prefer rendered slides. If unavailable, supply rendered SVGs. Ask the reviewer to report its interpretation before proceeding.
2. Give the same reviewer both sets of renderings, the slide mapping, the validation report, and the permitted sources. For repeated states, include the source artwork and group IDs where applicable, the corresponding overview and detail slides, and any marker changes the user requested. Include these references even for a single-slide edit. Withhold research material for layout-only reviews. Request a round 2 report for each slide under review. The main agent corrects issues and repeats the checks. If a change affects the diagram's meaning, start a fresh reviewer for a new interpretation.
3. If the environment cannot start a sub-agent, the main agent follows the reviewer instructions and discloses at delivery that the review lacked independence. Record the rendering tools, slides reviewed, corrections and their outcomes, and outstanding checks.
