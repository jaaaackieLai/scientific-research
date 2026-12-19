"""Check a directory of SVG pages before editable PowerPoint export."""

import argparse
import json
import math
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple
from xml.etree import ElementTree as ET

from PIL import ImageColor
from pptx import Presentation

from export import STYLE, check_element, draw, emu, tag


class Box(NamedTuple):
    left: float
    top: float
    right: float
    bottom: float

    @property
    def cx(self):
        return (self.left + self.right) / 2

    @property
    def cy(self):
        return (self.top + self.bottom) / 2

    def contains(self, other):
        return (
            self.left <= other.left
            and self.top <= other.top
            and self.right >= other.right
            and self.bottom >= other.bottom
        )

    def overlaps(self, other):
        return (
            self.left < other.right
            and self.right > other.left
            and self.top < other.bottom
            and self.bottom > other.top
        )


@lru_cache(maxsize=512)
def luminance(color):
    channels = [c / 255 for c in ImageColor.getrgb(color)]
    linear = [
        c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels
    ]
    return sum(v * weight for v, weight in zip(linear, (0.2126, 0.7152, 0.0722)))


class Item(NamedTuple):
    name: str
    kind: str
    box: Box
    fill: str


def visual_checks(item, style, previous, canvas, min_font, report):
    name, kind, box, fill = item
    if not canvas.contains(box):
        # The exporter estimates the text frame and includes curve control points.
        level = "WARNING" if kind in ("text", "path") else "ERROR"
        report(name, "bounds", f"{box} exceeds canvas {canvas}", level)
    if kind == "text":
        size = float(style.get("font-size", 16)) * 0.75
        if size < min_font:
            report(name, "font-size", f"{size:g} pt below {min_font:g} pt", "WARNING")
    stroke = style.get("stroke", "none")
    width = float(style.get("stroke-width", 1))
    if kind != "text" and stroke != "none" and width > 0:
        background = next(
            (
                p.fill
                for p in reversed(previous)
                if p.kind == "rect" and p.fill != "none" and p.box.contains(box)
            ),
            "#FFFFFF",
        )
        a, b = sorted((luminance(stroke), luminance(background)))
        ratio = (b + 0.05) / (a + 0.05)
        if ratio < 3:
            report(
                name,
                "contrast",
                f"Stroke vs {background}: {ratio:.2f}:1 below 3:1",
                "WARNING",
            )
        if not canvas.contains(
            Box(
                box.left - width / 2,
                box.top - width / 2,
                box.right + width / 2,
                box.bottom + width / 2,
            )
        ) and canvas.contains(box):
            report(name, "stroke-bounds", "Stroke may cross canvas edge", "WARNING")
    for old in previous:
        if not box.overlaps(old.box):
            continue
        if old.kind == "text" or (
            kind in ("rect", "image")
            and fill != "none"
            and box.contains(old.box)
            and old.kind != "text"
        ):
            report(old.name, "occlusion", f"May be covered by {name}", "WARNING")


def align(boxes, rules, report):
    for rule in rules:
        axis, ref = rule["axis"], rule["reference"]
        for name in [ref, *rule["targets"]]:
            if name not in boxes:
                report(name, "alignment", "Missing or unmeasurable alignment element")
            elif ref in boxes and name != ref:
                delta = getattr(boxes[name], axis) - getattr(boxes[ref], axis)
                if abs(delta) > rule.get("tolerance", 0) + 1e-6:
                    report(
                        name, "alignment", f"{axis} differs from {ref} by {delta:+g} px"
                    )


def load_rules(path, pages):
    if not path:
        return {}
    rules = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(rules, dict) or set(rules) - {p.name for p in pages}:
        raise ValueError("Alignment rules must be keyed by existing SVG filenames")
    for file, items in rules.items():
        if not isinstance(items, list):
            raise ValueError(f"{file}: expected a list of alignment rules")
        for rule in items:
            if not isinstance(rule, dict) or set(rule) - {
                "axis",
                "reference",
                "targets",
                "tolerance",
            }:
                raise ValueError(f"{file}: invalid alignment rule")
            targets, tol = rule.get("targets"), rule.get("tolerance", 0)
            if (
                rule.get("axis") not in (*Box._fields, "cx", "cy")
                or not isinstance(targets, list)
                or not targets
                or not all(
                    isinstance(i, str) and i for i in [rule.get("reference"), *targets]
                )
                or type(tol) not in (float, int)
                or not math.isfinite(tol)
                or tol < 0
            ):
                raise ValueError(f"{file}: invalid alignment rule {rule}")
    return rules


