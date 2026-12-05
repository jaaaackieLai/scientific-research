"""Editable PowerPoint tables."""
import json
import math
from pptx.dml.color import RGBColor
from pptx.oxml.xmlchemy import OxmlElement
from paths_svg import px_to_emu
from equations import convert_math

READING_PX = 32


def number(x):
    if type(x) not in (int, float) or not math.isfinite(x):
        raise ValueError("Expected finite numeric data")
    return x


def add_table(shapes, box, d, palette):
    rows = [d["columns"], *d["rows"]]
    n = len(rows[0])
    if not n or any(not isinstance(row, list) or len(row) != n for row in rows):
        raise ValueError("Use a rectangular table")
    frame = shapes.add_table(len(rows), n, *box)
    table = frame.table
    table.first_row = True
    if "widths" in d:
        widths = d["widths"]
        if not isinstance(widths, list) or len(widths) != n or any(number(w) <= 0 for w in widths):
            raise ValueError("Supply one positive width weight per column")
        total = number(sum(widths))
        sizes = [round(box[2] * (w / total)) for w in widths[:-1]]
        sizes.append(box[2] - sum(sizes))
        if min(sizes) <= 0:
            raise ValueError("Column too narrow")
        for column, size in zip(table.columns, sizes):
            column.width = size
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            if isinstance(value, (dict, list)):
                raise ValueError("Use plain cell values")
            cell = table.cell(i, j)
            cell.text = "" if value is None else str(value)
            cell.fill.solid()
            color = palette["header" if not i else "paper"]
            cell.fill.fore_color.rgb = RGBColor.from_string(color[1:])
            # Keep Office's default grid and theme colors out of the slide palette.
            props = cell._tc.get_or_add_tcPr()
            for side in reversed("LRTB"):
                edge = OxmlElement("a:ln" + side)
                edge.append(OxmlElement("a:noFill"))
                props.insert(0, edge)
            for p in cell.text_frame.paragraphs:
                p.font.name = "Calibri"
                p.font.size = px_to_emu(READING_PX)
                p.font.bold = not i
                p.font.color.rgb = RGBColor.from_string(palette["ink"][1:])
                convert_math(p, p.font.size.pt, str(p.font.color.rgb))
    return frame


def native(shapes, e, palette):
    kind = e.get("data-pptx-replace-with")
    markers = [c for c in e if c.tag.rsplit("}", 1)[-1] == "metadata"]
    if len(markers) != 1 or markers[0].get("type") != "application/json":
        raise ValueError("Expected one JSON metadata element")
    d = json.loads(markers[0].text)
    if kind != "table":
        raise ValueError("Only tables are supported. Supply finished figures as local PNG or JPEG images.")
    fields = {"columns", "rows", "widths"}
    keys = ("x", "y", "width", "height")
    if set(d) - set(keys) - {"name"} - fields:
        raise ValueError(f"Unsupported {kind} metadata fields: {sorted(d)}")
    box = [px_to_emu(number(d[k])) for k in keys]
    if min(box[2:]) <= 0:
        raise ValueError("Expected positive frame size")
    return add_table(shapes, box, d, palette)
