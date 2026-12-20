"""Check the exported examples at CVPR's column and text widths."""
import runpy
from itertools import combinations
from pathlib import Path

import matplotlib
import pytest
from pypdf import PdfReader

matplotlib.use("Agg")
import matplotlib.pyplot as plt

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
WIDE = {"bar_grid", "bar_metrics", "line_sensitivity", "scatter_split"}
# https://github.com/cvpr-org/author-kit/blob/main/cvpr.sty
TEXT_WIDTH = 6.875
COLUMN_WIDTH = (TEXT_WIDTH - 0.3125) / 2


@pytest.mark.parametrize("example", sorted(EXAMPLES.glob("*.py")), ids=lambda p: p.stem)
def test_paper_width_keeps_labels_near_body_size(example, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    wide = example.stem in WIDE
    with matplotlib.rc_context():
        try:
            runpy.run_path(str(example), run_name="__main__")
            fig = plt.gcf()
            assert fig.get_figwidth() == (20.5 if wide else 10.5)
            fig.canvas.draw()
            if example.stem == "line_sensitivity":
                # Count the panel with two vertical scales only once.
                panels = fig.axes[:3]
                assert sum(ax.bbox.width for ax in panels) > 0.65 * fig.bbox.width
            for ax in fig.axes:
                if not ax.axison:  # Legend-only panel.
                    continue
                if example.stem in {"line_sensitivity", "bar_metrics", "bar_grid"}:
                    assert ax.bbox.width > ax.bbox.height, ax.bbox.width / ax.bbox.height
                boxes = []
                for axis in (ax.xaxis, ax.yaxis):
                    lo, hi = sorted(axis.get_view_interval())
                    for tick in axis.get_major_ticks():
                        if lo <= tick.get_loc() <= hi:
                            boxes.extend(t.get_window_extent() for t in (tick.label1, tick.label2)
                                         if t.get_visible() and t.get_text())
                if ax.get_legend():
                    boxes.append(ax.get_legend().get_window_extent())
                assert not any(a.overlaps(b) for a, b in combinations(boxes, 2))
        finally:
            plt.close()

    page = PdfReader(tmp_path / "figures" / f"{example.stem}.pdf").pages[0]
    scale = (TEXT_WIDTH if wide else COLUMN_WIDTH) * 72 / float(page.mediabox.width)
    sizes = set()

    def record(text, cm, tm, font, size):
        if text.strip() and 24 <= size <= 32:  # Exclude titles and superscripts.
            sizes.add(size * scale)

    page.extract_text(visitor_text=record)
    assert sizes and min(sizes) >= 8 and max(sizes) <= 12.5, sizes
