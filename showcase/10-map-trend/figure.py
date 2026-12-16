from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from figurista.craft import callout_label, direct_labels, editorial_header, range_frame, source_footer
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure, format_report
from figurista.profiles import load_profile
from figurista.style import INK_PRIMARY, figure, panel_label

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

    with figure(prof, "double", 86, look="editorial", mode="editorial") as fig:
        gs = fig.add_gridspec(1, 2, width_ratios=[1.55, 1.0], wspace=0.07)
        ax1 = fig.add_subplot(gs[0])
        ax2 = fig.add_subplot(gs[1], sharey=ax1)

        ax1.set_ylim(35, 86)
        ax1.set_xlim(1950, 2027)
        entries = []
        line_styles = {"Africa": "-", "Asia": "-", "Americas": "-.", "Europe": "--", "Oceania": ":"}
        markers = {"Africa": "s", "Asia": "o", "Americas": "v", "Europe": "^", "Oceania": "D"}
        for idx, c in enumerate(conts):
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
                markevery=3,
                markersize=3.2 if is_hi else 2.6,
                markerfacecolor=ink.fill,
                markeredgecolor="white",
                markeredgewidth=0.45,
                zorder=4 if is_hi else 3,
            )
            y_end = float(sub["lifeExp"].iloc[-1])
            ax1.scatter([2007], [y_end], color=ink.fill, edgecolor="white", marker=markers[c], lw=0.6, s=22, zorder=5)
            entries.append((y_end, f"{c} {y_end:.1f}", ink.stroke))

        direct_labels(ax1, 2007.2, entries, min_sep=3.8, x_pad_frac=0.03, fontsize=6.5, fontweight="bold", colored_text=True)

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
        callout_label(
            ax1,
            1997,
            float(reg.loc[(reg["continent"] == "Africa") & (reg["year"] == 1997), "lifeExp"].iloc[0]),
            "1990s plateau",
            0,
            -14,
            color=col_map["Africa"].stroke,
            fontsize=6.2,
        )

        ax1.set_xticks([1952, 1967, 1982, 1997, 2007])
        ax1.set_xlabel("Year")
        ax1.set_ylabel("Life expectancy (years)")
        range_frame(ax1, (1952.0, 2007.0), (40.0, 85.0))
        panel_label(ax1, 0, prof, x_pt=-22.0, y_pt=3.0)

        # Panel b: aligned vertical min-max + IQR + median strip beside 2007!
        medians = latest.groupby("continent")["lifeExp"].agg(["median", "min", "max"]).loc[conts].sort_values("median")
        rng = np.random.default_rng(7)
        for pos, (c, r) in enumerate(medians.iterrows()):
            ink = col_map[c]
            vals = latest.loc[latest["continent"] == c, "lifeExp"].to_numpy()
            q25, q75 = float(np.percentile(vals, 25)), float(np.percentile(vals, 75))
            ax2.scatter(pos + rng.uniform(-0.14, 0.14, size=len(vals)), vals, color=ink.fill, alpha=0.35, s=11, linewidths=0, zorder=2)
            ax2.plot([pos, pos], [float(r["min"]), float(r["max"])], color=ink.stroke, lw=1.0, zorder=3)
            ax2.plot([pos, pos], [q25, q75], color=ink.stroke, lw=3.2, solid_capstyle="round", zorder=4)
            ax2.scatter([pos], [float(r["median"])], color=ink.fill, edgecolor="white", lw=0.85, marker="D", s=26, zorder=6)

        ax2.set_xlim(-0.6, len(medians) - 0.4)
        ax2.set_xticks(range(len(medians)), medians.index, rotation=20, ha="right")
        ax2.set_xlabel("2007 country spread (IQR & median)")
        ax2.tick_params(labelleft=False)
        range_frame(ax2, (0.0, float(len(medians) - 1)), (40.0, 85.0))
        panel_label(ax2, 1, prof, x_pt=-8.0, y_pt=3.0)

        editorial_header(
            fig,
            "Asia closed most of the longevity gap while sub-Saharan Africa stalled in the 1990s",
            "Gapminder (CC BY 4.0) \u00b7 regional mean trends (1952\u20132007) paired with 2007 within-continent spread",
            accent=col_map["Asia"].stroke,
            top_rect=0.84,
        )
        source_footer(fig, "Source: Gapminder population-unweighted country summaries; diamonds mark 2007 regional medians.")

        extra = check_figure(fig, prof)
        [pdf, _] = export(fig, out_dir / "after", prof, ["pdf", "png"])

    rep = check(pdf, prof, width="double", colors=[i.fill for i in inks], extra_findings=extra)
    (out_dir / "report.txt").write_text(format_report(rep, pdf.name, "neutral", "double") + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
