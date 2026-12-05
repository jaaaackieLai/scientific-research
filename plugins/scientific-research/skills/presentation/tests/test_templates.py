"""Exercise the bundled examples through the same CLI used by the skill."""

import json
import re
from xml.etree import ElementTree as ET
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]


class Templates(unittest.TestCase):
    def export(self, folder, ids):
        src = ROOT / "assets" / folder
        self.assertEqual([p.stem for p in sorted(src.glob("*.svg"))], ids)
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            out = Path(tmp) / "templates.pptx"
            subprocess.run(
                [sys.executable, ROOT / "scripts/export.py", src, out], check=True
            )
            deck = Presentation(out)
        self.assertEqual(len(deck.slides), len(ids))
        return deck

    def test_official_sources_use_current_text_and_styles(self):
        palettes = json.loads((ROOT / "assets/palettes.json").read_text())
        for folder in ("styles", "layouts", "example"):
            for path in (ROOT / "assets" / folder).glob("*.svg"):
                with self.subTest(page=path.name):
                    root = ET.parse(path).getroot()
                    self.assertIn(root.get("data-pptx-style"), palettes)
                    self.assertNotRegex("".join(root.itertext()), r"[\u3400-\u9fff]")
                    self.assertEqual(root.get("font-family"), "Calibri")
                    colors = set(palettes[root.get("data-pptx-style")].values()) | {"none"}
                    for node in root.iter():
                        for attr in ("fill", "stroke"):
                            if attr in node.attrib:
                                self.assertIn(node.get(attr), colors)
                        if node.get("font-family"):
                            self.assertEqual(node.get("font-family"), "Calibri")

    def test_complete_example(self):
        deck = self.export("example", [f"{i:02}" for i in range(1, 7)])
        xml = "".join(slide.element.xml for slide in deck.slides)
        for marker in ("Outline", "Conclusion", "<a:tbl>", "<m:oMath>", "Cambria Math", "06 / 06"):
            self.assertIn(marker, xml)

    def test_every_layout_can_use_each_palette(self):
        palettes = json.loads((ROOT / "assets/palettes.json").read_text())
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            for style, palette in palettes.items():
                with self.subTest(style=style):
                    out = Path(tmp) / (style + ".pptx")
                    subprocess.run([sys.executable, ROOT / "scripts/export.py",
                                    ROOT / "assets/layouts", out, "--style", style], check=True)
                    for slide in Presentation(out).slides:
                        colors = {"#" + e.get("val") for e in slide.element.findall(".//{*}srgbClr")}
                        self.assertTrue(colors <= set(palette.values()), colors)

    def test_catalog_covers_current_templates(self):
        folder = ROOT / "style-review"
        html = (folder / "compare.html").read_text(encoding="utf8")
        ids = re.findall(r'src="previews/([SL]\d\d)\.png"', html)
        expected = [p.stem for group in ("styles", "layouts")
                    for p in sorted((ROOT / "assets" / group).glob("*.svg"))]
        self.assertEqual(ids, expected)
        self.assertEqual(len(Presentation(folder / "comparison.pptx").slides), len(ids))
        for name in ids:
            self.assertTrue((folder / "previews" / (name + ".png")).is_file(), name)

    def test_styles(self):
        deck = self.export("styles", "S01 S02 S05 S10 S12 S17".split())
        for slide in deck.slides:
            self.assertIn("<a:t>", slide.element.xml)
            self.assertNotIn("<p:pic>", slide.element.xml)

    def test_layouts(self):
        deck = self.export("layouts", [f"L{i:02}" for i in range(1, 21)])
        self.assertIn("figure", deck.slides[18].element.xml.lower())
        self.assertTrue(all("<c:chart" not in slide.element.xml for slide in deck.slides))
        self.assertIn("<a:tbl>", deck.slides[19].element.xml)
