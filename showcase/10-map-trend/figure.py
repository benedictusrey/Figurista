from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from figurista.craft import (
    align_panel_labels,
    callout_label,
    direct_labels,
    editorial_header,
    place_callouts,
    range_frame,
    regime_band,
    source_footer,
)
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure, format_report
from figurista.profiles import load_profile
from figurista.style import Z_CI, Z_DATA, Z_LABEL, Z_SUMMARY, figure

HERE = Path(__file__).resolve().parent


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(HERE / "data" / "gapminder_indicators.csv")
    reg = df.groupby(["continent", "year"])["lifeExp"].mean().reset_index()
    latest = df[df["year"] == 2007].copy()

    fig_b, ax_b = plt.subplots(figsize=(5.5, 4), layout="constrained")
    for c in sorted(reg["continent"].unique()):
        sub = reg[reg["continent"] == c]
        ax_b.plot(sub["year"], sub["lifeExp"], label=c)
    ax_b.legend()
    ax_b.set_title("Life expectancy by continent")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("neutral")
    conts = ["Africa", "Asia", "Americas", "Europe", "Oceania"]
    inks = pick(len(conts), "editorial")
    col_map = dict(zip(conts, inks))
    line_styles = {"Africa": "-", "Asia": "-", "Americas": "-.", "Europe": "--", "Oceania": ":"}
    markers = {"Africa": "s", "Asia": "o", "Americas": "v", "Europe": "^", "Oceania": "D"}

    with figure(prof, "double", 88, look="editorial", mode="editorial") as fig:
        gs = fig.add_gridspec(1, 2, width_ratios=[1.52, 1.04], wspace=0.05)
        ax1 = fig.add_subplot(gs[0])
        ax2 = fig.add_subplot(gs[1], sharey=ax1)

        ax1.set_ylim(35, 86)
        ax1.set_xlim(1950, 2029)
        regime_band(ax1, 1990, 2000, label="1990s plateau", color=col_map["Africa"].stroke, alpha=0.055, text_color=col_map["Africa"].stroke, fontsize=6.0, y_frac=0.31)

        entries = []
        for c in conts:
            sub = reg[reg["continent"] == c]
            ink = col_map[c]
            is_hi = c in {"Asia", "Africa"}
            ax1.plot(
                sub["year"],
                sub["lifeExp"],
                color=ink.stroke,
                linestyle=line_styles[c],
                linewidth=1.95 if is_hi else 1.25,
                alpha=0.95 if is_hi else 0.80,
                marker=markers[c],
                markevery=[0, 3, 6, 9],
                markersize=3.2 if is_hi else 2.6,
                markerfacecolor=ink.fill,
                markeredgecolor="white",
                markeredgewidth=0.45,
                zorder=Z_DATA + (0.5 if is_hi else 0.0),
            )
            y_end = float(sub["lifeExp"].iloc[-1])
            ax1.scatter([2007], [y_end], color=ink.fill, edgecolor="white", marker=markers[c], lw=0.6, s=24, zorder=Z_SUMMARY)
            entries.append((y_end, f"{c} {y_end:.1f}", ink.stroke))

        direct_labels(ax1, 2007.4, entries, min_sep=4.0, x_pad_frac=0.028, fontsize=6.3, fontweight="bold", colored_text=True, markers=None, auto_xlim=True)

        asia_1952 = float(reg.loc[(reg["continent"] == "Asia") & (reg["year"] == 1952), "lifeExp"].iloc[0])
        asia_2007 = float(reg.loc[(reg["continent"] == "Asia") & (reg["year"] == 2007), "lifeExp"].iloc[0])
        callout_label(
            ax1,
            1982,
            float(reg.loc[(reg["continent"] == "Asia") & (reg["year"] == 1982), "lifeExp"].iloc[0]),
            f"Asia +{asia_2007 - asia_1952:.0f} yr surge",
            10,
            -13,
            color=col_map["Asia"].stroke,
            fontsize=6.2,
            fontweight="bold",
        )

        ax1.set_xticks([1950, 1960, 1970, 1980, 1990, 2000, 2010])
        ax1.set_yticks([40, 50, 60, 70, 80])
        ax1.set_title("Regional mean (1952\u20132007)", fontsize=7.0, fontweight="bold", loc="left", pad=4)
        ax1.set_xlabel("Year")
        ax1.set_ylabel("Life expectancy (years)")
        range_frame(ax1, (1950.0, 2010.0), (40.0, 85.0))

        # Panel b: aligned 2007 country spread + unjittered outlier targets + updated Eswatini name
        medians = latest.groupby("continent")["lifeExp"].agg(["median", "min", "max", "count"]).loc[conts].sort_values("median")
        rng = np.random.default_rng(7)
        outlier_targets = {"Japan", "Afghanistan", "Swaziland"}
        cont_to_pos = {c: pos for pos, c in enumerate(medians.index)}
        for pos, (c, r) in enumerate(medians.iterrows()):
            ink = col_map[c]
            sub_c = latest[latest["continent"] == c]
            vals = sub_c["lifeExp"].to_numpy()
            q25, q75 = float(np.percentile(vals, 25)), float(np.percentile(vals, 75))
            jit = np.array([0.0 if cntry in outlier_targets else float(rng.uniform(-0.14, 0.14)) for cntry in sub_c["country"]])
            ax2.scatter(pos + jit, vals, color=ink.fill, alpha=0.35, s=11, linewidths=0, zorder=Z_CI)
            ax2.plot([pos, pos], [float(r["min"]), float(r["max"])], color=ink.stroke, lw=1.0, zorder=Z_DATA)
            ax2.plot([pos, pos], [q25, q75], color=ink.stroke, lw=3.2, solid_capstyle="round", zorder=Z_DATA + 0.5)
            ax2.scatter([pos], [float(r["median"])], color=ink.fill, edgecolor="white", lw=0.85, marker="D", s=26, zorder=Z_SUMMARY)

        outlier_items = []
        for cname, disp_name in [("Japan", "Japan"), ("Afghanistan", "Afghanistan"), ("Swaziland", "Eswatini")]:
            hit = latest[latest["country"] == cname]
            if len(hit):
                row_h = hit.iloc[0]
                cx = float(cont_to_pos[row_h["continent"]])
                cy = float(row_h["lifeExp"])
                outlier_items.append((cx, cy, f"{disp_name} ({cy:.1f})", col_map[row_h["continent"]].stroke))
        place_callouts(ax2, outlier_items, fontsize=6.0, radius_pt=16.0)

        ax2.set_xlim(-0.6, len(medians) - 0.35)
        ax2.set_xticks(range(len(medians)), [f"{c}\n(n = {int(medians.loc[c, 'count'])})" for c in medians.index], rotation=0, ha="center", fontsize=6.2)
        ax2.set_title("2007 median & IQR", fontsize=7.0, fontweight="bold", loc="left", pad=4)
        ax2.set_xlabel("Country distribution")
        ax2.spines["left"].set_visible(False)
        ax2.tick_params(axis="y", left=False, labelleft=False)
        range_frame(ax2, (0.0, float(len(medians) - 1)), None)

        editorial_header(
            fig,
            "Asia closed most of the longevity gap while Africa stalled in the 1990s",
            "Gapminder (CC BY 4.0) \u00b7 regional mean trends (1952\u20132007) paired with 2007 country spread",
            accent=col_map["Asia"].stroke,
            top_rect=0.82,
        )
        source_footer(fig, "Source: Gapminder country summaries; diamonds mark 2007 medians, bars show min\u2013max and IQR.")
        align_panel_labels(fig, [ax1, ax2], prof, left_edge_fig=0.03)

        extra = check_figure(fig, prof)
        [pdf, _] = export(fig, out_dir / "after", prof, ["pdf", "png"])

    rep = check(pdf, prof, width="double", colors=[i.fill for i in inks], extra_findings=extra)
    (out_dir / "report.txt").write_text(format_report(rep, pdf.name, "neutral", "double") + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
