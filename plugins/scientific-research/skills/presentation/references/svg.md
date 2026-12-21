# SVG export specification

The exporter sorts files by name and creates one slide per SVG. Name files sequentially, starting with `001.svg` and `002.svg`. Use the same `viewBox="0 0 width height"` on every slide. Specify coordinates and dimensions as unitless numbers. One inch equals 96 px.

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720">
  <g id="input">
    <rect x="40" y="40" width="180" height="80" fill="none" stroke="#000000"/>
    <text x="60" y="90">Input</text>
  </g>
  <text id="formula" x="40" y="200" data-pptx-width="400" data-pptx-height="100">\(y=\frac{x}{2}\)</text>
  <g id="values" data-pptx-replace-with="table">
    <metadata type="application/json">
      {"x":40,"y":280,"width":600,"height":120,
       "columns":["Variable","Value"],"rows":[["x","4"],["y","2"]]}
    </metadata>
  </g>
</svg>
```

## Reuse SVG components

Check the artwork and groups the user specifies first, then project assets, then the [model architecture templates and icons](diagram-assets.md). Draw only missing components. Work on copies.

Reuse the source group that shows the complete state change when available. Unless the user requests a different marker, preserve the shapes, fills, opacity, outlines, patterns, and symbols that identify each state. You may scale proportionally, crop, or rearrange components as long as readers can still match each marker to the same element across diagrams and branches.

Run the following commands from the skill directory with an existing output directory. Omit `--group` to extract the whole image.

```sh
python scripts/extract.py assets/ml-visuals-icons/module.svg "<work>/pages/001.svg" --group module-rounded
python scripts/export.py "<work>/pages" "<work>/module.pptx"
```

The extractor records the source filename and requested group ID in the new SVG's `desc`. It adjusts the origin using the original `viewBox` to preserve the component's position on the canvas. For dimensions under 96 px, it adds space on the right or bottom. It resolves nested translations and positive uniform scaling and applies inherited colors, font sizes, and stroke styles. The original file retains its accessibility markup.

To reuse only the component, insert the exported `g` into a copy of the slide and ensure all IDs are unique. Preserve text and editable shapes. Compare the PowerPoint result with the original artwork. Check position, shape, and color, and confirm that users can edit each object within the group separately.

For skew, clipping, dashed lines, `use`, `tspan`, or other unsupported effects, locate the component using the error message. Choose an unaffected group or recreate the effect with supported elements in a copy and retry. Never discard the effect or rasterize the entire diagram.

The exporter rejects `opacity` and `fill-opacity`. When transparency [conveys a state](diagram-colors.md#choose-colors) over a uniform background, use the equivalent opaque color on that background in the export copy. Compare the PowerPoint rendering with the source to verify that the same elements remain distinguishable.

## Text, shapes, and external images

Do not nest `svg` elements in a slide or reference an SVG through `image`. For `stroke-linecap`, use `butt`, `round`, or `square`. For `stroke-linejoin`, use `miter`, `round`, or `bevel`.

- The exporter stacks objects in document order. Use `g` to group objects and `id` to name them in the Selection Pane.
- Use one `text` element per line. The `y` coordinate sets the baseline. You can set `font-family`, `font-size`, `font-weight="bold"`, and `text-anchor` (`start`, `middle`, or `end`). The exporter estimates text box dimensions unless you specify `data-pptx-width` and `data-pptx-height`.
- Supported shapes are `rect`, `circle`, `ellipse`, `line`, `polygon`, `polyline`, and `path`. Set colors and strokes with `fill`, `stroke`, and `stroke-width`. Use `#RRGGBB` for colors and `fill="none"` for no fill.
- Insert external images with `<image href="figures/result.png" x="40" y="80" width="600" height="400"/>`. Keep PNGs and JPEGs in the SVG directory or a subdirectory. The exporter centers the image and preserves its aspect ratio. Use a separate `text` element for the caption.
- Check the experiment and version against the [experimental table and figure guidelines](../SKILL.md#experimental-tables-and-figures) before export. Copy the matching PNG into `tables/` or `figures/` under the SVG directory and insert it using a relative path. Use `image` for experimental tables as well. Reserve the native table syntax below for explanatory tables.
- The exporter does not support CSS, `transform`, `tspan`, gradients, filters, or remote images.

## Native tables and equations

The exporter converts the example's `values` group into a native table. Each row must have as many cells as there are entries in `columns`. The optional `"widths":[1,3]` sets relative column widths with one positive number per column. Columns have equal widths by default.

Use `\(…\)` to mark native equations in a `text` element or table cell. In JSON strings, escape backslashes as in `"\\(x^2\\)"`. The exporter supports a subset of math syntax.

- Use `x_i^2`, `\frac{a}{b}`, and `\sqrt{x}` for subscripts and superscripts, fractions, and roots.
- Use `\sum_{i=1}^{n}{x_i}` and `\int_0^1{x}` for sums and integrals.
- Use `\matrix{a&amp;b\\c&amp;d}` for a matrix. Give each row the same number of columns.
- Supported functions and symbols include `\mathrm{FFN}`, `\operatorname{ReLU}`, `\softmax`, `\log`, `\alpha`, and `\times`.

Check tables and equations after export. Standard SVG viewers skip table metadata and show the equation source text.
