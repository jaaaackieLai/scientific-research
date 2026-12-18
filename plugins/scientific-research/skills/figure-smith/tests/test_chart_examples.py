"""Check each example's data and styling through its draw() entry point."""
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "examples"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


class ChartExamplesTest(unittest.TestCase):
    def render(self, example):
        with matplotlib.rc_context({"axes.grid": True}):
            fig, ax = example.draw()
            self.addCleanup(plt.close, fig)
            fig.tight_layout(pad=2)
            fig.canvas.draw()
            self.assertTrue(ax.get_frame_on())
            for side in ("left", "bottom", "top", "right"):
                self.assertTrue(ax.spines[side].get_visible(), side)
            self.assertFalse(any(g.get_visible() for g in ax.get_xgridlines() + ax.get_ygridlines()))
            return ax

    def test_bubble_area_tracks_parameters_at_measured_coordinates(self):
        import bubble

        ax = self.render(bubble)
        sizes = {tuple(xy): s for points in ax.collections
                 for xy, s in zip(points.get_offsets(), points.get_sizes())}
        self.assertEqual(len(sizes), 8)
        self.assertAlmostEqual(sizes[65, 89] / sizes[24, 87], 96 / 30)

    def test_bubble_legend_only_shows_parameter_counts_and_size_keys(self):
        import bubble

        legend = self.render(bubble).get_legend()
        self.assertEqual(legend.get_title().get_text(), "")
        self.assertEqual([t.get_text() for t in legend.get_texts()], ["10M", "40M", "90M"])
        diameters = [key.get_markersize() for key in legend.get_lines()]
        np.testing.assert_allclose(diameters, np.array([1, 2, 3]) * diameters[0])

    def test_bubble_legend_is_boxed_inside_the_top_right_above_the_bubbles(self):
        import bubble

        ax = self.render(bubble)
        legend = ax.get_legend()
        self.assertTrue(legend.get_frame_on())
        box = legend.get_window_extent()
        self.assertTrue(0 < ax.bbox.x1 - box.x1 < 0.05 * ax.bbox.width)
        self.assertTrue(0 < ax.bbox.y1 - box.y1 < 0.07 * ax.bbox.height)
        for points in ax.collections:
            _, y = ax.transData.transform(points.get_offsets()[0])
            radius = np.sqrt(points.get_sizes()[0]) * ax.figure.dpi / 144
            self.assertLess(y + radius, box.y0)

    def test_radar_polygons_close_on_one_scale(self):
        import radar

        ax = self.render(radar)
        profiles = ax.get_legend_handles_labels()[0]
        self.assertEqual(len(profiles), 3)
        for line in profiles:
            xy = line.get_xydata()
            self.assertEqual(len(xy), 6)
            np.testing.assert_allclose(xy[0], xy[-1])
        proposed = next(line for line in profiles if line.get_label() == "Model C")
        np.testing.assert_allclose(np.linalg.norm(proposed.get_xydata()[:-1], axis=1),
                                   [87, 86, 62, 64, 92])

    def test_radar_has_unlabelled_dashed_guides_and_a_short_metric_label(self):
        import radar

        ax = self.render(radar)
        self.assertEqual(ax.get_xlabel(), "Accuracy (%) ↑")
        rings = [line for line in ax.lines if line.is_dashed() and len(line.get_xdata()) > 2]
        self.assertEqual(len(rings), 5)
        self.assertEqual({t.get_text() for t in ax.texts}, set(radar.CONDITIONS))
        for line, level in zip(rings, [20, 40, 60, 80, 100]):
            np.testing.assert_allclose(np.linalg.norm(line.get_xydata(), axis=1), level)

    def test_radar_labels_clear_the_model_points(self):
        import radar

        ax = self.render(radar)
        for line in ax.get_legend_handles_labels()[0]:
            radius = line.get_markersize() * ax.figure.dpi / 144
            for x, y in ax.transData.transform(line.get_xydata()):
                for text in ax.texts:
                    self.assertFalse(text.get_window_extent().padded(radius).contains(x, y),
                                     text.get_text())

    def test_beeswarm_preserves_every_latency_without_overlapping_markers(self):
        import beeswarm

        ax = self.render(beeswarm)
        points, = ax.collections
        offsets = points.get_offsets()
        np.testing.assert_allclose(np.sort(offsets[:, 0]), sorted(beeswarm.LATENCIES))
        xy = ax.transData.transform(offsets)
        distances = np.linalg.norm(xy[:, None] - xy[None, :], axis=2)
        np.fill_diagonal(distances, np.inf)
        diameter = np.sqrt(points.get_sizes()[0]) + points.get_linewidths()[0]
        self.assertGreaterEqual(distances.min(), diameter * ax.figure.dpi / 72)

    def test_beeswarm_identifies_the_requests_and_highlights_the_slowest(self):
        import beeswarm

        ax = self.render(beeswarm)
        labels = {t.get_text(): t for t in ax.texts}
        self.assertEqual(set(labels), {"Requests (n = 90)", "46.8"})
        self.assertIn("(ms)", ax.get_xlabel())
        self.assertEqual(labels["46.8"].xy[0], 46.8)
        points, = ax.collections
        unique, counts = np.unique(points.get_facecolors(), axis=0, return_counts=True)
        self.assertEqual(sorted(counts), [1, 89])
        slowest = np.argmax(points.get_offsets()[:, 0])
        np.testing.assert_allclose(points.get_facecolors()[slowest], unique[counts.argmin()])

    def test_bar_horizontal_starts_from_zero_and_keeps_categories_aligned(self):
        import bar_horizontal

        ax = self.render(bar_horizontal)
        self.assertEqual(ax.get_xlim()[0], 0)
        labels = [tick.get_text() for tick in ax.get_yticklabels()]
        lengths = {labels[round(bar.get_y() + bar.get_height() / 2)]: bar.get_width()
                   for bar in ax.patches}
        self.assertEqual(lengths["Attention"], 36)
        self.assertEqual(lengths["Pooling"], 4)
        self.assertEqual(sum(lengths.values()), 100)

    def test_bar_horizontal_emphasizes_the_largest_share_and_grades_the_rest(self):
        import bar_horizontal

        ax = self.render(bar_horizontal)
        bars = sorted(ax.patches, key=lambda bar: bar.get_width(), reverse=True)
        peak, *others = [bar.get_facecolor()[:3] for bar in bars]
        self.assertGreater(peak[0], peak[2])
        for red, green, blue in others:
            self.assertEqual(red, green)
            self.assertEqual(green, blue)
        self.assertTrue(np.all(np.diff([rgb[0] for rgb in others]) > 0))

    def test_area_chart_fills_from_zero_to_the_measured_peak(self):
        import area

        ax = self.render(area)
        self.assertEqual(ax.get_ylim()[0], 0)
        vertices = ax.collections[0].get_paths()[0].vertices
        self.assertEqual(vertices[:, 1].min(), 0)
        np.testing.assert_allclose(vertices[np.argmax(vertices[:, 1])], [15, 21])

    def test_area_chart_arrow_and_contrasting_marker_identify_the_peak(self):
        import area

        ax = self.render(area)
        label, = [t for t in ax.texts if "21 GB" in t.get_text()]
        self.assertIsNotNone(label.arrow_patch)
        self.assertEqual(label.xy, (15, 21))
        curve, peak = ax.lines
        np.testing.assert_allclose(peak.get_xydata(), [[15, 21]])
        self.assertNotEqual(peak.get_color(), curve.get_color())

    def test_bar_stacked_has_no_gaps_or_overlaps_and_shows_absolute_totals(self):
        import bar_stacked

        ax = self.render(bar_stacked)
        self.assertEqual(ax.get_ylim()[0], 0)
        self.assertEqual(len(ax.containers), 3)
        for bars, expected in zip(zip(*ax.containers), [20, 30, 48, 72], strict=True):
            height = 0
            for bar in bars:
                self.assertEqual(bar.get_y(), height)
                height += bar.get_height()
            self.assertEqual(height, expected)


if __name__ == "__main__":
    unittest.main()
