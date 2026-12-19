"""Exercise the SVG extraction and PowerPoint export CLIs together."""

import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest
from pptx import Presentation
from pptx.oxml.ns import qn

SKILL = Path(__file__).resolve().parents[1] / "skills" / "presentation"
PX = 9525


def run(script, *args, success=True):
    result = subprocess.run(
        [sys.executable, SKILL / "scripts" / script, *args],
        capture_output=True,
        text=True,
    )
    assert (result.returncode == 0) == success, result.stderr
    return result.stderr


@pytest.fixture
def page(tmp_path):
    pages = tmp_path / "pages"
    pages.mkdir()
    return pages / "001.svg"


def export(tmp_path):
    deck = tmp_path / "result.pptx"
    run("export.py", tmp_path / "pages", deck)
    return Presentation(deck).slides[0].shapes


def test_extract_nested_group_as_editable_shapes(tmp_path, page):
    source = tmp_path / "source.svg"
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="-5 -8 360 200"
                  role="img" aria-labelledby="heading" fill="#125678">
      <title id="heading">Sample</title>
      <g transform="translate(10 20) scale(2)" font-size="12" stroke-width="1.5">
        <g id="sample" transform="translate(3,4)">
          <rect id="box" x="1" y="2" width="30" height="10" stroke="#112233"/>
          <text x="5" y="40">Label</text>
        </g>
        <circle id="other" r="10"/>
      </g>
    </svg>"""
    source.write_text(svg, encoding="utf-8")
    run("extract.py", source, page, "--group", "sample")
    assert source.read_text(encoding="utf-8") == svg
    root = ET.parse(page).getroot()
    assert "source.svg#sample" in root.find("{*}desc").text
    assert root.find(".//*[@id='other']") is None
    shapes = export(tmp_path)
    assert len(shapes) == 1
    group = shapes[0]
    assert group.name == "sample"
    box, label = group.shapes
    assert box.name == "box"
    assert (box.left, box.top, box.width, box.height) == (
        23 * PX,
        40 * PX,
        60 * PX,
        20 * PX,
    )
    assert str(box.fill.fore_color.rgb) == "125678"
    assert box.line.width == 3 * PX
    assert label.text == "Label"
    assert label.text_frame.paragraphs[0].runs[0].font.size.pt == 18


def test_whole_kernel_keeps_grid_circles_and_round_strokes(tmp_path, page):
    source = SKILL / "assets" / "ml-visuals-icons" / "kernel-neighborhood.svg"
    run("extract.py", source, page)
    whole = export(tmp_path)[0]
    grid, left, right = whole.shapes
    assert (left.left, right.left) == (4 * PX, 148 * PX)
    lines, first_dot = grid.shapes[20], grid.shapes[21]
    assert (lines.left, lines.top) == (22 * PX, 4 * PX)
    assert first_dot.left + first_dot.width // 2 == 49 * PX
    assert str(first_dot.fill.fore_color.rgb) == "F0A928"
    stroke = lines.element.spPr.find(qn("a:ln"))
    assert stroke.get("cap") == "rnd"
    assert stroke.find(qn("a:round")) is not None


@pytest.mark.parametrize(
    "effect",
    [
        'clip-path="url(#mask)"',
        'transform="matrix(1 0.5 0 1 0 0)"',
        'stroke-dasharray="4 2"',
        'opacity="0.4"',
    ],
)
def test_reject_lossy_ancestor_without_writing_page(tmp_path, effect):
    source = tmp_path / "complex.svg"
    source.write_text(
        f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">
      <g {effect}><g id="icon"><rect width="30" height="10"/></g></g>
    </svg>""",
        encoding="utf-8",
    )
    page = tmp_path / "001.svg"
    error = run("extract.py", source, page, "--group", "icon", success=False)
    assert "complex.svg#icon" in error
    assert effect.split("=")[0] in error
    assert not page.exists()


def test_scaled_lines_and_polygons_use_canvas_coordinates(tmp_path, page):
    source = tmp_path / "lines.svg"
    source.write_text(
        """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200">
      <g id="arrows" transform="scale(2) translate(10 5)" stroke="#113344">
        <line x2="20" y2="5" stroke-linecap="square"/>
        <polygon points="20,5 10,0 10,10" stroke-linejoin="bevel"/>
        <polyline points="1,2 3,4" fill="none"/>
      </g>
    </svg>""",
        encoding="utf-8",
    )
    run("extract.py", source, page, "--group", "arrows")
    line, head, path = export(tmp_path)[0].shapes
    assert (line.begin_x, line.begin_y, line.end_x, line.end_y) == (
        20 * PX,
        10 * PX,
        60 * PX,
        20 * PX,
    )
    assert line.element.spPr.find(qn("a:ln")).get("cap") == "sq"
    assert (head.left, head.top, head.width) == (40 * PX, 10 * PX, 20 * PX)
    assert head.element.spPr.find(".//" + qn("a:bevel")) is not None
    assert (path.left, path.top) == (22 * PX, 14 * PX)


def test_small_icon_gets_minimum_slide_without_scaling_or_recoloring(tmp_path, page):
    source = tmp_path / "small.svg"
    source.write_text(
        """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 50">
      <rect width="20" height="30" fill="#3af"/>
    </svg>""",
        encoding="utf-8",
    )
    run("extract.py", source, page)
    box = export(tmp_path)[0].shapes[0]
    assert (box.width, box.height) == (20 * PX, 30 * PX)
    assert str(box.fill.fore_color.rgb) == "33AAFF"


def test_whole_icon_keeps_group_id_unique_and_named_color(tmp_path, page):
    source = tmp_path / "icon.svg"
    source.write_text(
        """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">
      <g id="icon"><rect width="30" height="10" fill="white"/></g>
    </svg>""",
        encoding="utf-8",
    )
    run("extract.py", source, page)
    assert len(ET.parse(page).findall(".//*[@id='icon']")) == 1
    group = export(tmp_path)[0]
    assert group.name == "icon"
    assert str(group.shapes[0].fill.fore_color.rgb) == "FFFFFF"


def test_scaled_arc_can_be_reopened_and_exported(tmp_path, page):
    source = tmp_path / "arc.svg"
    source.write_text(
        """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">
      <g id="icon" transform="scale(2)">
        <path d="M10 20 a10 10 0 0 1 20 0" stroke="#000000" fill="none"/>
      </g>
    </svg>""",
        encoding="utf-8",
    )
    run("extract.py", source, page, "--group", "icon")
    arc = export(tmp_path)[0].shapes[0]
    assert (arc.left, arc.width, arc.height) == (20 * PX, 40 * PX, 20 * PX)


@pytest.mark.parametrize(
    ("element", "reason"),
    [
        ('<text id="part" stroke="red" fill="blue">Label</text>', "stroke"),
        ('<rect id="part" width="50" height="40" rx="2" ry="10"/>', "rx"),
        ('<path id="part" stroke-linejoin="arcs" d="M0 0L5 5"/>', "stroke-linejoin"),
    ],
)
def test_unsupported_shape_reports_source_group_and_element(tmp_path, element, reason):
    source = tmp_path / "source.svg"
    source.write_text(
        f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">
      <g id="icon">{element}</g>
    </svg>""",
        encoding="utf-8",
    )
    page = tmp_path / "001.svg"
    error = run("extract.py", source, page, "--group", "icon", success=False)
    assert "source.svg#icon" in error and "part" in error and reason in error
    assert not page.exists()
