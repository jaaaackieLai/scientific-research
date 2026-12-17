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

    def run_export(self, *pages, ok=True):
        for i, body in enumerate(pages):
            (self.folder / f"{i}.svg").write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720">{body}</svg>',
                encoding="utf8",
            )
        result = subprocess.run(
            [sys.executable, ROOT / "scripts/export.py", self.folder, self.out],
            capture_output=True,
        )
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
            return Presentation(self.out)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.out.exists())

    def test_text_keeps_svg_formatting(self):
        slide = self.run_export(
            '<g font-family="Arial" font-size="18" fill="#123456">'
            '<text x="30" y="50">標題</text></g>'
        ).slides[0]
        run = slide.shapes[0].shapes[0].text_frame.paragraphs[0].runs[0]
        self.assertEqual((run.font.name, run.font.size.pt, str(run.font.color.rgb)),
                         ("Arial", 13.5, "123456"))

    def test_only_authored_objects_appear_on_each_slide(self):
        deck = self.run_export('<text>封面</text>', '<text id="page-number">附錄 A</text>')
        self.assertEqual([[s.text for s in slide.shapes] for slide in deck.slides],
                         [["封面"], ["附錄 A"]])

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

    def test_defaults_do_not_override_powerpoint_theme(self):
        slide = self.run_export(
            '<text x="12" y="40">Title</text>'
            '<g data-pptx-replace-with="table"><metadata type="application/json">'
            '{"x":20,"y":80,"width":600,"height":180,"columns":["Term"],'
            '"rows":[["Attention"]]}</metadata></g>'
        ).slides[0]
        self.assertTrue(slide.follow_master_background)
        self.assertIsNone(slide.shapes[0].text_frame.paragraphs[0].runs[0].font.name)
        cell = slide.shapes[1].table.cell(0, 0)
        self.assertIsNone(cell.fill.type)
        self.assertIsNone(cell.text_frame.paragraphs[0].font.name)
        self.assertIsNone(cell.text_frame.paragraphs[0].font.size)

    def test_column_proportions_and_validation(self):
        body = ('<g data-pptx-replace-with="table"><metadata type="application/json">'
                '{"x":64,"y":180,"width":800,"height":240,"columns":["Name","Explanation"],'
                '"widths":[1,3],"rows":[["Key","Used to match queries"]]}</metadata></g>')
        for bad in ("[1]", "[0,3]", "[-1,3]", "[true,3]"):
            self.run_export(body.replace("[1,3]", bad), ok=False)
        table = self.run_export(body).slides[0].shapes[0].table
        self.assertEqual([c.width for c in table.columns], [200*9525, 600*9525])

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

    def test_invalid_font_size(self):
        for size in ("0", "-1", "nan", "inf"):
            self.run_export(f'<text font-size="{size}">Body</text>', ok=False)

    def test_closed_path_resets_curve_origin(self):
        deck = self.run_export('<path d="M0 0 L90 90 Z Q30 30 60 0"/>')
        # Quadratic control (30,30) from (0,0) becomes cubic control (20,20).
        self.assertIn('x="190500" y="190500"', deck.slides[0].shapes[0].element.xml)
