"""heatmap_sweep.py: a two-hyperparameter grid with a value in every cell and a color bar."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
sys.path.insert(0, str(SKILL / "examples"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import Normalize, to_hex

import heatmap_sweep as hs
import pubstyle as ps


class HeatmapSweepTest(unittest.TestCase):
    def setUp(self):
        self.fig, self.ax = hs.draw()

    def tearDown(self):
        plt.close(self.fig)

    def test_every_cell_shows_its_value(self):
        texts = {t.get_text() for t in self.ax.texts}
        for v in np.asarray(hs.VALUES).ravel():
            self.assertIn(hs.FMT.format(v), texts)

    def test_cell_values_are_larger_than_annotations(self):
        self.assertGreater(hs.CELL_FONT, ps.FONT["annot"])
        self.assertTrue(all(t.get_fontsize() == hs.CELL_FONT for t in self.ax.texts))

    def test_axis_and_color_bar_titles_are_32(self):
        bar = self.fig.axes[1]
        self.assertEqual(bar.get_ylabel(), hs.METRIC)
        for label in (self.ax.xaxis.label, self.ax.yaxis.label, bar.yaxis.label):
            self.assertEqual(label.get_fontsize(), 32, label.get_text())

    def test_color_bar_is_aligned_to_the_right_of_the_cells(self):
        self.fig.canvas.draw()
        grid, bar = (ax.bbox for ax in self.fig.axes)
        self.assertGreater(bar.x0, grid.x1)
        self.assertAlmostEqual(bar.y0, grid.y0, delta=1)
        self.assertAlmostEqual(bar.y1, grid.y1, delta=1)

    def test_text_is_white_on_dark_cells(self):
        values = np.asarray(hs.VALUES).ravel()
        cell_colors = hs.CMAP(Normalize(values.min(), values.max())(values))
        for text, color in zip(self.ax.texts, cell_colors):
            want = "white" if ps.is_dark(color[:3]) else "black"
            self.assertEqual(text.get_color(), want, text.get_text())

    def test_best_cell_is_bold(self):
        best = hs.FMT.format(np.max(hs.VALUES))
        bold = [t.get_text() for t in self.ax.texts if t.get_fontweight() == "bold"]
        self.assertEqual(bold, [best])

    def test_color_scale_runs_light_to_dark_red(self):
        low, high = hs.CMAP(0.0)[:3], hs.CMAP(1.0)[:3]
        self.assertEqual(to_hex(low), ps.REDS[-1])
        self.assertEqual(to_hex(high), ps.OURS)
        # luminance falls steadily, so neighboring values stay apart
        lum = [0.299 * r + 0.587 * g + 0.114 * b for r, g, b, _ in hs.CMAP(np.linspace(0, 1, 11))]
        self.assertTrue(all(a > b for a, b in zip(lum, lum[1:])))

    def test_best_cell_is_framed_within_its_own_area(self):
        i, j = np.unravel_index(np.argmax(hs.VALUES), np.shape(hs.VALUES))
        # The outer border, white inset and data fill share the cell center.
        for color, inset in [("#30262a", 0), ("#ffffff", 0.026), ("#b62b2e", 0.05)]:
            matches = [p for p in self.ax.patches if to_hex(p.get_facecolor()) == color]
            self.assertEqual(len(matches), 1, color)
            margin = hs.GAP / 2 + inset
            size = 1 - 2 * margin
            np.testing.assert_allclose(matches[0].get_bbox().bounds,
                                       (j + margin, i + margin, size, size))

    def test_text_uses_the_higher_contrast_color(self):
        self.assertTrue(ps.is_dark("#b62b2e"))
        self.assertFalse(ps.is_dark("#ce6561"))
        self.assertFalse(ps.is_dark("#777777"))

    def test_ticks_follow_the_grid(self):
        self.assertEqual([t.get_text() for t in self.ax.get_xticklabels()], ps.axis_labels(hs.ALPHAS))
        self.assertEqual([t.get_text() for t in self.ax.get_yticklabels()], ps.axis_labels(hs.BETAS))


class HeatmapSaveTest(unittest.TestCase):
    def test_example_writes_pdf_and_png(self):
        with tempfile.TemporaryDirectory() as out_dir:
            subprocess.run([sys.executable, str(SKILL / "examples" / "heatmap_sweep.py")],
                           cwd=out_dir, check=True, capture_output=True)
            for ext in ("pdf", "png"):
                self.assertTrue((Path(out_dir) / "figures" / f"heatmap_sweep.{ext}").exists(), ext)


if __name__ == "__main__":
    unittest.main()
