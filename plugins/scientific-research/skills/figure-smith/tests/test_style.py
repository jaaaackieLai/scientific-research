"""apply_style() frames every axes on all four sides and sets the agreed font sizes."""
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import pubstyle as ps


class StyleTest(unittest.TestCase):
    def setUp(self):
        ps.apply_style()
        self.fig, self.ax = plt.subplots()

    def tearDown(self):
        plt.close(self.fig)

    def test_bar_and_ablation_fills(self):
        self.assertEqual(ps.GREENS[2:], ["#83aa90", "#adccb6", "#d6e7d9"])
        self.assertEqual(ps.PURPLES[2:], ["#aa94be", "#c5b5d5", "#e5dbec"])
        self.assertEqual([ps.OURS, *ps.REDS],
                         ["#b62b2e", "#ce6561", "#e59a91", "#f4c7bd", "#fff1eb"])

    def test_all_four_spines_visible(self):
        for side in ("top", "right", "bottom", "left"):
            self.assertTrue(self.ax.spines[side].get_visible(), side)

    def test_overrides_grid_and_hidden_frame_from_an_existing_style(self):
        with matplotlib.rc_context({"axes.grid": True, "axes.spines.left": False,
                                    "axes.spines.bottom": False}):
            ps.apply_style()
            fig, ax = plt.subplots()
            self.addCleanup(plt.close, fig)
            self.assertFalse(any(g.get_visible() for g in ax.get_xgridlines() + ax.get_ygridlines()))
            self.assertTrue(all(spine.get_visible() for spine in ax.spines.values()))

    def test_frame_and_ticks_use_matplotlib_defaults(self):
        default = matplotlib.rcParamsDefault
        for side in ("top", "right", "bottom", "left"):
            self.assertEqual(self.ax.spines[side].get_linewidth(), default["axes.linewidth"], side)
        for axis, name in ((self.ax.xaxis, "xtick"), (self.ax.yaxis, "ytick")):
            tick = axis.get_major_ticks()[0].tick1line
            self.assertEqual(tick.get_markeredgewidth(), default[f"{name}.major.width"], name)
            self.assertEqual(tick.get_markersize(), default[f"{name}.major.size"], name)

    def test_font_sizes(self):
        self.assertEqual(self.ax.xaxis.label.get_fontsize(), 28)
        self.assertEqual(self.ax.yaxis.label.get_fontsize(), 28)
        self.assertEqual(self.ax.get_xticklabels()[0].get_fontsize(), 28)
        self.assertEqual(self.ax.get_yticklabels()[0].get_fontsize(), 28)
        self.ax.plot([0, 1], [0, 1], label="a")
        legend_text = self.ax.legend().get_texts()[0]
        self.assertEqual(legend_text.get_fontsize(), 24)

    def test_line_widths_and_marker_size(self):
        plain, = self.ax.plot([0, 1], [0, 1])
        self.assertEqual(plain.get_linewidth(), 3)
        self.assertEqual(plain.get_markersize(), 10)
        self.assertEqual(self.ax.axhline(0.5, **ps.REFERENCE).get_linewidth(), 3)


if __name__ == "__main__":
    unittest.main()
