from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from figurista.craft import editorial_header, range_frame, regime_band, source_footer
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure, format_report
from figurista.profiles import load_profile
from figurista.style import INK_MUTED, INK_PRIMARY, figure

HERE = Path(__file__).resolve().parent


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(HERE / "data" / "event_study_simulated.csv").sort_values("rel_time")

    fig_b, ax_b = plt.subplots(figsize=(5, 3.8), layout="constrained")
    ax_b.plot(df["rel_time"], df["estimate"], marker="o")
    ax_b.set_title("Event study estimates")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("neutral")
    inks = pick(2, "spotlight")
    accent = inks[0].fill
    slate = "#6e7782"

    with figure(prof, "double", 82, look="spotlight", mode="editorial") as fig:
        ax = fig.add_subplot()
        regime_band(ax, -0.5, 5.45, label="Post-reform", color=accent, alpha=0.055, text_color=accent, fontsize=7.0)
        ax.axhline(0.0, color="#64748b", linestyle="-", linewidth=0.8, zorder=1)
        ax.axvline(-0.5, color=INK_PRIMARY, linestyle=":", linewidth=0.95, zorder=2)

        pre = df[df["rel_time"] < 0]
        post = df[df["rel_time"] >= 0]

        ax.plot(pre["rel_time"], pre["estimate"], color=slate, linestyle="-", linewidth=1.25, alpha=0.8, zorder=3)
        ax.plot(post["rel_time"], post["estimate"], color=accent, linestyle="-", linewidth=1.8, zorder=4)

        for sub_df, col, mk in [(pre, slate, "s"), (post, accent, "o")]:
            for _, r in sub_df.iterrows():
                t = float(r["rel_time"])
                est = float(r["estimate"])
                half95 = 0.5 * float(r["ci_high"] - r["ci_low"])
                half90 = half95 * (1.645 / 1.96)
                ax.plot([t, t], [est - half95, est + half95], color=col, linestyle="-", linewidth=1.15, zorder=3)
                ax.plot([t, t], [est - half90, est + half90], color=col, linestyle="-", linewidth=2.7, solid_capstyle="round", zorder=4)
                ax.scatter(
                    [t],
                    [est],
                    color="white" if t == -1 else col,
                    edgecolor=INK_PRIMARY if t == -1 else "white",
                    linewidth=0.85,
                    marker=mk,
                    s=34 if t >= 0 else 28,
                    zorder=6,
                )

        post_mean = float(post["estimate"].mean())
        ax.text(-1.0, -0.07, "Ref (t = \u22121)", ha="center", va="top", fontsize=6.5, color=INK_MUTED)
        ax.text(
            5.15,
            0.035,
            f"Mean post ATT: +{post_mean:.2f}",
            ha="right",
            va="bottom",
            fontsize=7.0,
            fontweight="bold",
            color=accent,
        )

        ticks = [int(t) for t in df["rel_time"]]
        ax.set_xticks(ticks, [f"\u2212{abs(t)}" if t < 0 else f"+{t}" if t > 0 else "0" for t in ticks])
        ax.set_yticks([-0.1, 0.0, 0.1, 0.2, 0.3, 0.4])
        ax.set_xlim(-5.45, 5.45)
        ax.set_ylim(-0.17, 0.47)
        ax.set_xlabel("Event time relative to reform (periods)")
        ax.set_ylabel("ATT estimate (a.u.)")
        range_frame(ax, (-5.0, 5.0), (-0.15, 0.45))

        editorial_header(
            fig,
            "Estimated treatment effect rises immediately after reform",
            "Simulated panel \u00b7 unit-clustered 90% (thick) & 95% (thin) CI \u00b7 zero pre-trend slope",
            accent=accent,
            top_rect=0.84,
        )
        source_footer(fig, "Simulated data for methodology demonstration (not empirical findings).")

        extra = check_figure(fig, prof)
        [pdf, _] = export(fig, out_dir / "after", prof, ["pdf", "png"])

    rep = check(pdf, prof, width="double", colors=[accent, slate], extra_findings=extra)
    (out_dir / "report.txt").write_text(format_report(rep, pdf.name, "neutral", "double") + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
