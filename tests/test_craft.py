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
from figurista.preflight import check, check_figure
from figurista.profiles import load_profile
from figurista.style import figure


def test_typo_replaces_ascii_leaks(tmp_path):
    assert typo("134 um2 -> -log10(FDR) 24 x 10") == r"134 µm² → $-\mathrm{log}_{10}$(FDR) 24 × 10"
    assert typo("Log10(GDP) (um)") == r"$\mathrm{log}_{10}$(GDP) (µm)"

    prof = load_profile("nature")
    with figure(prof, "single", 60, look="journal") as fig:
        ax = fig.add_subplot()
        ax.plot([0, 1], [0, 1])
        ax.set_ylabel(typo("-log10(FDR) -> 134 um2"), fontsize=7.0)
        extra = check_figure(fig, prof)
        [pdf] = export(fig, tmp_path / "typo_ok", prof, ["pdf"])
    rep = {f.id: f for f in check(pdf, prof, "single", extra_findings=extra).findings}
    assert rep["glyph.missing"].level == "ok"
    assert rep["text.ascii_leak"].level == "ok"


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
    with figure(prof, "single", 86, look="editorial", mode="editorial") as fig:
        ax = fig.add_subplot()
        x = np.arange(-3, 4)
        y = np.array([0.0, 0.1, -0.05, 0.2, 0.5, 0.7, 0.9])
        ax.plot(x, y)
        ax.set_ylim(-0.2, 1.25)
        regime_band(ax, -0.5, 3.2, label="Post-reform", y_frac=0.98)
        callout_label(ax, 3.0, 0.9, "+0.90", dx_pt=-22, dy_pt=-8)
        sig_bracket(ax, 0.0, 2.0, 1.02, "P = 0.002")
        ax.set_yticks([0.0, 0.5, 1.0])
        fig.canvas.draw()
        inline_top_unit(ax, "pp")
        assert ax.get_yticklabels()[-1].get_text().endswith(" pp")
        range_frame(ax, (-3.0, 3.0), (-0.2, 1.0))
        assert ax.spines["bottom"].get_bounds() == (-3.0, 3.0)
        assert ax.spines["left"].get_bounds() == (-0.2, 1.0)
        source_footer(fig, "Source: Simulated benchmark")
        editorial_header(fig, "Event study estimate", "Simulated panel · unit-clustered 95% CI")
        le = fig.get_layout_engine()
        assert le._params["rect"][1] >= 0.055
        findings = {f.id: f for f in check_figure(fig, prof)}
        assert findings["layout.collision"].level == "ok", findings["layout.collision"]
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


def test_raincloud_onesided_swarm_clipped_kde_and_constant_group():
    prof = load_profile("nature")
    inks = pick(2, "journal")
    groups = [np.array([10.0, 10.01, 10.02, 10.03, 10.04, 10.05, 10.8, 11.4]), np.array([15.0, 15.0, 15.0, 15.0])]
    with figure(prof, "single", 65, look="journal") as fig:
        ax = fig.add_subplot()
        lo, hi = raincloud(ax, groups, [0, 1], inks)
        assert abs(lo - 10.0) < 1e-6 and abs(hi - 15.0) < 1e-6
        # Group 0 swarm points sit left of pos=0 with >= 6 distinct x coordinates (no symmetric twin folding)
        swarm_col = [c for c in ax.collections if len(c.get_offsets()) == 8][0]
        xs = swarm_col.get_offsets()[:, 0]
        assert np.all(xs < 0.0)
        assert len(np.unique(np.round(xs, 6))) >= 6
        # KDE tail clipped strictly inside [min_obs, max_obs]
        kde_line = [ln for ln in ax.lines if len(ln.get_ydata()) > 20][0]
        assert kde_line.get_ydata().min() >= 10.0 - 1e-6 and kde_line.get_ydata().max() <= 11.4 + 1e-6


