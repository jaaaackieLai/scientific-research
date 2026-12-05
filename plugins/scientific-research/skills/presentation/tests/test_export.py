import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]


class Export(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.out = self.folder / "deck.pptx"

    def run_export(self, *pages, ok=True, flags=()):
        for i, body in enumerate(pages):
            (self.folder / f"{i}.svg").write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720">{body}</svg>',
                encoding="utf8",
            )
        result = subprocess.run(
            [sys.executable, ROOT / "scripts/export.py", self.folder, self.out, *flags],
            capture_output=True,
        )
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
            return Presentation(self.out)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.out.exists())

    def test_calibri_overrides_template_fonts(self):
        deck = self.run_export('<g><text font-family="Arial">Title</text></g>'
                               '<g data-pptx-replace-with="table"><metadata type="application/json">'
                               '{"x":20,"y":40,"width":500,"height":200,"columns":["Term"],'
                               '"rows":[["Attention"]]}</metadata></g>')
        shapes = deck.slides[0].shapes
        self.assertEqual(shapes[0].shapes[0].text_frame.paragraphs[0].runs[0].font.name, "Calibri")
        self.assertEqual(shapes[1].table.cell(1, 0).text_frame.paragraphs[0].font.name, "Calibri")

    def test_page_numbers_include_cover_and_update_total(self):
        deck = self.run_export('<text>Cover</text>',
                               '<text>Results</text><text id="page-number" x="800" y="680">old</text>')
        for i, slide in enumerate(deck.slides, 1):
            numbers = [s.text for s in slide.shapes if s.name == "page-number"]
            self.assertEqual(numbers, [f"{i:02} / 02"])

    def test_native_equation_in_group(self):
        deck = self.run_export(
            r'<g><text x="30" y="80">Score \(\frac{QK^T}{\sqrt{d_k}}\)</text></g>'
        )
        root = deck.slides[0].shapes[0].shapes[0].element
        self.assertEqual(root.find('.//{*}t').text, "Score ")
        math = root.find('.//{http://schemas.microsoft.com/office/drawing/2010/main}m')
        self.assertIsNotNone(math)
        for name in ("oMath", "f", "num", "den", "rad", "sSub", "sSup"):
            self.assertIsNotNone(math.find('.//{*}' + name), name)
        self.assertEqual({n.get("typeface") for n in math.findall('.//{*}latin')}, {"Cambria Math"})

    def test_equation_table_and_math_validation(self):
        import json
        data = json.dumps(dict(x=5, y=10, width=450, height=130, columns=["Cost"],
                               rows=[[r"Work \(\mathrm{O}(n^2d)\) per layer"]]))
        deck = self.run_export('<g data-pptx-replace-with="table"><metadata type="application/json">'
                               + data + '</metadata></g>')
        cell = deck.slides[0].shapes[0].table.cell(1, 0)
        self.assertIsNotNone(cell._tc.find('.//{*}sSup'))
        self.assertEqual(cell.text, "Work  per layer")

    def test_structured_operators(self):
        deck = self.run_export(
            r'<text>\(\sum_{i=1}^{n}{x_i^2}+\int_0^1{x}\)</text>'
            r'<text>\([\matrix{a&amp;b\\c&amp;d}]\)</text>'
        )
        root = deck.slides[0].element
        for tag, count in [("nary", 2), ("sSubSup", 1), ("mr", 2)]:
            self.assertEqual(len(root.findall('.//{*}' + tag)), count)

    def test_invalid_math_fails_closed(self):
        for expr in (r"\(\frac{x}\)", r"\(\unknown{x}\)", r"\(x", r"\(x^^2\)",
                     r"\(\matrix{a&amp;b\\c}\)"):
            self.run_export('<text>' + expr + '</text>', ok=False)

    def test_explicit_equation_box(self):
        deck = self.run_export(
            r'<text x="500" y="100" text-anchor="middle" data-pptx-width="400" '
            r'data-pptx-height="120">\(\frac{1}{2}\)</text>')
        shape = deck.slides[0].shapes[0]
        self.assertEqual((shape.left, shape.width, shape.height),
                         tuple(n * 9525 for n in (300, 400, 120)))

    def test_size_is_strict_by_default_and_legacy_is_explicit(self):
        small = '<g font-size="31"><text>Required</text></g>'
        self.run_export(small, ok=False)
        self.run_export(small, flags=("--allow-small-text",))

    def test_python_api_checks_size_without_a_flag(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        try:
            from export import build
            (self.folder / "page.svg").write_text(
                '<svg viewBox="0 0 1280 720"><text font-size="31">Body</text></svg>',
                encoding="utf8")
            with self.assertRaisesRegex(ValueError, "24 pt"):
                build(self.folder, self.out)
            self.assertFalse(self.out.exists())
        finally:
            sys.path.pop(0)

    def test_reading_size(self):
        flags = ("--check-reading-size",)
        self.run_export('<g font-size="31"><text>Required</text></g>', flags=flags, ok=False)
        deck = self.run_export(
            '<text>Body</text><text font-size="17" data-pptx-role="metadata">Source</text>'
            '<g data-pptx-replace-with="table"><metadata type="application/json">'
            '{"x":20,"y":80,"width":600,"height":180,"columns":["Term"],'
            '"rows":[["Attention"]]}</metadata></g>', flags=flags)
        shapes = deck.slides[0].shapes
        self.assertEqual(shapes[0].text_frame.paragraphs[0].runs[0].font.size.pt, 24)
        self.assertEqual(shapes[1].text_frame.paragraphs[0].runs[0].font.size.pt, 12.75)
        self.assertEqual(shapes[2].table.cell(1, 0).text_frame.paragraphs[0].font.size.pt, 24)

    def test_theme_applies_to_native_tables_equations_and_page_numbers(self):
        body = (r'<g data-pptx-replace-with="table"><metadata type="application/json">'
                r'{"x":64,"y":160,"width":900,"height":220,"columns":["Term","Value"],'
                r'"rows":[["Width","\\(d_k\\)"]]}</metadata></g>')
        for index, style in enumerate(("S01", "S05")):
            (self.folder / f"{index}.svg").write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" '
                f'data-pptx-style="{style}">{body}</svg>', encoding="utf8")
        light, dark = self.run_export().slides
        def colors(slide):
            table = slide.shapes[0].table
            head = table.cell(0, 0)
            cell = table.cell(1, 1)
            self.assertIsNotNone(cell._tc.find(".//{*}oMath"))
            self.assertEqual(cell.text_frame.paragraphs[0].font.size.pt, 24)
            return (str(head.fill.fore_color.rgb),
                    str(cell.text_frame.paragraphs[0].font.color.rgb),
                    str(slide.shapes[1].text_frame.paragraphs[0].runs[0].font.color.rgb))
        self.assertEqual(colors(light), ("EDF0F2", "15202B", "485664"))
        self.assertEqual(colors(dark), ("183854", "F4FAFF", "C2D8EA"))

    def test_column_proportions_and_validation(self):
        body = ('<g data-pptx-replace-with="table"><metadata type="application/json">'
                '{"x":64,"y":180,"width":800,"height":240,"columns":["Name","Explanation"],'
                '"widths":[1,3],"rows":[["Key","Used to match queries"]]}</metadata></g>')
        for bad in ("[1]", "[0,3]", "[-1,3]", "[true,3]"):
            self.run_export(body.replace("[1,3]", bad), ok=False)
        table = self.run_export(body).slides[0].shapes[0].table
        self.assertEqual([c.width for c in table.columns], [200*9525, 600*9525])

    def test_nested_page_number_cannot_bypass_size_check(self):
        self.run_export('<g><text id="page-number" font-size="18">Body</text></g>', ok=False)

    def test_style_switch_maps_layout_colors_and_native_table(self):
        slide = self.run_export(
            '<rect width="100" height="100" fill="#FFFFFF"/>'
            '<g fill="#15202B"><text>Input</text></g>'
            '<g data-pptx-replace-with="table"><metadata type="application/json">'
            '{"x":64,"y":180,"width":900,"height":240,"columns":["Key"],"rows":[["Query"]]}'
            '</metadata></g>', flags=("--style", "S05")).slides[0]
        self.assertEqual(str(slide.shapes[0].fill.fore_color.rgb), "0B2137")
        run = slide.shapes[1].shapes[0].text_frame.paragraphs[0].runs[0]
        self.assertEqual(str(run.font.color.rgb), "F4FAFF")
        self.assertEqual(str(slide.shapes[2].table.cell(0, 0).fill.fore_color.rgb), "183854")

    def test_picture(self):
        from PIL import Image
        from pptx.util import Inches
        for ext in ("png", "jpg"):
            Image.new("RGB", (240, 120)).save(self.folder / ("圖." + ext))
        deck = self.run_export(*[
            f'<g><image id="source" href="圖.{ext}" x="0" y="0" width="192" height="192"/></g>'
            for ext in ("png", "jpg")])
        for slide in deck.slides:
            pic = slide.shapes[0].shapes[0]
            self.assertEqual(pic.name, "source")
            self.assertEqual((pic.width, pic.height, pic.top), (Inches(2), Inches(1), Inches(.5)))
            self.assertEqual(pic.image.size, (240, 120))

    def test_unsafe_picture(self):
        for href in ("../outside.png", "https://example.com/a.png", "missing.png"):
            self.run_export(f'<image href="{href}" width="10" height="10"/>', ok=False)

    def test_vectors(self):
        deck = self.run_export(
            '<g id="stage"><rect width="130" height="80"/><text x="20" y="50" fill="#ffffff">測試</text></g>',
            '<path d="M30 50 a40 40 0 0 1 80 0 Z"/>',
        )
        self.assertEqual(len(deck.slides), 2)
        group = deck.slides[0].shapes[0]
        self.assertEqual(group.name, "stage")
        self.assertEqual(group.shapes[1].text, "測試")
        self.assertIn("cubicBezTo", deck.slides[1].shapes[0].element.xml)
        with zipfile.ZipFile(self.out) as z:
            for name in z.namelist():
                self.assertFalse(name.startswith("ppt/media/"))
                if name.startswith("ppt/slides/slide"):
                    for tag in (b"<p:pic", b"<p:timing", b"<p:transition"):
                        self.assertNotIn(tag, z.read(name))

    def test_reject_chart(self):
        self.run_export('<g data-pptx-replace-with="chart"><metadata type="application/json">'
                        '{"x":0,"y":0,"width":500,"height":300,"type":"line",'
                        '"categories":["A"],"series":[{"name":"X","values":[1]}]}'
                        '</metadata></g>', ok=False)

    def test_table(self):
        deck = self.run_export('<g data-pptx-replace-with="table"><metadata type="application/json">'
                               '{"x":20,"y":40,"width":500,"height":200,"columns":["詞"],'
                               '"rows":[["注意力"]]}</metadata></g>')
        self.assertEqual(deck.slides[0].shapes[0].table.cell(1, 0).text, "注意力")

    def test_reject_unsupported(self):
        for body in [
            "<animate/>",
            "<video/>",
            "<image/>",
            '<text transform="rotate(90)">x</text>',
        ]:
            self.run_export(body, ok=False)

    def test_preserve_existing(self):
        self.run_export('<text x="10" y="40">Original</text>')
        original = self.out.read_bytes()
        result = subprocess.run(
            [sys.executable, ROOT / "scripts/export.py", self.folder, self.out],
            capture_output=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(original, self.out.read_bytes())

    def test_invalid_data(self):
        self.run_export(
            '<g data-pptx-replace-with="chart"><metadata type="application/json">'
            '{"x":0,"y":0,"width":600,"height":400,"type":"line","categories":["A"],'
            '"series":[{"name":"X","values":[1,2]}]}</metadata></g>',
            ok=False,
        )

    def test_closed_path_resets_curve_origin(self):
        deck = self.run_export('<path d="M0 0 L90 90 Z Q30 30 60 0"/>')
        # Quadratic control (30,30) from (0,0) becomes cubic control (20,20).
        self.assertIn('x="190500" y="190500"', deck.slides[0].shapes[0].element.xml)
