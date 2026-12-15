"""Render crossings to verify proposed-method lines and markers remain visible."""
import importlib.util
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_rgb

import pubstyle as ps

spec = importlib.util.spec_from_file_location("line_sensitivity", SKILL / "examples" / "line_sensitivity.py")
template = importlib.util.module_from_spec(spec)
spec.loader.exec_module(template)


class LinePaletteTest(unittest.TestCase):
    def test_baseline_lines_share_the_second_bar_shade(self):
        for hue, family in (("blue", ps.BLUES), ("green", ps.GREENS),
                            ("yellow", ps.YELLOWS), ("purple", ps.PURPLES)):
            self.assertEqual(ps.LINE_COLORS[hue], family[1], hue)

    def test_sensitivity_lines_and_twin_axis_labels(self):
        fig = template.draw()
        self.addCleanup(plt.close, fig)
        for ax in fig.axes[:2]:
            curves = [line for line in ax.lines if line.get_label() in template.METHODS]
            self.assertEqual([line.get_color() for line in curves],
                             [ps.BLUES[1], ps.GREENS[1], ps.OURS])
            for line in curves:
                self.assertEqual(line.get_markersize(), 10)
                self.assertEqual(line.get_linestyle(), "-")
                self.assertIn(line.get_alpha(), (None, 1))
                self.assertGreater(len(line.get_xdata()), 1)
        for ax, color in zip(fig.axes[2:], [ps.REDS[0], ps.OURS]):
            self.assertEqual(ax.lines[0].get_color(), color)
            self.assertEqual(ax.yaxis.label.get_color(), color)
            self.assertIn(ax.yaxis.label.get_alpha(), (None, 1))


class LineLayeringTest(unittest.TestCase):
    def render(self, crossing):
        for name in ("METHODS", "COLORS", "MARKERS"):
            self.addCleanup(setattr, template, name, getattr(template, name))
        # Draw ours FIRST: priority must survive a baseline drawn later.
        template.METHODS = ["Ours", "Baseline"]
        template.COLORS = [ps.OURS, ps.LINE_COLORS["blue"]]
        template.MARKERS = ["o", "s"]
        ys = [[-1, 1], [1, -1]] if crossing else [[0, 1], [0, -1]]
        ps.apply_style()
        fig, ax = plt.subplots(figsize=(3, 3), dpi=100)
        template.curves(ax, [0, 1], ys)
        # Bands and reference lines added later also belong behind the methods.
        ax.fill_between([-1, 2], -2, 2, color=ps.GRAY, zorder=1)
        ax.axhline(0, **ps.REFERENCE)
        ax.set_xlim(-0.5, 1.5)
        ax.set_ylim(-1.5, 1.5)
        ax.set_axis_off()
        fig.canvas.draw()
        x, y = ax.transData.transform((0.5 if crossing else 0, 0))
        pixels = np.asarray(fig.canvas.buffer_rgba())
        rgb = pixels[pixels.shape[0] - 1 - round(y), round(x), :3]
        plt.close(fig)
        return rgb

    def check_ours_visible(self, crossing):
        expected = np.array(to_rgb(ps.OURS)) * 255
        np.testing.assert_allclose(self.render(crossing), expected, atol=2,
                                   err_msg="The baseline obscures the proposed method")

    def test_regular_crossing(self):
        self.check_ours_visible(crossing=True)

    def test_regular_overlapping_marker(self):
        self.check_ours_visible(crossing=False)


if __name__ == "__main__":
    unittest.main()
