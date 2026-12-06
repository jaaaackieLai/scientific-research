"""Exercise the CLI against real Tectonic and Poppler installations."""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageChops
from pypdf import PdfReader

SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / "scripts/render_table.py"
pytestmark = pytest.mark.skipif(
    not all(shutil.which(tool) for tool in ("tectonic", "pdftoppm")),
    reason="Install Tectonic and Poppler to run the rendering integration tests",
)


def run_cli(source, *args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(source), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=600,  # A fresh Tectonic cache may need several minutes to download.
    )


def test_default_render_preserves_source_and_crops_to_two_mm(tmp_path):
    source = tmp_path / "table with spaces.tex"
    original = (SKILL / "scripts/table_template.tex").read_bytes()
    source.write_bytes(original)
    result = run_cli(source)
    assert result.returncode == 0, result.stdout + result.stderr
    assert source.read_bytes() == original
    pdf = PdfReader(source.with_suffix(".pdf"))
    assert len(pdf.pages) == 1
    text = pdf.pages[0].extract_text()
    for expected in ("Classification", "RNN", "CNN", "Transformer", "0.694"):
        assert expected in text
    with Image.open(source.with_suffix(".png")) as image:
        assert image.info["dpi"] == pytest.approx((200, 200), abs=0.01)
        rgb = image.convert("RGB")
        left, top, right, bottom = ImageChops.difference(
            rgb, Image.new("RGB", rgb.size, "white")).getbbox()
        margins = (left, top, image.width - right, image.height - bottom)
        for pixels in margins:
            assert pixels * 25.4 / 200 == pytest.approx(2, abs=0.2)
    # A cropped table, not an uncropped full article page.
    assert float(pdf.pages[0].mediabox.height) < 200


@pytest.mark.parametrize("template, expected", [
    ("multi_dataset_template", ("Dataset A", "Dataset B", "0.772")),
    ("ablation_template", ("Module A", "Module C", "0.682")),
    ("ablation_multi_dataset_template", ("Cifar-10", "Cifar-100", "0.462")),
])
def test_custom_dpi_and_output_directory_render_remaining_templates(tmp_path, template, expected):
    source = tmp_path / f"{template}.tex"
    shutil.copyfile(SKILL / "scripts" / source.name, source)
    output = tmp_path / "rendered tables"
    result = run_cli(source, "--dpi", 300, "--output-dir", output)
    assert result.returncode == 0, result.stdout + result.stderr
    assert not source.with_suffix(".pdf").exists()
    reader = PdfReader(output / f"{template}.pdf")
    assert len(reader.pages) == 1
    for value in expected:
        assert value in reader.pages[0].extract_text()
    with Image.open(output / f"{template}.png") as image:
        assert image.info["dpi"] == pytest.approx((300, 300), abs=0.01)
        assert image.width == pytest.approx(
            float(reader.pages[0].mediabox.width) * 300 / 72, abs=1)
        rgb = image.convert("RGB")
        left, top, right, bottom = ImageChops.difference(
            rgb, Image.new("RGB", rgb.size, "white")).getbbox()
        for pixels in (left, top, image.width - right, image.height - bottom):
            assert pixels * 25.4 / 300 == pytest.approx(2, abs=0.2)


@pytest.mark.parametrize("dpi", ["0", "-1"])
def test_invalid_dpi_fails_before_compilation(tmp_path, dpi):
    source = tmp_path / "table.tex"
    source.write_text("unused", encoding="utf-8")
    result = run_cli(source, "--dpi", dpi)
    assert result.returncode != 0
    assert "DPI must be greater than zero" in result.stderr
    assert not source.with_suffix(".pdf").exists()
    assert not source.with_suffix(".png").exists()
    assert not source.with_suffix(".log").exists()


def test_compile_failure_reports_log_and_preserves_previous_outputs(tmp_path):
    source = tmp_path / "broken.tex"
    source.write_text(r"\UndefinedTableCommand", encoding="utf-8")
    source.with_suffix(".pdf").write_bytes(b"previous PDF")
    source.with_suffix(".png").write_bytes(b"previous PNG")
    result = run_cli(source)
    assert result.returncode != 0
    assert "Compilation log:" in result.stderr
    assert "Undefined" in source.with_suffix(".log").read_text(encoding="utf-8")
    assert source.with_suffix(".pdf").read_bytes() == b"previous PDF"
    assert source.with_suffix(".png").read_bytes() == b"previous PNG"


def test_multiple_pages_are_rejected_instead_of_silently_dropped(tmp_path):
    source = tmp_path / "two_pages.tex"
    source.write_text(r"First page\newpage Second page", encoding="utf-8")
    result = run_cli(source)
    assert result.returncode != 0
    assert "Expected one table page" in result.stderr
    assert not source.with_suffix(".pdf").exists()
    assert not source.with_suffix(".png").exists()
