"""Exercise figure-smith's font selection without distributing Graphik."""
import os
from copy import copy
from io import BytesIO
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import warnings

import matplotlib as mpl
from matplotlib import font_manager as fm
from matplotlib.figure import Figure
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import pubstyle as ps


def make_test_face(path, postscript_name="Graphik-Regular", family="Graphik"):
    # A synthetic face with a single character and no arrows.
    font = FontBuilder(1000, isTTF=True)
    names = [".notdef", "A"]
    font.setupGlyphOrder(names)
    font.setupCharacterMap({65: "A"})
    font.setupGlyf({name: TTGlyphPen(None).glyph() for name in names})
    font.setupHorizontalMetrics({name: (600, 0) for name in names})
    font.setupHorizontalHeader(ascent=800, descent=-200)
    font.setupNameTable({"familyName": family, "styleName": "Regular",
                         "fullName": family + " Regular", "psName": postscript_name})
    font.setupOS2()
    font.setupPost()
    font.save(path)


class GraphikTest(unittest.TestCase):
    def setUp(self):
        self.enterContext(mpl.rc_context())
        self.enterContext(patch.dict(os.environ, FIGURE_SMITH_GRAPHIK_PATH=""))
        manager = copy(fm.fontManager)
        manager.ttflist = [t for t in manager.ttflist if not t.name.startswith("Graphik")]
        self.enterContext(patch.object(fm, "fontManager", manager))
        self.enterContext(patch.object(fm, "findfont", manager.findfont))
        self.system_fonts = self.enterContext(patch.object(fm, "findSystemFonts", return_value=[]))
        self.font = Path(self.enterContext(tempfile.TemporaryDirectory())) / "Graphik-Regular.ttf"

    def test_new_system_font_wins_even_before_matplotlib_refreshes_its_cache(self):
        make_test_face(self.font)
        self.system_fonts.return_value = [str(self.font)]
        ps.apply_style()
        self.assertTrue(self.font.samefile(fm.findfont(fm.FontProperties())))

    def test_missing_corrupt_or_other_graphik_file_keeps_plotting(self):
        os.environ["FIGURE_SMITH_GRAPHIK_PATH"] = str(self.font)
        for case in ("missing", "unreadable", "1992 namesake"):
            if case == "unreadable":
                self.font.write_bytes(b"not a font")
            elif case == "1992 namesake":
                make_test_face(self.font, postscript_name="Graphik")
            with self.subTest(case=case), self.assertWarnsRegex(UserWarning, "Graphik Regular"):
                ps.apply_style()
                self.assertNotEqual(fm.FontProperties().get_name(), "Graphik")

    def test_unavailable_graphik_reports_actual_fallback_and_configuration(self):
        with self.assertWarnsRegex(UserWarning, "Graphik Regular.*FIGURE_SMITH_GRAPHIK_PATH") as notice:
            ps.apply_style()
        family = fm.FontProperties().get_name()
        self.assertIn(family, str(notice.warning))
        self.assertEqual(mpl.rcParams["font.sans-serif"], ["Helvetica", "Arial", "DejaVu Sans"])

    def test_loads_local_file_when_not_installed(self):
        make_test_face(self.font)
        os.environ["FIGURE_SMITH_GRAPHIK_PATH"] = str(self.font)
        ps.apply_style()
        self.assertTrue(self.font.samefile(fm.findfont(fm.FontProperties())))

    def test_pdf_fills_missing_arrows_even_if_first_fallback_also_lacks_them(self):
        # Windows keeps rendered font files locked until FreeType releases them.
        self.addCleanup(fm._get_font.cache_clear)
        make_test_face(self.font)
        fm.fontManager.addfont(self.font)
        other = self.font.with_name("Helvetica.ttf")
        make_test_face(other, "Helvetica", "Helvetica")
        fm.fontManager.ttflist = [t for t in fm.fontManager.ttflist if t.name != "Helvetica"]
        fm.fontManager.addfont(other)
        ps.apply_style()
        fig = Figure()
        fig.text(.5, .5, "A↑↓")
        pdf = BytesIO()
        with warnings.catch_warnings():
            warnings.filterwarnings("error", "Glyph .* missing from font")
            fig.savefig(pdf, format="pdf")
        self.assertIn(b"Graphik-Regular", pdf.getvalue())

    def test_registered_regular_takes_priority_over_local_path(self):
        make_test_face(self.font)
        fm.fontManager.addfont(self.font)
        local = self.font.with_name("local.ttf")
        make_test_face(local)
        os.environ["FIGURE_SMITH_GRAPHIK_PATH"] = str(local)
        ps.apply_style()
        self.assertTrue(self.font.samefile(fm.findfont(fm.FontProperties())))
