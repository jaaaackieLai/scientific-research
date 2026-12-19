"""Compile a directory of static SVG pages to one editable PowerPoint deck."""

import argparse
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

from equations import convert_math
from native_data import native
from paths_svg import (
    parse_svg_path,
    parse_svg_points,
    svg_path_to_absolute,
    normalize_path_commands,
    path_commands_to_drawingml,
    px_to_emu as emu,
)

SVG = "{http://www.w3.org/2000/svg}"
CAPS = {"round": "rnd", "square": "sq", "butt": "flat"}
JOINS = {"round": "round", "miter": "miter", "bevel": "bevel"}
STYLE = set(
    "fill stroke stroke-width stroke-linecap stroke-linejoin "
    "font-size font-family font-weight text-anchor".split()
)
FIELDS = dict(
    svg="width height viewBox",
    g="data-pptx-replace-with",
    rect="x y width height rx ry",
    circle="cx cy r",
    ellipse="cx cy rx ry",
    line="x1 y1 x2 y2",
    path="d",
    polygon="points",
    polyline="points",
    text="x y data-pptx-width data-pptx-height",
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


def label(shapes, e, style):
    text = (e.text or "").strip()
    if not text:
        raise ValueError("Empty text")
    size = float(style.get("font-size", 16))
    if not math.isfinite(size) or size <= 0:
        raise ValueError("Expected positive finite font size")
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
    if "font-family" in style:
        font.name = style["font-family"]
        ea = OxmlElement("a:ea")
        ea.set("typeface", font.name)
        run._r.get_or_add_rPr().append(ea)
    font.bold = style.get("font-weight") in ("bold", "600", "700", "800", "900")
    font.color.rgb = rgb(style.get("fill", "#000000"))
    convert_math(p, font.size.pt, str(font.color.rgb))
    return shape


def image_path(e, folder):
    ref = e.attrib["href"]
    if Path(ref).anchor or ":" in ref:
        raise ValueError("Use an image relative to the SVG directory")
    path = (folder / ref).resolve()
    if not path.is_relative_to(folder.resolve()) or path.suffix.lower() not in (".png", ".jpg", ".jpeg"):
        raise ValueError("Use a local PNG or JPEG inside the SVG directory")
    return path


def picture(shapes, e, folder):
    path = image_path(e, folder)
    x, y, w, h = (float(e.get(k, 0)) for k in ("x", "y", "width", "height"))
    if not all(map(math.isfinite, (x, y, w, h))) or min(w, h) <= 0:
        raise ValueError("Expected a finite image box with positive dimensions")
    with Image.open(path, formats=["PNG", "JPEG"]) as img:
        iw, ih = img.size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    box = (x + (w - pw) / 2, y + (h - ph) / 2, pw, ph)
    return shapes.add_picture(str(path), *map(emu, box))


def draw(shapes, e, parent, folder):
    t = tag(e)
    style = parent | {k: v for k, v in e.attrib.items() if k in STYLE}
    if t in ("title", "desc"):
        return
    if t == "g" and "data-pptx-replace-with" in e.attrib:
        shape = native(shapes, e)
    elif t == "g":
        shape = shapes.add_group_shape()
        for child in e:
            draw(shape.shapes, child, style, folder)
        if not len(shape.shapes):
            raise ValueError("Empty group")
    elif t == "image":
        shape = picture(shapes, e, folder)
    elif t == "text":
        shape = label(shapes, e, style)
    elif t in ("svg", "metadata"):
        raise ValueError(f"Misplaced {t}")
    else:
        shape = vector(shapes, e)
        if t != "line":
            paint(shape.fill, style.get("fill", "#000000"))
        paint(shape.line.fill, style.get("stroke", "none"))
        shape.line.width = emu(float(style.get("stroke-width", 1)))
        line = shape.element.spPr.get_or_add_ln()
        if "stroke-linecap" in style:
            line.set("cap", CAPS[style["stroke-linecap"]])
        if "stroke-linejoin" in style:
            line.append(OxmlElement("a:" + JOINS[style["stroke-linejoin"]]))
        # Remove inherited Office shape effects.
        preset = shape.element.find(qn("p:style"))
        if preset is not None:
            shape.element.remove(preset)
    if e.get("id"):
        shape.name = e.get("id")
    return shape


def check_element(e):
    t = tag(e)
    if t not in FIELDS:
        raise ValueError(f"Unsupported element {t}")
    extra = set(e.attrib) - STYLE - {"id"} - set(FIELDS[t].split())
    if extra or (len(e) and t not in ("svg", "g")):
        raise ValueError(f"Unsupported attributes or children on {t}: {sorted(extra)}")


def page_size(root, expected):
    x, y, w, h = map(float, root.attrib["viewBox"].split())
    if (tag(root) != "svg" or x or y or not (96 <= w <= 5376 and 96 <= h <= 5376)):
        raise ValueError('Expected viewBox="0 0 width height" with 96 to 5376 px per side')
    if expected is not None and expected != (w, h):
        raise ValueError(f"Expected {expected[0]:g} x {expected[1]:g} px, got {w:g} x {h:g}")
    return w, h


def build(folder, out):
    pages = sorted(folder.glob("*.svg"))
    if not pages or out.suffix.lower() != ".pptx":
        raise ValueError("Supply an SVG directory and a .pptx destination")
    deck = Presentation()
    canvas = None
    for page in pages:
        try:
            root = ET.parse(page).getroot()
            for e in root.iter():
                check_element(e)
            canvas = w, h = page_size(root, canvas)
            deck.slide_width, deck.slide_height = emu(w), emu(h)
            slide = deck.slides.add_slide(deck.slide_layouts[6])
            for child in root:
                draw(slide.shapes, child, root.attrib, page.parent)
            if not len(slide.shapes):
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
    args = parser.parse_args()
    try:
        build(args.folder, args.out)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
