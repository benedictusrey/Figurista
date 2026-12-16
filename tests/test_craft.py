from __future__ import annotations

import numpy as np
from PIL import Image

from figurista.craft import (
    callout_label,
    contact_sheet,
    direct_labels,
    editorial_header,
    flow_arrow,
    flow_box,
    inline_top_unit,
    raincloud,
    range_frame,
    regime_band,
    sig_bracket,
    source_footer,
    typo,
)
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check_figure
from figurista.profiles import load_profile
from figurista.style import figure


def test_typo_replaces_ascii_leaks():
    assert typo("134 um2 -> -log10(FDR) 24 x 10") == "134 \u00b5m\u00b2 \u2192 \u2212log\u2081\u2080(FDR) 24 \u00d7 10"
    assert typo("Log10(GDP) (um)") == "log\u2081\u2080(GDP) (\u00b5m)"


def test_raincloud_draws_kde_points_and_passes_check_figure():
    prof = load_profile("nature")
    inks = pick(3, "colorful")
    rng = np.random.default_rng(7)
    groups = [rng.normal(3500 + 400 * i, 250, size=30) for i in range(3)]
    with figure(prof, "single", 70, look="colorful") as fig:
        ax = fig.add_subplot()
        raincloud(ax, groups, [0, 1, 2], inks)
        ax.set_xticks([0, 1, 2], ["Adelie", "Chinstrap", "Gentoo"])
        ax.set_ylabel("Body mass (g)")
        findings = {f.id: f for f in check_figure(fig, prof)}
        assert findings["layout.collision"].level == "ok"
        assert findings["text.ascii_leak"].level == "ok"


def test_direct_labels_separates_identical_y_values_without_collision():
    prof = load_profile("neutral")
    inks = pick(3, "editorial")
    with figure(prof, "single", 65, look="editorial") as fig:
        ax = fig.add_subplot()
        x = np.linspace(0, 10, 20)
        entries = []
        for idx, name in enumerate(["Series A", "Series B", "Series C"]):
            y = 0.2 * idx + (0.50 - 0.2 * idx) * (x / 10.0)
            ax.plot(x, y, color=inks[idx].stroke)
            entries.append((float(y[-1]), f"{name} (50%)", inks[idx].stroke))
        ax.set_xlim(0, 14.5)
        ax.set_ylim(-0.1, 1.0)
        direct_labels(ax, 10.0, entries, min_sep=0.14, colored_text=False)
        findings = {f.id: f for f in check_figure(fig, prof)}
        assert findings["layout.collision"].level == "ok", findings["layout.collision"]


def test_flow_box_returns_exact_outer_bounds_and_arrows_zero_overlap():
    prof = load_profile("plos")
    with figure(prof, "double", 80, look="journal") as fig:
        ax = fig.add_subplot()
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 5)
        ax.axis("off")
        b1 = flow_box(ax, 2.5, 2.5, 3.0, 1.6, "Step 1", "1,850 records")
        b2 = flow_box(ax, 7.5, 2.5, 3.0, 1.6, "Step 2", "240 included", accent="#5c0d43")
        assert abs((b1[2] - b1[0]) - 3.0) < 1e-6
        assert abs((b1[3] - b1[1]) - 1.6) < 1e-6
        flow_arrow(ax, (b1[2], 2.5), (b2[0], 2.5))
        findings = {f.id: f for f in check_figure(fig, prof)}
        assert findings["layout.collision"].level == "ok"


def test_range_frame_inline_unit_regime_band_and_editorial_header():
    prof = load_profile("neutral")
    with figure(prof, "single", 72, look="editorial", mode="editorial") as fig:
        ax = fig.add_subplot()
        x = np.arange(-3, 4)
        y = np.array([0.0, 0.1, -0.05, 0.2, 0.5, 0.7, 0.9])
        ax.plot(x, y)
        regime_band(ax, -0.5, 3.2, label="Post-reform")
        callout_label(ax, 3.0, 0.9, "+0.90", dx_pt=-14, dy_pt=6)
        sig_bracket(ax, 1.0, 3.0, 1.02, "P = 0.002")
        ax.set_yticks([0.0, 0.5, 1.0])
        fig.canvas.draw()
        inline_top_unit(ax, "pp")
        range_frame(ax, (-3.0, 3.0), (-0.2, 1.0))
        editorial_header(fig, "Event study estimate", "Simulated panel · unit-clustered 95% CI")
        source_footer(fig, "Source: Simulated benchmark")
        findings = {f.id: f for f in check_figure(fig, prof)}
        assert findings["text.ascii_leak"].level == "ok"


def test_contact_sheet_writes_3x_width_rgb_strip(tmp_path):
    prof = load_profile("neutral")
    with figure(prof, "single", 50, look="editorial") as fig:
        fig.add_subplot().plot([0, 1], [0, 1], color="#133c55")
        [png] = export(fig, tmp_path / "src", prof, ["png"])
    sheet = contact_sheet(png, tmp_path / "sheet.png")
    assert sheet.exists()
    with Image.open(png) as orig, Image.open(sheet) as sh:
        assert sh.mode == "RGB"
        assert sh.width == orig.width * 3
        assert sh.height >= orig.height
