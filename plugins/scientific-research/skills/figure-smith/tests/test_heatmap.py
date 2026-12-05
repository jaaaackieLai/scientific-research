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
        for label in (self.ax.xaxis.label, self.ax.yaxis.label, bar.yaxis.label):
            self.assertEqual(label.get_fontsize(), 32, label.get_text())

    def test_has_color_bar(self):
        self.assertEqual(len(self.fig.axes), 2)  # heatmap + color bar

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
        bounds = lambda p: (p.get_x(), p.get_y(), p.get_width(), p.get_height())
        frames = [p for p in self.ax.patches if to_hex(p.get_facecolor()) == hs.FRAME["color"]]
        self.assertEqual(len(frames), 1)
        self.assertNotEqual(hs.FRAME["color"], "#000000")  # bright red, not black
        # The frame fills exactly the area every other cell fills: it does not overflow.
        half = hs.GAP / 2
        cell = (j + half, i + half, 1 - hs.GAP, 1 - hs.GAP)
        np.testing.assert_allclose(bounds(frames[0]), cell)
        # The best cell's color starts right at the frame's inner edge: no white in between.
        w = hs.FRAME["width"]
        inner = (cell[0] + w, cell[1] + w, cell[2] - 2 * w, cell[3] - 2 * w)
        self.assertTrue(any(np.allclose(bounds(p), inner) for p in self.ax.patches))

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
