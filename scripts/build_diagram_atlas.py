"""Build the portable diagram gallery from the shipped HTML examples.

Run python scripts/build_diagram_atlas.py from any directory.
Use --check to compare the gallery to its inputs without writing a file.
"""
import argparse
import base64
from collections import defaultdict
from html import escape
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/scientific-research"
SKILL = PLUGIN / "skills/diagram-design"
COPY = Path(__file__).resolve().parent / "diagram_atlas"
OUTPUT = ROOT / "docs/diagram-design-atlas.html"
sys.path.insert(0, str(SKILL / "scripts"))
from export_svg import export_svg_document

EDITIONS = {"standard": "標準版", "dark": "深色版", "full": "完整版圖面", "animated": "動畫版的靜態圖"}


def build():
    copy = json.loads((COPY / "catalog.zh-TW.json").read_text("utf8"))
    groups = copy["groups"]
    names = {row["id"] for rows in groups.values() for row in rows}
    references = {p.stem[5:] for p in (SKILL / "references").glob("type-*.md")}
    if names != references:
        raise ValueError(f"Review the gallery copy for {sorted(names ^ references)}")
    variants = {stem: (main, label) for main, items in copy["variants"].items()
                for stem, label in items.items()}
    license_text = (SKILL / "LICENSE").read_text("utf8")
    manifest = json.loads((PLUGIN / ".codex-plugin/plugin.json").read_text("utf8"))
    catalog = defaultdict(list)
    thumbnails = {}
    for source in sorted((SKILL / "assets").glob("example-*.html")):
        slug = source.stem.removeprefix("example-")
        stem, edition = re.fullmatch(r"(.+?)(?:-(dark|full|animated))?", slug).groups()
        edition = edition or "standard"
        main, label = (stem, "主範例") if stem in names else variants[stem]
        svg = export_svg_document(source.read_text("utf8"), source, system_fonts=True)
        svg = re.sub(r"<!--.*?-->", "", svg, flags=re.S)
        svg = svg.replace("</desc>", "</desc><metadata>" + escape(license_text) + "</metadata>", 1)
        width, height = map(int, ET.fromstring(svg).attrib["viewBox"].split()[2:])
        uri = "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode("ascii")
        if main == stem and edition == "standard":
            thumbnails[main], uri = uri, None
        catalog[main].append([stem, label, edition, EDITIONS[edition], slug, uri, width, height])

    if set(thumbnails) != names:
        raise ValueError("Every main diagram type needs a standard example")
    for main, cases in catalog.items():
        cases.sort(key=lambda row: (main != row[0], row[1], list(EDITIONS).index(row[2])))
    filters, sections = [], []
    index = 0
    for group, (family, rows) in enumerate(groups.items(), 1):
        filters.append(f'<button type="button" data-filter="{group}" aria-pressed="false">{escape(family)}</button>')
        cards = []
        for row in rows:
            index += 1
            slug = row["id"]
            name, en, topic = (escape(row[k]) for k in ("name", "en", "topic"))
            values = {**row, "family": family, "cat": str(group)}
            attrs = " ".join(f'data-{k}="{escape(v)}"' for k, v in values.items() if k != "id")
            loading = "eager" if index <= 4 else "lazy"
            cards.append(
                f'<button class="card" id="{slug}" {attrs} type="button" aria-haspopup="dialog" '
                f'aria-label="{name}，{topic}，檢視大圖"><span class="preview">'
                f'<img src="{thumbnails[slug]}" alt="{name}範例，{topic}" loading="{loading}"></span>'
                f'<span class="caption"><span class="caption-row"><span class="idx">{index:02}</span>'
                f'<span class="name">{name}</span><span class="en" lang="en">{en}</span>'
                f'<span class="open">檢視 ↗</span></span><span class="topic">{topic}</span></span></button>'
            )
        sections.append(
            f'<section class="family" aria-labelledby="group{group}"><div class="section-head">'
            f'<span class="sec-no">{group:02} / {len(groups):02}</span><h2 id="group{group}">{escape(family)}</h2>'
            f'<span class="count">{len(rows)} 種</span></div><div class="grid">' + "".join(cards) + "</div></section>"
        )
    page = (COPY / "index.html.in").read_text("utf8")
    fields = {"FILTERS": "".join(filters), "SECTIONS": "\n".join(sections),
              "CATALOG": json.dumps(catalog, ensure_ascii=False, separators=(",", ":")),
              "COUNT": str(sum(map(len, catalog.values()))), "EXTRA": str(len(variants)),
              "VERSION": manifest["version"], "LICENSE": escape(license_text)}
    for key, value in fields.items():
        page = page.replace(f"@@{key}@@", value)
    if "@@" in page:
        raise ValueError("Unresolved gallery template field")
    return page


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    page = build()
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text("utf8") != page:
            sys.exit("Gallery is out of date")
        print("Gallery is up to date")
    else:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_bytes(page.encode("utf8"))
        print(OUTPUT)