def test_short_editorial_header_range_frame_inline_unit_zero_and_ref_line():
    from figurista.craft import ref_line

    prof = load_profile("neutral")
    with figure(prof, "single", 50, look="editorial", mode="editorial") as fig:
        ax = fig.add_subplot()
        ax.plot([-5, 0, 5], [-0.2, 0.0, 0.8])
        ax.set_yticks([-0.2, -0.0, 0.4, 0.8])
        ax.invert_yaxis()
        fig.canvas.draw()
        inline_top_unit(ax, "pp")
        lbl_texts = [t.get_text() for t in ax.get_yticklabels()]
        assert "−0" not in lbl_texts and "−0.0" not in lbl_texts
        assert lbl_texts[0].endswith(" pp") and not lbl_texts[-1].endswith(" pp")
        ax.set_xticks([-5, 0, 5, 7])
        range_frame(ax, (-5.0, 5.0), (-0.2, 0.8), clip_ticks=True)
        assert max(ax.get_xticks()) <= 5.0
        ref_line(ax, 0.0, axis="y")
        editorial_header(fig, "Line one of headline\nLine two continues", "Subtitle deck below", top_rect=None)
        source_footer(fig, "Source: Simulated benchmark")
        fmap = {f.id: f for f in check_figure(fig, prof)}
        assert fmap["layout.collision"].level == "ok", fmap["layout.collision"]
        assert fmap["layout.detached_ticks"].level == "ok", fmap["layout.detached_ticks"]


def test_halo_text_place_callouts_align_panels_and_aligned_table():
    from figurista.craft import align_panel_labels, aligned_table, halo_text, place_callouts

    prof = load_profile("science")
    inks = pick(3, "journal")
    with figure(prof, "double", 88, look="journal") as fig:
        gs = fig.add_gridspec(2, 2, height_ratios=[3.0, 1.0], hspace=0.25, wspace=0.22)
        ax1 = fig.add_subplot(gs[0, 0])
        ax2 = fig.add_subplot(gs[0, 1])
        ax_tbl = fig.add_subplot(gs[1, :])

        rng = np.random.default_rng(3)
        x = rng.uniform(1, 8, size=25)
        y = rng.uniform(1, 8, size=25)
        ax1.scatter(x, y, color=inks[0].fill, s=16)
        ax1.fill_between([1.0, 2.0], [1.0, 1.0], [1.5, 1.5], color=inks[0].fill, alpha=0.1)
        ax1.axvline(4.0, color="#94a3b8", lw=0.6)
        placed = place_callouts(
            ax1,
            [
                (float(x[0]), float(y[0]), "Hit Alpha", inks[0].stroke),
                (float(x[1]), float(y[1]), "Hit Beta", inks[1].stroke),
            ],
        )
        assert len(placed) == 2

        t = halo_text(ax2, 0.35, 18.0, "Annotated focus", bg="#faf7f2")
        assert len(t.get_path_effects()) >= 1
        ax2.plot([0, 1], [1.0, 100.0], color=inks[2].stroke)
        ax2.set_yscale("log")
        ax2.set_xticks([0.0, 0.5, 1.0])
        placed_dl = direct_labels(ax2, 1.0, [(10.0, "Log A", inks[2].stroke), (12.0, "Log B", inks[1].stroke)], min_sep=0.35, auto_xlim=True, markers=["^", "o"])
        assert abs(np.log10(placed_dl[1][0]) - np.log10(placed_dl[0][0])) >= 0.34
        assert ax2.get_xlim()[1] > 1.05

        align_panel_labels(fig, [ax1, ax2], prof)
        aligned_table(
            ax_tbl,
            headers=["Arm", "Beta", "CI"],
            rows=[["Control", "0.00", "Ref."], ["Drug A", "+6.28", "(4.9, 7.7)"]],
            col_x=[0.02, 0.58, 0.98],
            col_ha=["left", "right", "right"],
        )
        panel_lbls = [tx.get_text() for tx in fig.texts if getattr(tx, "_figurista_panel_label", False)]
        assert panel_lbls == ["A", "B"]
        tbl_texts = [tx.get_text() for tx in ax_tbl.texts]
        assert {"Arm", "Control", "+6.28", "(4.9, 7.7)"} <= set(tbl_texts)
        fmap = {f.id: f for f in check_figure(fig, prof)}
        assert fmap["layout.collision"].level == "ok", fmap["layout.collision"]
        assert fmap["layout.alignment"].level == "ok", fmap["layout.alignment"]


