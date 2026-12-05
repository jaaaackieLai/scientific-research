"""Compile a directory of static SVG pages to one editable PowerPoint deck."""

import argparse
import json
from native_data import native, READING_PX
from equations import convert_math
import math
import re
import unicodedata
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn
from pptx.oxml.xmlchemy import OxmlElement
from paths_svg import (
    parse_svg_path,
    parse_svg_points,
    svg_path_to_absolute,
    normalize_path_commands,
    path_commands_to_drawingml,
    px_to_emu as emu,
)

PALETTES = json.loads((Path(__file__).resolve().parents[1] / "assets/palettes.json").read_text(encoding="utf8"))
SVG = "{http://www.w3.org/2000/svg}"
STYLE = set(
    "fill stroke stroke-width font-size font-family font-weight text-anchor".split()
)
FIELDS = dict(
    svg="width height viewBox data-pptx-style",
    g="data-pptx-replace-with data-pptx-bounds",
    rect="x y width height rx ry",
    circle="cx cy r",
    ellipse="cx cy rx ry",
    line="x1 y1 x2 y2",
    path="d",
    polygon="points",
    polyline="points",
    text="x y data-pptx-width data-pptx-height data-pptx-role",
    image="x y width height href",
    metadata="type",
    title="",
    desc="",
)


def tag(e):
    return e.tag.removeprefix(SVG)


def rgb(value):
    if not re.fullmatch("#[0-9a-fA-F]{6}", value):
        raise ValueError(f"Expected #RRGGBB, got {value}")
    return RGBColor.from_string(value[1:])


def paint(fill, color):
    if color == "none":
        fill.background()
    else:
        fill.solid()
        fill.fore_color.rgb = rgb(color)


def vector(shapes, e):
    t = tag(e)

    def num(key):
        return float(e.get(key, 0))

    x, y = num("x"), num("y")
    w, h = num("width"), num("height")
    if t == "line":
        return shapes.add_connector(
            MSO_CONNECTOR.STRAIGHT, *(emu(num(k)) for k in ("x1", "y1", "x2", "y2"))
        )
    if t in ("rect", "circle", "ellipse"):
        kind = MSO_SHAPE.RECTANGLE
        radius = max(num("rx"), num("ry"))
        if t != "rect":
            kind = MSO_SHAPE.OVAL
            rx, ry = (num("r"),) * 2 if t == "circle" else (num("rx"), num("ry"))
            x, y, w, h = num("cx") - rx, num("cy") - ry, rx * 2, ry * 2
        elif radius:
            kind = MSO_SHAPE.ROUNDED_RECTANGLE
        if min(w, h) <= 0:
            raise ValueError("Expected positive shape dimensions")
        shape = shapes.add_shape(kind, *map(emu, (x, y, w, h)))
        if kind == MSO_SHAPE.ROUNDED_RECTANGLE:
            shape.adjustments[0] = min(0.5, radius / min(w, h))
        return shape
    if t == "path":
        d = e.attrib["d"]
    else:
        points = parse_svg_points(
            e.attrib["points"], min_points=3 if t == "polygon" else 2
        )
        d = (
            "M"
            + " L".join(f"{a} {b}" for a, b in points)
            + (" Z" if t == "polygon" else "")
        )
    commands = normalize_path_commands(svg_path_to_absolute(parse_svg_path(d)))
    xml, x, y, w, h = path_commands_to_drawingml(commands)
    if not xml:
        raise ValueError("Empty path")
    shape = shapes.add_shape(MSO_SHAPE.RECTANGLE, *map(emu, (x, y, w, h)))
    props = shape.element.spPr
    geom = parse_xml(
        f"<a:custGeom {nsdecls('a')}><a:avLst/><a:gdLst/><a:ahLst/>"
        f'<a:cxnLst/><a:rect l="l" t="t" r="r" b="b"/><a:pathLst>'
        f'<a:path w="{emu(w)}" h="{emu(h)}">{xml}</a:path></a:pathLst></a:custGeom>'
    )
    props.replace(props.prstGeom, geom)
    return shape


