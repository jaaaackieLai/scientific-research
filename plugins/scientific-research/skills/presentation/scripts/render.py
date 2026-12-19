"""Render review PNGs from SVG pages and/or a local PowerPoint presentation."""

import argparse
import base64
import json
from pathlib import Path
from tempfile import mkdtemp
from xml.etree import ElementTree as ET

from PIL import Image

from export import image_path, tag


def svg_source(path):
    """Embed local raster images so the renderer needs no external references."""
    root = ET.parse(path).getroot()
    for node in root.iter():
        for key, value in list(node.attrib.items()):
            if key.rsplit("}", 1)[-1] != "href":
                continue
            if tag(node) != "image" and value.startswith("#"):
                continue
            if tag(node) != "image" or key != "href":
                raise ValueError(
                    "Only local PNG/JPEG images and fragment references are supported"
                )
            image = image_path(node, path.parent)
            with Image.open(image, formats=["PNG", "JPEG"]) as img:
                mime = Image.MIME[img.format]
                img.verify()
            encoded = base64.b64encode(image.read_bytes()).decode("ascii")
            node.set(key, f"data:{mime};base64,{encoded}")
    return ET.tostring(root, encoding="unicode")


def record_png(record, path):
    with Image.open(path) as image:
        record.update(
            png=path.relative_to(path.parent.parent).as_posix(), size=image.size
        )


def render_svg(pages, run, width, report):
    import resvg_py

    report["svg_renderer"] = f"resvg-py {resvg_py.__version__}"
    for i, page in enumerate(pages, 1):
        record = {"source": page.name}
        report["svg"].append(record)
        try:
            data = resvg_py.svg_to_bytes(
                svg_string=svg_source(page),
                width=width,
                background="#FFFFFF",
                font_family="Calibri",
            )
            path = run / f"svg-{i:03}.png"
            path.write_bytes(data)
            record_png(record, path)
        except Exception as exc:  # Isolate XML, image and renderer failures per file.
            record["error"] = str(exc)


def render_deck(deck, run, width, report):
    from win32com.client import Dispatch

    app = Dispatch("PowerPoint.Application")
    report["pptx_renderer"] = f"Microsoft PowerPoint {app.Version}"
    doc = app.Presentations.Open(str(deck.resolve()), True, False, False)
    try:
        height = round(width * doc.PageSetup.SlideHeight / doc.PageSetup.SlideWidth)
        for index in range(1, doc.Slides.Count + 1):
            record = {"page": index}
            report["slides"].append(record)
            path = run / f"slide-{index:03}.png"
            try:
                doc.Slides.Item(index).Export(str(path), "PNG", width, height)
                record_png(record, path)
            except Exception as exc:  # COM errors vary by Office installation.
                record["error"] = str(exc)
    finally:
        doc.Close()


def pair_pages(report):
    pages, slides = report["svg"], report["slides"]
    if not pages or len(pages) != len(slides):
        report["unverified"].append(
            f"Cannot pair {len(pages)} SVGs with {len(slides)} slides"
        )
        return
    for page, slide in zip(pages, slides):
        if "error" in page or "error" in slide:
            continue
        if any(abs(a - b) > 1 for a, b in zip(page["size"], slide["size"])):
            report["unverified"].append(
                f"{page['source']} and slide {slide['page']} have different sizes"
            )
        else:
            slide["source"] = page["source"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", help="Directory of SVG pages")
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--pptx", type=Path, help="Also export every slide with PowerPoint"
    )
    parser.add_argument(
        "--pair", action="store_true", help="Match SVGs to slides in export.py order"
    )
    parser.add_argument("--width", type=int, default=1600, help="PNG width in pixels")
    args = parser.parse_args()
    pages = sorted(args.folder.glob("*.svg")) if args.folder else []
    if (
        (args.folder and not pages)
        or not (pages or args.pptx)
        or not 1 <= args.width <= 8192
    ):
        parser.error("Supply SVG pages and/or a PPTX and a width of 1 to 8192 px")
    if args.pair and not (pages and args.pptx):
        parser.error("--pair requires both SVG pages and a PPTX")
    if args.pptx and (args.pptx.suffix.lower() != ".pptx" or not args.pptx.is_file()):
        parser.error("Expected an existing .pptx file")
    args.output.mkdir(parents=True, exist_ok=True)
    run = Path(mkdtemp(prefix="run-", dir=args.output)).resolve()
    report = {"svg": [], "slides": [], "unverified": []}
    if pages:
        try:
            render_svg(pages, run, args.width, report)
        except ImportError as exc:
            report["unverified"].append(f"SVG: {exc}")
            report["svg"] = [{"source": page.name, "error": str(exc)} for page in pages]
    if args.pptx:
        report["deck"] = args.pptx.name
        try:
            render_deck(args.pptx, run, args.width, report)
        except Exception as exc:
            report["unverified"].append(f"PowerPoint: {exc}")
    if args.pair:
        pair_pages(report)
    output = args.output / "render.json"
    output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(output)
    for item in report["svg"] + report["slides"]:
        if "error" in item:
            print(item)
    for reason in report["unverified"]:
        print(reason)
    return int(
        bool(report["unverified"])
        or any("error" in r for r in report["svg"] + report["slides"])
    )


if __name__ == "__main__":
    raise SystemExit(main())