def test_wrap_labels_attach_colorbar_aligned_table_sharing_plos_defaults_and_craft_guards(tmp_path):
    from PIL import Image
    import pytest
    from figurista.craft import (
        align_panel_labels,
        aligned_table,
        attach_colorbar,
        flow_box,
        place_callouts,
        set_wrapped_yticks,
        wrap_axis_labels,
    )

    assert typo("10 x 20 x 30") == "10 \u00d7 20 \u00d7 30"
    assert typo("-log10 FDR") == r"$-\mathrm{log}_{10}$ FDR"

    wrapped = wrap_axis_labels(["Log GDP/cap (base 10, +1 SD)", "Australia (n = 1,874)"])
    assert wrapped[0] == "Log GDP/cap\n(base 10, +1 SD)"
    assert wrapped[1] == "Australia\n(n = 1,874)"

    # PLOS default craft fonts (>= 8pt) must pass check_figure without manual fontsize
    plos = load_profile("plos")
    with figure(plos, "single", 70, look="journal") as fig_p:
        ax_p = fig_p.add_subplot()
        ax_p.set_xlim(0, 100)
        ax_p.set_ylim(0, 60)
        ax_p.axis("off")
        flow_box(ax_p, 50, 30, 50, 18, "Screened", "n = 1,850", accent="#5c0d43")
        bars = [p for p in ax_p.patches if p.get_width() > 0]
        assert max(p.get_width() for p in bars if p.get_width() < 10) >= 1.0
        fmap_p = {f.id: f for f in check_figure(fig_p, plos)}
        assert fmap_p["figure.text_min"].level == "ok", fmap_p["figure.text_min"]

    # Shared-y aligned_table must NOT reset main axis ylim, 6 rows must not clip, attach_colorbar must be snug
    nat = load_profile("nature")
    with figure(nat, "double", 80, look="journal") as fig:
        gs = fig.add_gridspec(1, 3, width_ratios=[1.2, 1.4, 0.7], wspace=0.06)
        ax_img = fig.add_subplot(gs[0])
        ax_main = fig.add_subplot(gs[1])
        ax_tbl = fig.add_subplot(gs[2], sharey=ax_main)

        im = ax_img.imshow(np.arange(100).reshape(10, 10), cmap="viridis")
        ax_img.axis("off")
        cb, cax = attach_colorbar(ax_img, im, label="Phase (8-bit)")
        fig.canvas.draw()
        gap = cax.get_position().x0 - ax_img.get_position().x1
        assert 0.0 <= gap <= 0.08 * ax_img.get_position().width

        ax_main.plot([0, 1], [10.0, 90.0])
        ax_main.set_ylim(-5.0, 105.0)
        set_wrapped_yticks(ax_main, [20.0, 80.0], ["Australia (n = 1,874)", "Log GDP/cap (base 10, +1 SD)"], secondary_muted=True, primary_bold_idx={1})
        aligned_table(
            ax_tbl,
            headers=["Beta", "CI"],
            rows=[["+1.0", "(0.5, 1.5)"] for _ in range(6)],
            col_x=[0.3, 0.95],
            col_ha=["right", "right"],
        )
        assert ax_main.get_ylim() == (-5.0, 105.0)
        fmap = {f.id: f for f in check_figure(fig, nat)}
        assert fmap["layout.collision"].level == "ok", fmap["layout.collision"]

        align_panel_labels(fig, [ax_img, ax_main], nat)
        p_lbls = [tx for tx in fig.texts if getattr(tx, "_figurista_panel_label", False)]
        assert p_lbls[1].get_position()[0] >= ax_img.get_position().x1

    # Direct labels pixel auto_xlim + range_frame shared preservation + raincloud arg check
    with figure(nat, "single", 60, look="journal") as fig_r:
        gs = fig_r.add_gridspec(1, 2, wspace=0.08)
        a1 = fig_r.add_subplot(gs[0])
        a2 = fig_r.add_subplot(gs[1], sharey=a1)
        a1.plot([0, 1], [0.0, 100.0])
        a1.set_yticks([0, 25, 50, 75, 100])
        a2.plot([0, 1], [45.0, 55.0])
        a2.spines["left"].set_visible(False)
        range_frame(a2, (0.0, 1.0), (45.0, 55.0))
        assert len(a1.get_yticks()) >= 5

        a1.plot([0, 1], [10.0, 50.0])
        a1.set_xlim(0.0, 1.0)
        direct_labels(a1, 1.0, [(50.0, "Very Long Treatment Arm Alpha (n = 300)", "#181c24")], auto_xlim=True)
        fig_r.canvas.draw()
        rend = fig_r.canvas.get_renderer()
        fig_bb = fig_r.get_window_extent(rend)
        assert max(t.get_window_extent(rend).x1 for t in a1.texts) <= fig_bb.x1 + 1.0

        with pytest.raises(ValueError, match="summary"):
            raincloud(a2, [[1.0, 2.0, 3.0]], [0], pick(1, "journal"), summary="median")

    # Contact sheet preserves white background for RGBA input
    rgba = Image.new("RGBA", (80, 60), (255, 255, 255, 0))
    rgba_p = tmp_path / "trans.png"
    rgba.save(rgba_p)
    cs = contact_sheet(rgba_p, tmp_path / "sheet.png")
    with Image.open(cs) as im_cs:
        assert im_cs.getpixel((5, im_cs.height - 5)) == (255, 255, 255)

    # Multiline aligned_table headers must sit strictly above the header rule, and rows strictly below it
    els = load_profile("elsevier")
    with figure(els, "double", 66, look="journal") as fig_ml:
        fig_ml.set_layout_engine(None)
        ax_ml = fig_ml.add_axes([0.04, 0.30, 0.24, 0.32])
        aligned_table(
            ax_ml,
            headers=["Species (n)", "Flipper\n(mm)", "Mass\n(kg)"],
            rows=[["Adelie (146)", "190", "3.70"], ["Gentoo (119)", "217", "5.09"]],
            col_x=[0.02, 0.66, 0.98],
            col_ha=["left", "right", "right"],
            y_top=0.95,
            row_h=0.19,
            fontsize=6.0,
        )
        fig_ml.canvas.draw()
        rend_ml = fig_ml.canvas.get_renderer()
        rule_ln = ax_ml.lines[0]
        rule_y_px = float(ax_ml.transAxes.transform((0.5, float(rule_ln.get_ydata()[0])))[1])
        hdr_bbs = [tx.get_window_extent(rend_ml) for tx in ax_ml.texts if "\n" in tx.get_text() or "Species" in tx.get_text()]
        row0_bbs = [tx.get_window_extent(rend_ml) for tx in ax_ml.texts if "Adelie" in tx.get_text() or tx.get_text() == "190"]
        assert min(bb.y0 for bb in hdr_bbs) > rule_y_px
        assert max(bb.y1 for bb in row0_bbs) < rule_y_px

    # PLOS/APSR default font floors + align_panel_labels wrapped-ytick clearance + shared-x range_frame preservation
    with figure(plos, "single", 70, look="journal") as fig_pf:
        ax_pf = fig_pf.add_subplot()
        ax_pf.plot([0.0, 1.0, 2.0, 3.0], [10.0, 25.0, 18.0, 30.0])
        callout_label(ax_pf, 1.0, 25.0, "Peak", 8, 8)
        place_callouts(ax_pf, [(2.0, 18.0, "Dip")])
        regime_band(ax_pf, 1.5, 2.5, label="Regime")
        sig_bracket(ax_pf, 0.0, 3.0, 32.0, "+20")
        source_footer(fig_pf, "Source: Test footer")
        fpf = {f.id: f for f in check_figure(fig_pf, plos)}
        assert fpf["figure.text_min"].level == "ok", fpf["figure.text_min"]

    with figure(nat, "double", 70, look="journal") as fig_shared:
        gs_s = fig_shared.add_gridspec(2, 2, wspace=0.25, hspace=0.25)
        ax_tl = fig_shared.add_subplot(gs_s[0, 0])
        ax_tr = fig_shared.add_subplot(gs_s[0, 1])
        ax_bl = fig_shared.add_subplot(gs_s[1, 0], sharex=ax_tl)
        ax_tl.plot([0, 2, 4], [1, 2, 3])
        ax_bl.plot([0, 4], [1, 3])
        ax_tl.set_xticks([0, 2, 4])
        ax_bl.tick_params(labelbottom=False)
        range_frame(ax_bl, (0.0, 4.0), None)
        assert [round(float(v), 2) for v in ax_tl.get_xticks()] == [0.0, 2.0, 4.0]
        ax_tr.plot([0, 1], [1, 2])
        wrapped_tx = set_wrapped_yticks(ax_tr, [1.5], ["Australia Longitudinal Cohort (n = 1,874)"], secondary_muted=True)
        lbls = align_panel_labels(fig_shared, [ax_tl, ax_tr], nat)
        fig_shared.canvas.draw()
        rend_s = fig_shared.canvas.get_renderer()
        w_left = min(t.get_window_extent(rend_s).x0 for t in wrapped_tx)
        assert lbls[1].get_window_extent(rend_s).x1 < w_left