def label(shapes, e, style, check_reading_size):
    text = (e.text or "").strip()
    if not text:
        raise ValueError("Empty text")
    size = float(style.get("font-size", READING_PX))
    if e.get("data-pptx-role") not in (None, "metadata"):
        raise ValueError("Only metadata may be exempt from the reading size check")
    auxiliary = e.get("id") == "page-number" or e.get("data-pptx-role") == "metadata"
    if not math.isfinite(size) or size <= 0:
        raise ValueError("Expected positive finite font size")
    if check_reading_size and not auxiliary and size < READING_PX:
        raise ValueError(f"Reading text needs at least 32 px (24 pt): {text[:80]}")
    x, y = float(e.get("x", 0)), float(e.get("y", 0))
    width = size * (
        1 + sum(1.05 if unicodedata.east_asian_width(c) in "WF" else 0.68 for c in text)
    )
    width = float(e.get("data-pptx-width", width))
    height = float(e.get("data-pptx-height", size * 1.6))
    if not all(math.isfinite(v) and v > 0 for v in (width, height)):
        raise ValueError("Expected positive finite text box dimensions")
    factor, align = {
        "start": (0, PP_ALIGN.LEFT),
        "middle": (0.5, PP_ALIGN.CENTER),
        "end": (1, PP_ALIGN.RIGHT),
    }[style.get("text-anchor", "start")]
    shape = shapes.add_textbox(
        *map(emu, (x - width * factor, y - size * 1.12, width, height))
    )
    frame = shape.text_frame
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    frame.word_wrap = False
    frame.auto_size = MSO_AUTO_SIZE.NONE
    frame.vertical_anchor = MSO_ANCHOR.TOP
    p = frame.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    font = run.font
    font.size = emu(size)
    font.name = "Calibri"
    ea = OxmlElement("a:ea")
    ea.set("typeface", font.name)
    run._r.get_or_add_rPr().append(ea)
    font.bold = style.get("font-weight") in ("bold", "600", "700", "800", "900")
    font.color.rgb = rgb(style.get("fill", "#000000"))
    convert_math(p, font.size.pt, str(font.color.rgb))
    return shape


def picture(shapes, e, folder):
    ref = e.attrib["href"]
    if Path(ref).anchor or ":" in ref:
        raise ValueError("Use an image relative to the SVG directory")
    path = (folder / ref).resolve()
    if not path.is_relative_to(folder.resolve()) or path.suffix.lower() not in (".png", ".jpg", ".jpeg"):
        raise ValueError("Use a local PNG or JPEG inside the SVG directory")
    x, y, w, h = (float(e.get(k, 0)) for k in ("x", "y", "width", "height"))
    if not all(map(math.isfinite, (x, y, w, h))) or min(w, h) <= 0:
        raise ValueError("Expected a finite image box with positive dimensions")
    with Image.open(path, formats=["PNG", "JPEG"]) as img:
        iw, ih = img.size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    box = (x + (w - pw) / 2, y + (h - ph) / 2, pw, ph)
    return shapes.add_picture(str(path), *map(emu, box))


def draw(shapes, e, parent, folder, check_reading_size):
    t = tag(e)
    style = parent | {k: v for k, v in e.attrib.items() if k in STYLE}
    if t in ("title", "desc"):
        return
    if t == "g" and "data-pptx-replace-with" in e.attrib:
        shape = native(shapes, e, PALETTES[parent["data-pptx-style"]])
    elif t == "g":
        shape = shapes.add_group_shape()
        for child in e:
            draw(shape.shapes, child, style, folder, check_reading_size)
        if not len(shape.shapes):
            raise ValueError("Empty group")
    elif t == "image":
        shape = picture(shapes, e, folder)
    elif t == "text":
        shape = label(shapes, e, style, check_reading_size)
    elif t in ("svg", "metadata"):
        raise ValueError(f"Misplaced {t}")
    else:
        shape = vector(shapes, e)
        if t != "line":
            paint(shape.fill, style.get("fill", "#000000"))
        paint(shape.line.fill, style.get("stroke", "none"))
        shape.line.width = emu(float(style.get("stroke-width", 1)))
        # Remove inherited Office shape effects.
        preset = shape.element.find(qn("p:style"))
        if preset is not None:
            shape.element.remove(preset)
    if e.get("id"):
        shape.name = e.get("id")


