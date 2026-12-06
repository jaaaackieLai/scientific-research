"""Check the SVG that the installed example exporter actually gives a reader."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest


SKILL = Path(__file__).resolve().parents[1] / "skills" / "diagram-design"
spec = spec_from_file_location("example_svg_export", SKILL / "scripts" / "export_svg.py")
exporter = module_from_spec(spec)
spec.loader.exec_module(exporter)
SVG = "{http://www.w3.org/2000/svg}"


def test_swimlane_exports_the_approved_reading_sizes():
    source = SKILL / "assets/example-swimlane.html"
    svg = ET.fromstring(exporter.export_svg_document(source.read_text("utf8"), source, True))
    labels = {"".join(t.itertext()).strip(): t for t in svg.iter(SVG + "text")}
    for label, size in [
        ("Draft MDX", "24pt"),
        ("gh pr create", "20pt"),
        ("Within-lane step", "24pt"),
    ]:
        assert labels[label].get("font-size") == size


@pytest.mark.parametrize(
    "source", sorted((SKILL / "assets").glob("example-*.html")), ids=lambda p: p.stem
)
def test_each_example_exports_readable_svg_text(source):
    svg = ET.fromstring(exporter.export_svg_document(source.read_text("utf8"), source, True))
    labels = list(svg.iter(SVG + "text"))
    assert labels
    for label in labels:
        role = label.get("data-reading-role", label.get("data-role"))
        assert role in {"main", "note", "legend"}
        assert label.get("font-size") == ("20pt" if role == "note" else "24pt")
