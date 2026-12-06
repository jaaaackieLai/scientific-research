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


@pytest.mark.parametrize(
    "source", sorted((SKILL / "assets").glob("template*.html")), ids=lambda p: p.stem
)
def test_new_diagram_template_exports_at_its_native_reading_size(source):
    svg = ET.fromstring(exporter.export_svg_document(source.read_text("utf8"), source, True))
    assert svg.get("font-size") == "24pt"  # Also covers new labels in blank templates.
    assert [svg.get("width"), svg.get("height")] == svg.get("viewBox").split()[2:]
    for label in svg.iter(SVG + "text"):
        role = label.get("data-reading-role")
        size = label.get("font-size", svg.get("font-size"))
        assert role in {"main", "note", "legend"}
        if role == "note":
            assert size.endswith("pt") and float(size[:-2]) >= 20
        else:
            assert size == "24pt"


def test_full_template_assigns_reading_sizes_by_meaning():
    source = SKILL / "assets/template-full.html"
    svg = ET.fromstring(exporter.export_svg_document(source.read_text("utf8"), source, True))
    roles = {t.text: t.get("data-reading-role") for t in svg.iter(SVG + "text")}
    assert roles["API Server"] == roles["HTTPS"] == "main"
    assert roles["FastAPI :8000"] == "note"
    assert roles["LEGEND"] == roles["HTTP / API call"] == "legend"