def inspect_page(page, rules, min_font):
    issues = []

    def report(name, code, message, level="ERROR"):
        issues.append(dict(level=level, id=name, code=code, message=str(message)))

    try:
        root = ET.parse(page).getroot()
    except (OSError, ET.ParseError, LookupError, ValueError) as exc:
        report("/", "xml", exc)
        return issues

    ids, names, boxes = set(), {}, {}
    for index, node in enumerate(root.iter(), 1):
        name = node.get("id") or f"{tag(node)}[{index}]"
        names[node] = name
        if "id" in node.attrib:
            key = node.get("id")
            if not key or any(c.isspace() for c in key):
                report(name, "invalid-id", "ID must be nonempty without whitespace")
            if key in ids:
                report(name, "duplicate-id", "ID occurs more than once")
            ids.add(key)

    deck = Presentation()
    try:
        x, y, w, h = map(float, root.attrib["viewBox"].split())
        if tag(root) != "svg" or x or y or not (0 < w < math.inf and 0 < h < math.inf):
            raise ValueError("Expected SVG with viewBox='0 0 width height'")
        canvas = Box(0, 0, w, h)
        deck.slide_width, deck.slide_height = emu(w), emu(h)
    except (KeyError, ValueError) as exc:
        report("/", "canvas", exc)
        return issues

    previous = []
    # Measure the same native objects as export.py without writing a presentation.
    shapes = deck.slides.add_slide(deck.slide_layouts[6]).shapes

    def visit(node, parent):
        name, kind = names[node], tag(node)
        style = parent | {k: v for k, v in node.attrib.items() if k in STYLE}
        try:
            check_element(node)
            if node is root or (
                kind == "g" and "data-pptx-replace-with" not in node.attrib
            ):
                before = len(issues)
                children = [b for child in node if (b := visit(child, style))]
                if not children:
                    if len(issues) == before:
                        report(name, "empty", "No drawable content")
                    return None
                box = Box(
                    min(b.left for b in children),
                    min(b.top for b in children),
                    max(b.right for b in children),
                    max(b.bottom for b in children),
                )
            else:
                shape = draw(shapes, node, parent, page.parent)
                if shape is None:
                    return None
                box = Box(
                    *(
                        v / emu(1)
                        for v in (
                            shape.left,
                            shape.top,
                            shape.left + shape.width,
                            shape.top + shape.height,
                        )
                    )
                )
                item = Item(name, kind, box, style.get("fill", "#000000"))
                visual_checks(item, style, previous, canvas, min_font, report)
                previous.append(item)
            if "id" in node.attrib:
                boxes[name] = box
            return box
        except (
            OSError,
            KeyError,
            ValueError,
            TypeError,
            ArithmeticError,
            SyntaxError,
        ) as exc:
            report(name, "image" if kind == "image" else "export", exc)
            return None

    visit(root, {})
    align(boxes, rules, report)
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--align", type=Path, help="Per-file alignment rules in JSON")
    parser.add_argument(
        "--min-font-pt",
        type=float,
        default=20,
        help="Small text warning threshold (default 20 pt)",
    )
    parser.add_argument("--json", type=Path, help="Write a machine-readable report")
    args = parser.parse_args()
    if not 0 <= args.min_font_pt < math.inf:
        parser.error("Expected a nonnegative finite font threshold")
    if args.json and (
        args.json.suffix.lower() != ".json"
        or (args.align and args.json.resolve() == args.align.resolve())
    ):
        parser.error("Use a separate .json file for the report")
    pages = sorted(args.folder.glob("*.svg"))
    if not pages:
        parser.error("No SVG pages found")
    try:
        rules = load_rules(args.align, pages)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    results = {
        page.name: inspect_page(page, rules.get(page.name, []), args.min_font_pt)
        for page in pages
    }
    for name, issues in results.items():
        print(name if issues else f"{name} PASS")
        for item in issues:
            print("  {level} {id} [{code}] {message}".format(**item))
    if args.json:
        args.json.write_text(
            json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    return int(any(i["level"] == "ERROR" for items in results.values() for i in items))


if __name__ == "__main__":
    raise SystemExit(main())
