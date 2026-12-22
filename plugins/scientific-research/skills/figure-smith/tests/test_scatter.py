"""Scatter markers use their own (fill, edge) palette, kept apart from the line palettes."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_hex, to_rgb

import pubstyle as ps

# Default order for up to four groups.
EXPECTED = [
    ("#d58b9d", "#94445d"),  # rose red
    ("#91a8c4", "#3d5878"),  # mist blue
    ("#4ea881", "#3d8365"),  # jade green
    ("#b99dd8", "#907aa8"),  # purple
]


class ScatterPaletteTest(unittest.TestCase):
    def test_palette_matches_reference_swatches(self):
        self.assertEqual(ps.SCATTER, EXPECTED)

    def test_palette_is_separate_from_line_colors(self):
        line_colors = {c.lower() for c in [ps.OURS, *ps.REDS, *ps.BLUES, *ps.GREENS, *ps.YELLOWS, *ps.PURPLES]}
        scatter_colors = {c for pair in ps.SCATTER for c in pair}
        self.assertFalse(line_colors & scatter_colors)


class ScatterKwTest(unittest.TestCase):
    def setUp(self):
        ps.apply_style()
        self.fig, self.ax = plt.subplots()

    def tearDown(self):
        plt.close(self.fig)

    def test_fill_is_translucent_and_edge_is_opaque(self):
        points = self.ax.scatter([0, 1], [0, 1], **ps.scatter_kw(2))
        face, edge = points.get_facecolors()[0], points.get_edgecolors()[0]
        fill, outline = ps.SCATTER[2]
        self.assertEqual(to_hex(face[:3]), fill)
        self.assertAlmostEqual(face[3], 0.9)
        self.assertEqual(to_hex(edge[:3]), outline)
        self.assertAlmostEqual(edge[3], 1.0)
        self.assertAlmostEqual(points.get_linewidths()[0], 0.8)

    def test_alpha_can_be_overridden(self):
        points = self.ax.scatter([0], [0], **ps.scatter_kw(0, alpha=1.0))
        self.assertAlmostEqual(points.get_facecolors()[0][3], 1.0)


class ScatterMutedTest(unittest.TestCase):
    def setUp(self):
        ps.apply_style()
        self.fig, self.ax = plt.subplots()

    def tearDown(self):
        plt.close(self.fig)

    def test_muted_colors_blend_group_color_with_gray(self):
        points = self.ax.scatter([0], [0], **ps.scatter_muted_kw(1))
        fill, edge = ps.SCATTER[1]
        w = ps.MUTED_GRAY
        for got, color in ((points.get_facecolors()[0], fill), (points.get_edgecolors()[0], edge)):
            want = (1 - w) * np.array(to_rgb(color)) + w * np.array(to_rgb(ps.GRAY))
            np.testing.assert_allclose(got[:3], want, atol=1e-6)
        self.assertAlmostEqual(points.get_facecolors()[0][3], 0.9)
        self.assertAlmostEqual(points.get_linewidths()[0], 0.8)


class ScatterSplitExampleTest(unittest.TestCase):
    def test_three_panels_whole_then_each_group(self):
        sys.path.insert(0, str(SKILL / "examples"))
        import scatter_split
        fig, axes = scatter_split.draw()
        try:
            self.assertEqual(len(axes), 3)
            whole, = axes[0].collections
            self.assertEqual(to_hex(whole.get_facecolors()[0][:3]), EXPECTED[3][0])  # purple
            for k, ax in enumerate(axes[1:]):
                top = max(ax.collections, key=lambda c: c.get_zorder())
                self.assertEqual(to_hex(top.get_facecolors()[0][:3]), ps.SCATTER[k][0])  # red, then blue
                self.assertEqual(len(ax.collections), 2)
        finally:
            plt.close(fig)


class ScatterLegendTest(unittest.TestCase):
    def test_example_legend_sits_inside_the_axes(self):
        sys.path.insert(0, str(SKILL / "examples"))
        import scatter_overlap
        fig, ax = scatter_overlap.draw()
        try:
            self.assertIsNotNone(ax.get_legend())
            self.assertEqual(len(fig.axes), 1)  # no separate legend panel
        finally:
            plt.close(fig)


class ScatterExampleTest(unittest.TestCase):
    def test_example_writes_pdf_and_png(self):
        with tempfile.TemporaryDirectory() as out_dir:
            subprocess.run([sys.executable, str(SKILL / "examples" / "scatter_overlap.py")],
                           cwd=out_dir, check=True, capture_output=True)
            for ext in ("pdf", "png"):
                self.assertTrue((Path(out_dir) / "figures" / f"scatter_overlap.{ext}").exists(), ext)


if __name__ == "__main__":
    unittest.main()
