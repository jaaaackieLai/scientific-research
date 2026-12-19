"""Public batch review commands and handoff to the isolated reviewer."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image

PLUGIN = Path(__file__).resolve().parents[1]
SKILL = PLUGIN / "skills" / "presentation"


def cli(script, *args, status=0):
    result = subprocess.run(
        [sys.executable, "-X", "utf8", SKILL / "scripts" / script, *args],
        text=True,
        encoding="utf-8",
        capture_output=True,
        timeout=60,
    )
    assert result.returncode == status, result.stdout + result.stderr
    return result.stdout


def svg(path, body):
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360">{body}</svg>',
        encoding="utf-8",
    )


def validate(folder, *args, status=0):
    report = folder / "report.json"
    cli("validate.py", folder, "--json", report, *args, status=status)
    return json.loads(report.read_text(encoding="utf-8"))


def test_batch_reports_bad_ids_images_and_parse_errors_then_recovers(tmp_path):
    good = '<rect id="方格" x="20" y="20" width="60" height="30"/>'
    svg(tmp_path / "01.svg", good)
    broken = tmp_path / "02.svg"
    svg(
        broken,
        good
        + good.replace('x="20"', 'x="120"')
        + '<image id="bad id" href="missing.png" width="60" height="30"/>',
    )
    other = tmp_path / "03.svg"
    other.write_text("<svg>", encoding="utf-8")
    result = validate(tmp_path, status=1)
    assert list(result) == ["01.svg", "02.svg", "03.svg"]
    assert result["01.svg"] == []
    assert {(i["id"], i["code"]) for i in result["02.svg"]} == {
        ("方格", "duplicate-id"),
        ("bad id", "invalid-id"),
        ("bad id", "image"),
    }
    assert result["03.svg"][0]["level"] == "ERROR"
    for page in (broken, other):
        svg(page, good)
    assert not any(validate(tmp_path).values())


def test_only_declared_grid_columns_align_to_their_anchors(tmp_path):
    page = tmp_path / "grid.svg"
    rules = tmp_path / "align.json"
    rules.write_text(
        json.dumps(
            {
                "grid.svg": [
                    {"axis": "cx", "reference": "a", "targets": ["c"], "tolerance": 1},
                    {"axis": "cx", "reference": "b", "targets": ["d"], "tolerance": 1},
                ]
            }
        ),
        encoding="utf-8",
    )
    grid = """<rect id="a" x="10" y="10" width="40" height="40"/>
    <rect id="b" x="80" y="10" width="40" height="40"/>
    <g id="c"><rect x="20" y="70" width="20" height="40"/></g>
    <rect id="d" x="85" y="70" width="40" height="40"/>
    <rect id="other" x="142" y="70" width="40" height="40"/>"""
    svg(page, grid)
    (issue,) = validate(tmp_path, "--align", rules, status=1)["grid.svg"]
    assert (issue["id"], issue["level"], issue["code"]) == ("d", "ERROR", "alignment")
    assert "5" in issue["message"] and "b" in issue["message"]
    svg(page, grid.replace('x="85"', 'x="81"'))
    assert not validate(tmp_path, "--align", rules)["grid.svg"]


def test_visual_warnings_and_definite_geometry_errors(tmp_path):
    page = tmp_path / "slide.svg"
    body = """<rect id="panel" x="20" y="20" width="350" height="120" fill="#202020"/>
    <g stroke="#303030"><line id="faint" x1="30" x2="340" y1="40" y2="40"/></g>
    <text id="hidden" x="50" y="85" font-size="16" fill="#FFFFFF">Note</text>
    <rect id="cover" x="40" y="50" width="200" height="70" fill="#434343"/>
    <text id="cut" x="630" y="230" font-size="32">Outside</text>
    <rect id="bad" x="635" y="50" width="20" height="30"/>"""
    svg(page, body)
    result = validate(tmp_path, status=1)["slide.svg"]
    assert {(i["id"], i["code"], i["level"]) for i in result} == {
        ("faint", "contrast", "WARNING"),
        ("hidden", "font-size", "WARNING"),
        ("hidden", "occlusion", "WARNING"),
        ("cut", "bounds", "WARNING"),
        ("bad", "bounds", "ERROR"),
    }
    assert "cover" in next(i["message"] for i in result if i["code"] == "occlusion")
    svg(page, body.replace('x="635"', 'x="600"'))
    assert len(validate(tmp_path, "--min-font-pt", "12")["slide.svg"]) == 3


def test_render_batch_records_dimensions_and_isolates_bad_images(tmp_path):
    pytest.importorskip("resvg_py")
    output = tmp_path / "review"
    Image.new("RGB", (10, 10), "red").save(tmp_path / "red.png")
    svg(
        tmp_path / "01.svg",
        '<image href="red.png" x="30" y="20" width="60" height="60"/>',
    )
    svg(tmp_path / "02.svg", '<image href="../outside.png" width="60" height="60"/>')
    svg(tmp_path / "03.svg", '<rect width="180" height="50" fill="#333399"/>')
    cli("render.py", tmp_path, output, "--width", "640", status=1)
    report = json.loads((output / "render.json").read_text(encoding="utf-8"))
    assert "resvg" in report["svg_renderer"]
    first, second, third = report["svg"]
    assert "error" in second and "png" not in second
    assert [first["source"], third["source"]] == ["01.svg", "03.svg"]
    with Image.open(output / first["png"]) as img:
        assert img.size == (640, 360)
        assert img.convert("RGB").getpixel((60, 50)) == (255, 0, 0)
    with Image.open(output / third["png"]) as img:
        assert img.convert("RGB").getpixel((20, 20)) == (51, 51, 153)


@pytest.mark.skipif(
    os.getenv("PRESENTATION_TEST_POWERPOINT") != "1",
    reason="Requires local PowerPoint and explicit integration test opt-in",
)
def test_powerpoint_batch_pairs_slides_and_detects_missing_page(tmp_path):
    output = tmp_path / "review"
    pptx = tmp_path / "deck.pptx"
    for i, color in enumerate(["#23629E", "#F0A928"], 1):
        svg(
            tmp_path / f"{i}.svg",
            f'<rect x="50" y="50" width="200" height="100" fill="{color}"/>',
        )
    cli("export.py", tmp_path, pptx)
    cli("render.py", tmp_path, output, "--pptx", pptx, "--pair", "--width", "640")
    report = json.loads((output / "render.json").read_text(encoding="utf-8"))
    assert "PowerPoint" in report["pptx_renderer"]
    assert [s["source"] for s in report["slides"]] == ["1.svg", "2.svg"]
    for i, color in enumerate([(35, 98, 158), (240, 169, 40)]):
        slide = report["slides"][i]
        assert slide["page"] == i + 1
        with Image.open(output / slide["png"]) as img:
            assert img.size == (640, 360)
            assert img.convert("RGB").getpixel((100, 100)) == color
    svg(tmp_path / "extra.svg", '<circle cx="60" cy="60" r="20"/>')
    cli("render.py", tmp_path, output, "--pptx", pptx, "--pair", status=1)
    rerun = json.loads((output / "render.json").read_text(encoding="utf-8"))
    assert rerun["unverified"]
    assert all("source" not in slide for slide in rerun["slides"])
    assert rerun["slides"][0]["png"] != report["slides"][0]["png"]


def test_reviewer_is_read_only_and_has_a_portable_role():
    yaml = pytest.importorskip("yaml")
    agent = (PLUGIN / "agents" / "presentation-reviewer.md").read_text(encoding="utf-8")
    meta = yaml.safe_load(agent.split("---", 2)[1])
    assert {t.strip() for t in meta["tools"].split(",")} == {"Read"}
    role = "roles/presentation-reviewer.md"
    assert role in agent and (SKILL / role).is_file()
    assert role in (SKILL / "references" / "review.md").read_text(encoding="utf-8")


def test_empty_group_and_unexportable_canvas_do_not_pass(tmp_path):
    svg(tmp_path / "empty.svg", '<g id="missing"><title>Empty</title></g>')
    (tmp_path / "tiny.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 50"><circle r="5" cx="10" cy="10"/></svg>',
        encoding="utf-8",
    )
    results = validate(tmp_path, status=1)
    assert ("missing", "empty") in {(i["id"], i["code"]) for i in results["empty.svg"]}
    assert results["tiny.svg"][0]["code"] == "canvas"


def test_outlines_around_labels_do_not_count_as_occlusion(tmp_path):
    svg(
        tmp_path / "border.svg",
        """
      <text id="title" x="100" y="120" font-size="30">Diagram</text>
      <rect id="frame" x="30" y="30" width="500" height="220" fill="none" stroke="#000000"/>
      <rect id="clear" x="80" y="100" width="80" height="50" fill="none"/>
      <line id="over" x1="50" x2="250" y1="110" y2="110" stroke="#000000"/>
    """,
    )
    (issue,) = validate(tmp_path)["border.svg"]
    assert (issue["id"], issue["code"]) == ("title", "occlusion")
    assert "over" in issue["message"]


def test_renderer_keeps_later_pages_after_unknown_encoding(tmp_path):
    pytest.importorskip("resvg_py")
    (tmp_path / "01.svg").write_bytes(b'<?xml version="1.0" encoding="notreal"?><svg/>')
    svg(tmp_path / "02.svg", '<rect width="30" height="40"/>')
    output = tmp_path / "review"
    cli("render.py", tmp_path, output, status=1)
    first, second = json.loads((output / "render.json").read_text(encoding="utf-8"))[
        "svg"
    ]
    assert "error" in first and (output / second["png"]).is_file()


def test_page_errors_are_isolated_and_all_slides_share_canvas(tmp_path):
    for name, width in [("01", "1e308"), ("02", "640"), ("03", "800"), ("04", "640")]:
        (tmp_path / f"{name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 360"><rect width="50" height="50"/></svg>',
            encoding="utf-8",
        )
    results = validate(tmp_path, status=1)
    assert {name for name, rows in results.items() if rows} == {"01.svg", "03.svg"}
    assert results["03.svg"][0]["code"] == "canvas"


def test_table_children_are_checked_even_when_native_table_replaces_them(tmp_path):
    svg(
        tmp_path / "01.svg",
        """<g id="values" data-pptx-replace-with="table">
    <metadata type="application/json">{"x":40,"y":30,"width":400,"height":100,"columns":["x"],"rows":[["4"]]}</metadata>
    <image id="missing" href="missing.png" width="100" height="40"/>
    <use id="unknown" href="#x"/></g>""",
    )
    issues = validate(tmp_path, status=1)["01.svg"]
    assert {item["id"] for item in issues} == {"missing", "unknown"}


def test_outside_path_endpoint_is_an_error_but_control_points_are_not(tmp_path):
    svg(
        tmp_path / "01.svg",
        """<path id="outside" d="M620 20L675 30"/>
        <path id="curve" d="M100 50C150 -10 180 -10 200 50"/>""",
    )
    result = validate(tmp_path, status=1)["01.svg"]
    assert {(i["id"], i["level"]) for i in result} == {
        ("outside", "ERROR"),
        ("curve", "WARNING"),
    }
