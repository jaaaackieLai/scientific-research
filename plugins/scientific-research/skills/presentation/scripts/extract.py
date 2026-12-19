"""Extract an editable SVG component on its original viewBox canvas."""

import argparse
import math
import re
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import ImageColor

from export import CAPS, FIELDS, JOINS, STYLE, SVG, tag
from paths_svg import parse_svg_path, parse_svg_points, svg_path_to_absolute


def numbers(value):
    values = [float(v) for v in re.split(r"\s*,\s*|\s+", value.strip())]
    if not all(map(math.isfinite, values)):
        raise ValueError(f"Non-finite number in {value}")
    return values


def transform(parent, value):
    """Compose positive uniform scale and translation in SVG order."""
    scale, x, y = parent
    rest = value.strip()
    while rest:
        match = re.match(r"(\w+)\s*\(([^()]*)\)", rest)
        if not match:
            raise ValueError(f"Invalid transform {rest}")
        name, args = match.groups()
        a = numbers(args)
        if name == "translate" and len(a) in (1, 2):
            x += scale * a[0]
            y += scale * (a[1] if len(a) == 2 else 0)
        elif name == "scale" and len(a) in (1, 2) and a[0] == a[-1] > 0:
            scale *= a[0]
        else:
            raise ValueError(f"Unsupported transform {match.group()}")
        rest = rest[match.end() :].lstrip().removeprefix(",").lstrip()
    return scale, x, y


def move_path(value, scale, dx, dy):
    parts = []
    for command in svg_path_to_absolute(parse_svg_path(value)):
        args = command.args
        start = 0
        if command.cmd == "A":
            args[0] *= scale
            args[1] *= scale
            args[3:5] = map(int, args[3:5])  # SVG arc flags must be literal 0 or 1.
            start = 5  # Rotation and arc flags do not change.
        for i in range(start, len(args), 2):
            args[i] = args[i] * scale + dx
            args[i + 1] = args[i + 1] * scale + dy
        parts.append(command.cmd + " ".join(map(str, args)))
    return " ".join(parts)


def prepare_node(node):
    """Strip accessibility metadata from the export copy and check SVG support."""
    t = tag(node)
    if t not in FIELDS or t in ("metadata", "image"):
        raise ValueError(f"Unsupported element {t}")
    for key in list(node.attrib):
        if key == "role" or key.startswith("aria-"):
            del node.attrib[key]
    allowed = STYLE | {"transform", "id"} | set(FIELDS[t].split())
    extra = set(node.attrib) - (allowed - {"data-pptx-replace-with"})
    if extra:
        raise ValueError(f"Unsupported {t} attributes: {sorted(extra)}")
    if len(node) and t not in ("svg", "g"):
        raise ValueError(f"Unsupported child {tag(node[0])} in {t}")
    for key, choices in (("stroke-linecap", CAPS), ("stroke-linejoin", JOINS)):
        if key in node.attrib and node.get(key) not in choices:
            raise ValueError(f"Unsupported {key}: {node.get(key)}")
    if t == "rect" and "rx" in node.attrib and "ry" in node.attrib:
        if float(node.attrib["rx"]) != float(node.attrib["ry"]):
            raise ValueError("Unequal rx and ry on a rounded rectangle")


