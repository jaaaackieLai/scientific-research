"""Compile a LaTeX table fragment, crop its PDF, and render a PNG preview."""
import argparse
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


MARGIN_PT = 2 * 72 / 25.4
BOUNDS_DPI = 600


def run(command, cwd):
    result = subprocess.run(
        command, cwd=cwd, capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )
    if result.returncode:
        raise RuntimeError(
            f"{Path(command[0]).name} failed (exit {result.returncode}):\n"
            + result.stdout + result.stderr
        )


def render(source, dpi, output_dir):
    try:
        from PIL import Image, ImageChops
        from pypdf import PdfReader, PdfWriter
        from pypdf.generic import RectangleObject
    except ImportError as exc:
        raise RuntimeError(
            "Install Python dependencies: python -m pip install -r "
            + str(Path(__file__).resolve().parents[1] / "requirements.txt")
        ) from exc

    tools = {}
    for name in ("tectonic", "pdftoppm"):
        tools[name] = shutil.which(name)
        if not tools[name]:
            raise RuntimeError(f"Missing executable on PATH: {name}")

    source = source.resolve()
    if source.suffix.lower() != ".tex":
        raise ValueError("Input must be a .tex table fragment")
    content = source.read_text(encoding="utf-8-sig")
    uncommented = re.sub(r"(?<!\\)%[^\n]*", "", content)
    if re.search(r"\\documentclass\b", uncommented):
        raise ValueError("Pass a table fragment, not a complete LaTeX document")
    wrapper = (
        "\\documentclass{article}\n"
        "\\usepackage[paperwidth=190mm,paperheight=297mm,margin=10mm]{geometry}\n"
        "\\usepackage{booktabs,graphicx,amssymb,multirow}\n"
        "\\pagestyle{empty}\n"
        "\\begin{document}\n" + content + "\n\\end{document}\n"
    )
    output = output_dir.resolve() if output_dir else source.parent
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".table-render-", dir=output) as folder:
        work = Path(folder)
        tex = work / "table.tex"
        tex.write_text(wrapper, encoding="utf-8")
        try:
            run([tools["tectonic"], "--keep-logs", "--outdir", str(work),
                 str(tex)], source.parent)
        except RuntimeError as exc:
            log = output / f"{source.stem}.log"
            tex_log = work / "table.log"
            log.write_text(
                str(exc) + "\n" + (tex_log.read_text(encoding="utf-8", errors="replace")
                                   if tex_log.exists() else ""), encoding="utf-8",
            )
            raise RuntimeError(f"{exc}\nCompilation log: {log}") from exc

        reader = PdfReader(work / "table.pdf")
        if len(reader.pages) != 1:
            raise ValueError("Expected one table page. Split the input into separate tables")
        page = reader.pages[0]
        run([tools["pdftoppm"], "-png", "-r", str(BOUNDS_DPI), "-singlefile",
             str(work / "table.pdf"), str(work / "bounds")], work)
        # Inspect a raster only to locate all visible ink, including rules and
        # captions. Crop the vector PDF before rendering the deliverable PNG.
        with Image.open(work / "bounds.png") as image:
            rgb = image.convert("RGB")
            bounds = ImageChops.difference(
                rgb, Image.new("RGB", rgb.size, "white")).getbbox()
        if bounds is None:
            raise ValueError("The compiled table page is blank")
        x0, y0, x1, y1 = bounds
        scale = 72 / BOUNDS_DPI
        left, top = float(page.mediabox.left), float(page.mediabox.top)
        box = RectangleObject([
            left + x0 * scale - MARGIN_PT,
            top - y1 * scale - MARGIN_PT,
            left + x1 * scale + MARGIN_PT,
            top - y0 * scale + MARGIN_PT,
        ])
        page.mediabox = box
        page.cropbox = RectangleObject(box)
        writer = PdfWriter()
        writer.add_page(page)
        cropped = work / "cropped.pdf"
        with cropped.open("wb") as stream:
            writer.write(stream)
        run([tools["pdftoppm"], "-png", "-r", str(dpi), "-singlefile",
             str(cropped), str(work / "preview")], work)
        pdf, png = output / f"{source.stem}.pdf", output / f"{source.stem}.png"
        cropped.replace(pdf)
        (work / "preview.png").replace(png)
        return pdf, png


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Self-contained .tex table fragment")
    parser.add_argument("--dpi", type=int, default=200, help="PNG resolution (default: 200)")
    parser.add_argument("--output-dir", type=Path, help="Output directory (default: source directory)")
    args = parser.parse_args()
    if args.dpi <= 0:
        parser.error("DPI must be greater than zero")
    try:
        pdf, png = render(args.source, args.dpi, args.output_dir)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"PDF: {pdf}\nPNG: {png}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
