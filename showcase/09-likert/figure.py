from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from figurista.craft import editorial_header, set_wrapped_yticks, source_footer
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure, format_report
from figurista.profiles import load_profile
from figurista.style import INK_MUTED, INK_PRIMARY, Z_BAND, Z_DATA, Z_LABEL, figure

HERE = Path(__file__).resolve().parent


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(HERE / "data" / "wvs_survey.csv")
    ct = pd.crosstab(df["country"], df["poverty"], normalize="index") * 100.0
    counts = df["country"].value_counts()
    countries = ct.sort_values("Too Little").index.tolist()

    fig_b, ax_b = plt.subplots(figsize=(6, 4), layout="constrained")
    ct.loc[countries, ["Too Little", "About Right", "Too Much"]].plot(kind="barh", stacked=True, ax=ax_b)
    ax_b.set_title("Views on poverty spending")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("neutral")
    inks = pick(3, "journal")
    col_tl = inks[0].fill
    col_ar = "#e1e5ec"
    col_tm = inks[2].fill

    with figure(prof, "double", 80, look="editorial", mode="editorial") as fig:
        ax = fig.add_subplot()
        yy = np.arange(len(countries))
        tl = ct.loc[countries, "Too Little"].to_numpy()
        ar = ct.loc[countries, "About Right"].to_numpy()
        tm = ct.loc[countries, "Too Much"].to_numpy()

        # Draw 0% reference centerline STRICTLY BEHIND bars (Z_BAND < Z_DATA) with generous header clearance
        ax.plot([0.0, 0.0], [-0.50, len(countries) - 0.50], color="#64748b", linewidth=0.85, linestyle=":", zorder=Z_BAND)

        ax.barh(yy, tl, left=-tl - 0.5 * ar, color=col_tl, edgecolor="white", linewidth=0.9, height=0.58, zorder=Z_DATA)
        ax.barh(yy, ar, left=-0.5 * ar, color=col_ar, edgecolor="white", linewidth=0.9, height=0.58, zorder=Z_DATA)
        ax.barh(yy, tm, left=0.5 * ar, color=col_tm, edgecolor="white", linewidth=0.9, height=0.58, zorder=Z_DATA)

        for i in range(len(countries)):
            ax.text(-0.5 * ar[i] - 0.5 * tl[i], i, f"{tl[i]:.0f}%", va="center", ha="center", color="white", fontsize=6.8, fontweight="bold", zorder=Z_LABEL)
            if ar[i] >= 8.0:
                ax.text(0.0, i, f"{ar[i]:.0f}%", va="center", ha="center", color=INK_PRIMARY, fontsize=6.5, fontweight="bold", zorder=Z_LABEL)
            tm_right = 0.5 * ar[i] + tm[i]
            if tm[i] >= 8.0:
                ax.text(0.5 * ar[i] + 0.5 * tm[i], i, f"{tm[i]:.0f}%", va="center", ha="center", color=INK_PRIMARY, fontsize=6.5, fontweight="bold", zorder=Z_LABEL)
            else:
                ax.text(tm_right + 1.8, i, f"{tm[i]:.0f}%", va="center", ha="left", color=inks[2].stroke, fontsize=6.5, fontweight="bold", zorder=Z_LABEL)

            net_pp = int(round(tl[i] - tm[i]))
            ax.text(60.0, i, f"+{net_pp} pp" if net_pp >= 0 else f"{net_pp} pp", va="center", ha="right", color=col_tl, fontsize=6.8, fontweight="bold", zorder=Z_LABEL)

        ax.set_xlim(-82.0, 62.0)
        ax.set_ylim(-0.6, len(countries) + 0.25)
        ax.spines["left"].set_visible(False)
        ax.spines["bottom"].set_visible(False)
        ax.tick_params(axis="x", bottom=False, labelbottom=False)
        set_wrapped_yticks(
            ax,
            yy,
            [f"{c} (n = {int(counts[c]):,})" for c in countries],
            max_chars=12,
            secondary_muted=True,
            fontsize=7.0,
            color=INK_PRIMARY,
            muted_color=INK_MUTED,
        )
        ax.tick_params(axis="y", length=0, pad=6)
        ax.set_xlabel("Centered on 'About right' (direct segment shares sum to 100%)")

        y_hdr = len(countries) - 0.24
        ax.text(-30.0, y_hdr, "\u2190 Too little", color=col_tl, fontsize=7.0, fontweight="bold", ha="right", va="bottom")
        ax.text(0.0, y_hdr, "About right", color=INK_MUTED, fontsize=7.0, fontweight="bold", ha="center", va="bottom")
        ax.text(16.0, y_hdr, "Too much \u2192", color=inks[2].stroke, fontsize=7.0, fontweight="bold", ha="left", va="bottom")
        ax.text(60.0, y_hdr, "Net gap", color=INK_PRIMARY, fontsize=7.0, fontweight="bold", ha="right", va="bottom")
        ax.grid(False)

        editorial_header(
            fig,
            "Majorities in three of four countries\u2014and a 40% US plurality\u2014say poverty spending is too little",
            "World Values Survey (unweighted share) \u00b7 Net gap = Too little \u2212 Too much",
            accent=col_tl,
            top_rect=0.81,
        )
        source_footer(fig, f"Missing / Don't know: 0% across all countries (n = {int(counts.sum()):,} total); Net gap computed from unrounded shares before integer rounding.")

        extra = check_figure(fig, prof)
        [pdf, _] = export(fig, out_dir / "after", prof, ["pdf", "png"])

    rep = check(pdf, prof, width="double", colors=[col_tl, col_tm], extra_findings=extra)
    (out_dir / "report.txt").write_text(format_report(rep, pdf.name, "neutral", "double") + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