def flatten(node, parent, inherited):
    t = tag(node)
    prepare_node(node)
    if t == "svg":
        raise ValueError("Nested svg")
    if t in ("title", "desc"):
        return
    matrix = transform(parent, node.attrib.pop("transform", ""))
    style = inherited | {k: node.attrib.pop(k) for k in STYLE if k in node.attrib}
    if t == "g":
        for child in node:
            try:
                flatten(child, matrix, style)
            except (KeyError, ValueError) as exc:
                name = child.get("id", tag(child))
                raise ValueError(f"{name}: {exc}") from exc
        return
    scale, dx, dy = matrix
    for key in ("fill", "stroke"):
        color = style.get(key, "")
        if color and color != "none":
            rgb = ImageColor.getrgb(color)
            if len(rgb) != 3:
                raise ValueError(f"Unsupported alpha in {color}")
            style[key] = "#%02X%02X%02X" % rgb
    node.attrib.update(style)
    if t == "path":
        node.set("d", move_path(node.attrib["d"], scale, dx, dy))
    elif t in ("polygon", "polyline"):
        points = parse_svg_points(
            node.attrib["points"], min_points=3 if t == "polygon" else 2
        )
        node.set(
            "points", " ".join(f"{x * scale + dx},{y * scale + dy}" for x, y in points)
        )
    else:
        pairs = {
            "line": [("x1", "y1"), ("x2", "y2")],
            "circle": [("cx", "cy")],
            "ellipse": [("cx", "cy")],
        }
        for x, y in pairs.get(t, [("x", "y")]):
            node.set(x, str(scale * float(node.get(x, 0)) + dx))
            node.set(y, str(scale * float(node.get(y, 0)) + dy))
    if t == "text":
        if (
            node.get("stroke", "none") != "none"
            and float(node.get("stroke-width", 1)) > 0
        ):
            raise ValueError("Unsupported text stroke")
        node.attrib.setdefault("font-size", "16")
    if node.get("stroke", "none") != "none":
        node.attrib.setdefault("stroke-width", "1")
    for key in (
        "width",
        "height",
        "r",
        "rx",
        "ry",
        "font-size",
        "stroke-width",
        "data-pptx-width",
        "data-pptx-height",
    ):
        if key in node.attrib:
            node.set(key, str(scale * float(node.get(key))))


def extract(source, output, group):
    root = ET.parse(source).getroot()
    if tag(root) != "svg" or any(tag(n) == "style" for n in root.iter()):
        raise ValueError("Expected a static SVG without CSS style elements")
    x, y, w, h = numbers(root.attrib["viewBox"])
    if min(w, h) <= 0:
        raise ValueError("Expected positive viewBox dimensions")
    parents = {child: node for node in root.iter() for child in node}
    if group:
        matches = [node for node in root.iter() if node.get("id") == group]
        if len(matches) != 1 or tag(matches[0]) != "g":
            raise ValueError("Expected one group with this id")
        selected = matches[0]
    else:
        content = [n for n in root if tag(n) not in ("title", "desc")]
        if len(content) == 1 and tag(content[0]) == "g" and content[0].get("id"):
            selected = content[0]
        else:
            name = re.sub(r"[^\w.-]", "_", source.stem)
            ids = {n.get("id") for n in root.iter()}
            while name in ids or not re.match(r"[a-zA-Z_]", name):
                name = "svg_" + name
            selected = ET.Element(SVG + "g", id=name)
            selected.extend(root)
            parents[selected] = root
    ancestors = []
    current = selected
    while current in parents:
        current = parents[current]
        ancestors.append(current)
    matrix = (1, -x, -y)
    style = {}
    for node in reversed(ancestors):
        prepare_node(node)
        if node is not root and tag(node) != "g":
            raise ValueError(f"Unsupported ancestor {tag(node)}")
        matrix = transform(matrix, node.get("transform", ""))
        style.update({k: v for k, v in node.attrib.items() if k in STYLE})
    flatten(selected, matrix, style)
    # PowerPoint requires at least one inch per axis. Pad without rescaling.
    page = ET.Element(SVG + "svg", viewBox=f"0 0 {max(96, w)} {max(96, h)}")
    ET.SubElement(page, SVG + "desc").text = source.name + (
        f"#{group}" if group else ""
    )
    page.append(selected)
    ET.register_namespace("", SVG[1:-1])
    with output.open("xb") as stream:
        ET.ElementTree(page).write(stream, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--group", help="Extract only this group ID")
    args = parser.parse_args()
    try:
        extract(args.source, args.output, args.group)
    except (OSError, KeyError, ValueError, ET.ParseError) as exc:
        suffix = f"#{args.group}" if args.group else ""
        parser.error(f"{args.source}{suffix}: {exc}")
