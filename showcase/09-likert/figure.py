from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from figurista.craft import editorial_header, range_frame, source_footer
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure, format_report
from figurista.profiles import load_profile
from figurista.style import INK_PRIMARY, figure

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
    col_tl = inks[0].fill       # #5c0d43 plum
    col_ar = "#e1e5ec"          # calm neutral paper-gray
    col_tm = inks[2].fill       # #7679cb periwinkle

    with figure(prof, "double", 78, look="editorial", mode="editorial") as fig:
        ax = fig.add_subplot()
        yy = np.arange(len(countries))
        tl = ct.loc[countries, "Too Little"].to_numpy()
        ar = ct.loc[countries, "About Right"].to_numpy()
        tm = ct.loc[countries, "Too Much"].to_numpy()

        ax.barh(yy, tl, left=-tl - 0.5 * ar, color=col_tl, edgecolor="white", linewidth=0.9, height=0.58, zorder=3)
        ax.barh(yy, ar, left=-0.5 * ar, color=col_ar, edgecolor="white", linewidth=0.9, height=0.58, zorder=3)
        ax.barh(yy, tm, left=0.5 * ar, color=col_tm, edgecolor="white", linewidth=0.9, height=0.58, zorder=3)
        ax.plot([0.0, 0.0], [-0.5, len(countries) - 0.45], color="#3a414d", linewidth=0.85, linestyle=":", zorder=4)

        for i in range(len(countries)):
            # Too little label inside left plum bar
            tl_cx = -0.5 * ar[i] - 0.5 * tl[i]
            ax.text(tl_cx, i, f"{tl[i]:.0f}%", va="center", ha="center", color="white", fontsize=6.8, fontweight="bold", zorder=6)
            # About right label inside center neutral bar (pill masks 0% dotted rule cleanly)
            if ar[i] >= 8.0:
                ax.text(
                    0.0,
                    i,
                    f"{ar[i]:.0f}%",
                    va="center",
                    ha="center",
                    color=INK_PRIMARY,
                    fontsize=6.5,
                    fontweight="bold",
                    bbox={"facecolor": col_ar, "edgecolor": "none", "pad": 1.1},
                    zorder=6,
                )
            # Too much label inside or outside right bar
            tm_right = 0.5 * ar[i] + tm[i]
            if tm[i] >= 8.0:
                ax.text(0.5 * ar[i] + 0.5 * tm[i], i, f"{tm[i]:.0f}%", va="center", ha="center", color=INK_PRIMARY, fontsize=6.5, fontweight="bold", zorder=5)
            else:
                ax.text(tm_right + 1.8, i, f"{tm[i]:.0f}%", va="center", ha="left", color=inks[2].stroke, fontsize=6.5, fontweight="bold", zorder=5)

        left_min = float((-tl - 0.5 * ar).min())
        right_max = float((0.5 * ar + tm).max())
        x_lo = min(-85.0, np.floor((left_min - 6.0) / 10.0) * 10.0)
        x_hi = max(55.0, np.ceil((right_max + 10.0) / 10.0) * 10.0)
        ax.set_xlim(x_lo, x_hi)
        ax.set_ylim(-0.6, len(countries) - 0.15)

        xticks = [t for t in range(-80, 61, 20) if x_lo <= t <= x_hi]
        ax.set_xticks(xticks, [f"{abs(t)}%" for t in xticks])
        ax.set_yticks(yy, [f"{c} (n = {int(counts[c]):,})" for c in countries])
        ax.set_xlabel("Share of respondents (%) \u00b7 centered on 'About right'")

        # Directional header strip just above top bar
        y_hdr = len(countries) - 0.36
        ax.text(-36.0, y_hdr, "\u2190 Too little", color=col_tl, fontsize=7.0, fontweight="bold", ha="right", va="bottom")
        ax.text(0.0, y_hdr, "About right", color="#4a5160", fontsize=7.0, fontweight="bold", ha="center", va="bottom")
        ax.text(18.0, y_hdr, "Too much \u2192", color=inks[2].stroke, fontsize=7.0, fontweight="bold", ha="left", va="bottom")
        ax.grid(False)
        range_frame(ax, (float(xticks[0]), float(xticks[-1])), (0.0, float(len(countries) - 1)))

        editorial_header(
            fig,
            "Majorities across sampled countries say poverty spending is too little",
            "World Values Survey (unweighted share) \u00b7 'Are governments doing too little, about right, or too much on poverty?'",
            accent=col_tl,
            top_rect=0.84,
        )
        source_footer(fig, "Missing / Don't know responses: 0% across all sampled countries (n = 4,606 total).")

        extra = check_figure(fig, prof)
        [pdf, _] = export(fig, out_dir / "after", prof, ["pdf", "png"])

    rep = check(pdf, prof, width="double", colors=[col_tl, col_tm], extra_findings=extra)
    (out_dir / "report.txt").write_text(format_report(rep, pdf.name, "neutral", "double") + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
