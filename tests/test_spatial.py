from __future__ import annotations

import datetime as dt

import numpy as np
import pytest

from figurista.craft import sig_bracket
from figurista.preflight import check_figure
from figurista.profiles import load_profile
from figurista.style import figure


def test_pack_labels_1d_pava_optimal_non_overlapping():
    from figurista.spatial import pack_labels_1d

    packed = pack_labels_1d([5.0, 5.0, 5.2, 12.0], min_sep=1.5, lo=0.0, hi=15.0)
    assert len(packed) == 4
    for a, b in zip(packed[:-1], packed[1:]):
        assert b - a >= 1.5 - 1e-6
    assert packed[0] >= 0.0 and packed[-1] <= 15.0
    # Uncrowded top point should remain near 12.0
    assert packed[3] == pytest.approx(12.0, abs=0.05)

    # Tight container gracefully preserves sorted order for unsorted targets
    tight = pack_labels_1d([10.0, 2.0, 6.0], min_sep=5.0, lo=0.0, hi=6.0)
    assert tight == pytest.approx([6.0, 0.0, 3.0])


def test_obstacle_grid_find_free_pocket_and_smart_annotate_avoid_curves_and_scatter():
    from figurista.spatial import ObstacleGrid, find_free_pocket, smart_annotate, smart_note

    nat = load_profile("nature")
    with figure(nat, "double", 80, look="journal") as fig:
        ax = fig.add_subplot()
        x = np.linspace(0.0, 10.0, 120)
        y = 100.0 * np.exp(-0.35 * x)
        ax.plot(x, y, lw=1.8, color="#5c0d43")
        rng = np.random.default_rng(7)
        ax.scatter(rng.uniform(0.5, 4.0, 60), rng.uniform(5.0, 45.0, 60), s=12, color="#7679cb")
        ax.set_xlim(0.0, 10.5)
        ax.set_ylim(0.0, 110.0)

        grid = ObstacleGrid.from_axes(ax)
        assert grid.occupancy.sum() > 0

        px, py = find_free_pocket(ax, 90.0, 28.0, anchor_data=(2.0, float(100.0 * np.exp(-0.7))), prefer="nearest")
        assert 0.0 <= px <= 10.5 and 0.0 <= py <= 110.0

        ann = smart_annotate(ax, (2.0, float(100.0 * np.exp(-0.7))), "Inflection\n(y = 49.7)", fontsize=6.5)
        assert hasattr(ann, "_figurista_src")
        smart_note(ax, "n = 60 points · exponential decay", corner="auto", fontsize=6.0)

        fmap = {f.id: f for f in check_figure(fig, nat)}
        assert fmap["layout.collision"].level == "ok", fmap["layout.collision"]
        assert fmap["layout.occlusion"].level == "ok", fmap["layout.occlusion"]


def test_auto_headroom_and_non_numeric_line_safety():
    from figurista.spatial import ObstacleGrid, auto_headroom

    nat = load_profile("nature")
    with figure(nat, "single", 70, look="journal") as fig:
        ax = fig.add_subplot()
        ax.bar([0, 1, 2], [3.7, 3.73, 5.09], width=0.5)
        ax.set_ylim(0.0, 5.3)
        lo, hi = auto_headroom(ax, brackets=1, top_note=True)
        assert lo == pytest.approx(0.0)
        assert hi >= 5.09 * 1.24
        sig_bracket(ax, 0, 2, 5.25, "+1.37 kg", height=0.14)
        ax.text(0.02, 0.98, "Top note", transform=ax.transAxes, va="top", ha="left", fontsize=6.0)
        fmap = {f.id: f for f in check_figure(fig, nat)}
        assert fmap["layout.collision"].level == "ok", fmap["layout.collision"]

    # Must not crash on categorical or datetime lines or empty axes
    with figure(nat, "single", 65, look="journal") as fig_misc:
        ax1 = fig_misc.add_subplot(1, 2, 1)
        ax1.plot(["A", "B", "C", "D"], [1.0, 3.0, 2.0, 4.0])
        ax2 = fig_misc.add_subplot(1, 2, 2)
        ax2.plot([dt.date(2026, 1, d) for d in range(1, 5)], [1.0, 2.0, 4.0, 3.0])
        g1 = ObstacleGrid.from_axes(ax1)
        g2 = ObstacleGrid.from_axes(ax2)
        assert g1.occupancy.shape == (72, 96) and g2.occupancy.shape == (72, 96)


def test_smart_annotate_avoids_crossing_existing_leaders():
    from figurista.spatial import _segments_intersect, smart_annotate

    nat = load_profile("nature")
    with figure(nat, "single", 70, look="journal") as fig:
        ax = fig.add_subplot()
        ax.scatter([5.35, 5.42], [2.70, 2.45], s=18, color="#5c0d43")
        ax.set_xlim(1.0, 6.2)
        ax.set_ylim(1.3, 6.0)
        a1 = smart_annotate(ax, (5.35, 2.70), "ID 4244", fontsize=6.0, bounds_data=(1.1, 6.0, 1.4, 5.8))
        a2 = smart_annotate(ax, (5.42, 2.45), "ID 4354", fontsize=6.0, bounds_data=(1.1, 6.0, 1.4, 5.8))
        fig.canvas.draw()
        p1a = tuple(float(v) for v in ax.transData.transform(a1.xy))
        p1b = tuple(float(v) for v in ax.transData.transform(a1.xyann))
        p2a = tuple(float(v) for v in ax.transData.transform(a2.xy))
        p2b = tuple(float(v) for v in ax.transData.transform(a2.xyann))
        assert not _segments_intersect(p1a, p1b, p2a, p2b), "Neighboring annotation leaders must not cross"


def test_auto_headroom_preserves_inverted_and_expands_log_axes():
    from figurista.spatial import auto_headroom

    nat = load_profile("nature")
    with figure(nat, "single", 70, look="journal") as fig:
        ax_inv = fig.add_subplot(1, 2, 1)
        ax_inv.plot([0, 1, 2], [2.0, 5.0, 8.0])
        ax_inv.set_ylim(10.0, 0.0)
        lo_i, hi_i = auto_headroom(ax_inv, brackets=1, top_note=True)
        assert lo_i == pytest.approx(10.0) and hi_i < 0.0, f"Inverted y corrupted: {(lo_i, hi_i)}"

        ax_log = fig.add_subplot(1, 2, 2)
        ax_log.plot([0, 1, 2], [1.0, 100.0, 1000.0])
        ax_log.set_yscale("log")
        ax_log.set_ylim(1.0, 1000.0)
        lo_l, hi_l = auto_headroom(ax_log, brackets=1, top_note=True)
        assert lo_l == pytest.approx(1.0) and hi_l >= 10.0 ** (3.0 + 3.0 * 0.20)
