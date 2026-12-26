from __future__ import annotations

import pytest

from figurista.craft import aligned_table
from figurista.preflight import check_figure
from figurista.profiles import load_profile
from figurista.style import figure


def test_smart_typo_unicode_math_and_preserves_mathtext_and_sci_notation():
    from figurista.typography import smart_typo

    assert smart_typo("10 x 20 x 30 um2 (+/- 0.5 degC)") == "10 \u00d7 20 \u00d7 30 \u00b5m\u00b2 (\u00b1 0.5 \u00b0C)"
    assert smart_typo("A -> B <-> C (p <= 0.05, n >= 10, x != 0)") == "A \u2192 B \u2194 C (p \u2264 0.05, n \u2265 10, x \u2260 0)"
    assert smart_typo("-log10(FDR) vs log2 FC, R^2 = 0.84") == r"$-\mathrm{log}_{10}$(FDR) vs $\mathrm{log}_2$ FC, R" + "\u00b2 = 0.84"
    assert smart_typo("-log2(x)") == r"$-\mathrm{log}_2$(x)"
    # Unary minus on numeric values becomes true Unicode minus, without mangling scientific notation or $...$ math
    assert smart_typo("Delta = -1.5, ref: -12, range -5 to +5, P < 1e-4") == "Delta = \u22121.5, ref: \u221212, range \u22125 to +5, P < 1e-4"
    preserved = r"$-\mathrm{log}_{10}(\mathrm{FDR})$ with -3.2 shift"
    assert smart_typo(preserved) == r"$-\mathrm{log}_{10}(\mathrm{FDR})$ with " + "\u22123.2 shift"


def test_balance_headline_avoids_widows_and_balances_lines():
    from figurista.typography import balance_headline

    s = "Majorities in three of four countries say poverty spending is too little"
    out = balance_headline(s, max_chars=42, max_lines=2)
    lines = out.splitlines()
    assert len(lines) == 2
    assert len(lines[1].split()) >= 3
    assert abs(len(lines[0]) - len(lines[1])) <= 12
    # Short headline stays on a single line
    assert balance_headline("Short clear title", max_chars=40) == "Short clear title"
    # Multi-line cap respected cleanly
    long_txt = "Global mean surface temperature rose rapidly after 1980 across both hemispheres"
    out3 = balance_headline(long_txt, max_chars=30, max_lines=3)
    assert 2 <= len(out3.splitlines()) <= 3
    # When needed_lines > word count, still wraps up to len(words) lines cleanly
    three_long = "Electroencephalography Spectrophotometry Immunohistochemistry"
    wrapped_three = balance_headline(three_long, max_chars=18, max_lines=4)
    assert len(wrapped_three.splitlines()) == 3


def test_measure_text_px_and_ensure_mathtext_floor():
    from figurista.typography import ensure_mathtext_floor, measure_text_px

    pnas = load_profile("pnas")
    assert ensure_mathtext_floor(6.0, pnas, r"$-\mathrm{log}_{10}(\mathrm{FDR})$") >= pnas.text_pt[0] / 0.70 - 1e-6
    assert ensure_mathtext_floor(6.0, pnas, "Plain label") == 6.0

    # Must respect profile.text_pt[1] upper cap on nature (5-7 pt) and neutral (6-8 pt)
    nat = load_profile("nature")
    neu = load_profile("neutral")
    assert ensure_mathtext_floor(6.0, nat, r"$-\mathrm{log}_{10}(p)$") == pytest.approx(7.0)
    assert ensure_mathtext_floor(6.0, neu, r"$-\mathrm{log}_{10}(p)$") == pytest.approx(8.0)
    with figure(nat, "double", 70, look="journal") as fig:
        ax = fig.add_subplot()
        w_short, h_one = measure_text_px(ax, "Short", fontsize=7.0)
        w_long, h_two = measure_text_px(ax, "Longer academic label\nsecond line", fontsize=7.0)
        assert w_long > w_short > 5.0
        assert h_two > h_one * 1.4


def test_auto_table_layout_and_aligned_table_zero_collision():
    from figurista.typography import auto_table_layout

    els = load_profile("elsevier")
    with figure(els, "double", 66, look="journal") as fig:
        fig.set_layout_engine(None)
        ax = fig.add_axes([0.04, 0.25, 0.34, 0.45])
        headers = ["Species (n)", "Flipper\n(mm)", "Mass\n(kg)"]
        rows = [
            ["Adelie (146)", "190", "3.70"],
            ["Chinstrap (68)", "196", "3.73"],
            ["Gentoo (119)", "217", "5.09"],
        ]
        spec = auto_table_layout(ax, headers, rows, fontsize=6.0)
        assert spec["col_ha"] == ["left", "right", "right"]
        assert spec["col_x"][0] < spec["col_x"][1] < spec["col_x"][2]

        aligned_table(ax, headers=headers, rows=rows, auto_layout=True, fontsize=6.0)
        fig.canvas.draw()
        rend = fig.canvas.get_renderer()
        rule_y_px = float(ax.transAxes.transform((0.5, float(ax.lines[0].get_ydata()[0])))[1])
        hdr_bbs = [tx.get_window_extent(rend) for tx in ax.texts if "Species" in tx.get_text() or "\n" in tx.get_text()]
        row0_bbs = [tx.get_window_extent(rend) for tx in ax.texts if "Adelie" in tx.get_text() or tx.get_text() == "190"]
        assert min(bb.y0 for bb in hdr_bbs) > rule_y_px
        assert max(bb.y1 for bb in row0_bbs) < rule_y_px

        fmap = {f.id: f for f in check_figure(fig, els)}
        assert fmap["layout.collision"].level == "ok", fmap["layout.collision"]

    # Short compact axis + default string rcParams ('medium') must keep y_cur strictly below rule_y
    import matplotlib.pyplot as plt

    with plt.rc_context({"xtick.labelsize": "medium"}):
        fig_s = plt.figure(figsize=(3.0, 1.0))
        ax_s = fig_s.add_axes([0.05, 0.1, 0.9, 0.4])
        spec_s = auto_table_layout(ax_s, ["Col A", "Long\nHeader\nB"], [["x", "1.0"], ["y", "2.0"]])
        assert (spec_s["y_top"] - spec_s["header_drop"]) < spec_s["rule_y"]
        assert spec_s["row_h"] > 0
        plt.close(fig_s)