def paginate(root, width, height, index, total):
    markers = [e for e in root.iter() if e.get("id") == "page-number"]
    if len(markers) > 1 or (markers and (markers[0] not in root or tag(markers[0]) != "text")):
        raise ValueError("Use one root-level text element for page-number")
    if markers:
        marker = markers[0]
    else:
        scale = min(width / 1280, height / 720)
        marker = ET.SubElement(root, SVG + "text", {
            "id": "page-number", "x": str(width - 64 * scale),
            "y": str(height - 27 * scale), "font-size": str(18 * scale),
            "text-anchor": "end", "fill": PALETTES[root.attrib["data-pptx-style"]]["muted"],
        })
    marker.text = f"{index:02} / {total:02}"


def apply_palette(root, target):
    source = root.get("data-pptx-style", "S01")
    target = target or source
    if source not in PALETTES or target not in PALETTES:
        raise ValueError(f"Unknown slide style {source} or {target}")
    palette = PALETTES[target]
    if source != target:
        colors = {old: palette[key] for key, old in PALETTES[source].items()}
        for element in root.iter():
            for attr in ("fill", "stroke"):
                old = element.get(attr, "").upper()
                if old in colors:
                    element.set(attr, colors[old])
    root.set("data-pptx-style", target)
    root.attrib.setdefault("fill", palette["ink"])
    return palette


def build(folder, out, *, check_reading_size=True, style=None):
    pages = sorted(folder.glob("*.svg"))
    if not pages or out.suffix.lower() != ".pptx":
        raise ValueError("Supply an SVG directory and a .pptx destination")
    deck = Presentation()
    canvas = None
    for index, page in enumerate(pages, 1):
        try:
            root = ET.parse(page).getroot()
            for e in root.iter():
                t = tag(e)
                if t not in FIELDS:
                    raise ValueError(f"Unsupported element {t}")
                extra = set(e.attrib) - STYLE - {"id"} - set(FIELDS[t].split())
                if extra or (len(e) and t not in ("svg", "g")):
                    raise ValueError(
                        f"Unsupported attributes or children on {t}: {sorted(extra)}"
                    )
            x, y, w, h = map(float, root.attrib["viewBox"].split())
            if (
                tag(root) != "svg"
                or x
                or y
                or min(w, h) <= 0
                or canvas not in (None, (w, h))
            ):
                raise ValueError(
                    'Use the same viewBox="0 0 width height" on every page'
                )
            canvas = w, h
            deck.slide_width, deck.slide_height = emu(w), emu(h)
            slide = deck.slides.add_slide(deck.slide_layouts[6])
            palette = apply_palette(root, style)
            paint(slide.background.fill, palette["paper"])
            paginate(root, w, h, index, len(pages))
            for child in root:
                draw(slide.shapes, child, root.attrib, page.parent, check_reading_size)
            if not any(shape.name != "page-number" for shape in slide.shapes):
                raise ValueError("Empty slide")
        except (ValueError, KeyError, TypeError, ET.ParseError) as exc:
            raise ValueError(f"{page}: {exc}") from exc
    data = BytesIO()
    deck.save(data)
    data.seek(0)
    if len(Presentation(data).slides) != len(pages):
        raise ValueError("Slide count mismatch")
    with out.open("xb") as dest:
        dest.write(data.getvalue())
    print(f"{out} ({len(pages)} slides)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--style", choices=sorted(PALETTES), help="Remap palette colors across all slides")
    size = parser.add_mutually_exclusive_group()
    size.add_argument("--check-reading-size", action="store_true",
                      help=argparse.SUPPRESS)  # Backward-compatible spelling of the default.
    size.add_argument("--allow-small-text", dest="check_reading_size", action="store_false",
                      help="Legacy previews only: allow reading text below 24 pt")
    parser.set_defaults(check_reading_size=True)
    args = parser.parse_args()
    try:
        build(args.folder, args.out, check_reading_size=args.check_reading_size, style=args.style)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
