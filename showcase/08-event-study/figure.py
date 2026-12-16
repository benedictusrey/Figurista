from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from figurista.craft import editorial_header, halo_text, inline_top_unit, range_frame, ref_line, regime_band, source_footer
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure, format_report
from figurista.profiles import load_profile
from figurista.style import INK_MUTED, INK_PRIMARY, Z_DATA, Z_LABEL, figure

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

    with figure(prof, "double", 76, look="spotlight", mode="editorial") as fig:
        ax = fig.add_subplot()
        regime_band(ax, -0.5, 5.0, label="Post-reform", color=accent, alpha=0.055, text_color=accent, fontsize=7.0)
        ax.text(-2.75, 0.42, "Pre-reform", ha="center", va="top", fontsize=7.0, fontweight="bold", color=INK_MUTED)
        ref_line(ax, 0.0, axis="y", span=(-5.0, 5.0), color="#64748b", linestyle="-", linewidth=0.8)
        ref_line(ax, -0.5, axis="x", span=(-0.14, 0.44), color=INK_PRIMARY, linestyle=":", linewidth=0.95)

        pre = df[df["rel_time"] < 0]
        post = df[df["rel_time"] >= 0]

        ax.plot(pre["rel_time"], pre["estimate"], color=slate, linewidth=1.25, alpha=0.85, zorder=Z_DATA - 0.5)
        ax.plot(post["rel_time"], post["estimate"], color=accent, linewidth=1.85, zorder=Z_DATA)

        for sub_df, col, mk in [(pre, slate, "s"), (post, accent, "o")]:
            for _, r in sub_df.iterrows():
                t = float(r["rel_time"])
                est = float(r["estimate"])
                half95 = 0.5 * float(r["ci_high"] - r["ci_low"])
                half90 = half95 * (1.645 / 1.96)
                ax.plot([t, t], [est - half95, est + half95], color=col, linewidth=1.15, zorder=Z_DATA - 0.2)
                ax.plot([t, t], [est - half90, est + half90], color=col, linewidth=2.7, solid_capstyle="round", zorder=Z_DATA + 0.1)
                ax.scatter(
                    [t],
                    [est],
                    color="white" if t == -1 else col,
                    edgecolor=INK_PRIMARY if t == -1 else "white",
                    linewidth=0.85,
                    marker=mk,
                    s=34 if t >= 0 else 28,
                    zorder=Z_LABEL - 0.5,
                )

        # Anchor post mean directly to clipped horizontal dashed ref_line cleanly below +4/+5 CIs
        post_mean = float(post["estimate"].mean())
        ref_line(ax, post_mean, axis="y", span=(0.0, 5.0), color=accent, linestyle="--", linewidth=1.0, alpha=0.85)
        ax.annotate(
            f"Mean post ATT: +{post_mean:.2f}",
            xy=(3.5, post_mean),
            xytext=(4.95, 0.035),
            ha="right",
            va="bottom",
            fontsize=6.8,
            fontweight="bold",
            color=accent,
            arrowprops={"arrowstyle": "-", "color": accent, "lw": 0.65, "shrinkA": 2, "shrinkB": 1},
            zorder=Z_LABEL,
        )
        ax.text(-1.0, -0.075, "Ref (t = \u22121)", ha="center", va="top", fontsize=6.5, color=INK_MUTED)
        ax.text(-2.75, 0.17, "Pre-trend \u2248 0", ha="center", va="bottom", fontsize=6.3, color=INK_MUTED)

        # Compact inline 90%/95% CI micro-key in upper-left open zone
        ax.plot([-4.9, -4.3], [0.32, 0.32], color=accent, lw=2.8, solid_capstyle="round")
        ax.text(-4.15, 0.32, "90% CI", fontsize=6.2, va="center", color=INK_MUTED)
        ax.plot([-2.8, -2.2], [0.32, 0.32], color=accent, lw=1.2)
        ax.text(-2.05, 0.32, "95% CI", fontsize=6.2, va="center", color=INK_MUTED)

        ticks = [int(t) for t in df["rel_time"]]
        ax.set_xticks(ticks, [f"\u2212{abs(t)}" if t < 0 else f"+{t}" if t > 0 else "0" for t in ticks])
        ax.set_yticks([-0.1, 0.0, 0.1, 0.2, 0.3, 0.4])
        ax.set_xlim(-5.4, 5.35)
        ax.set_ylim(-0.16, 0.45)
        fig.canvas.draw()
        inline_top_unit(ax, "a.u.")
        ax.set_xlabel("Event time relative to reform (periods)")
        range_frame(ax, (-5.0, 5.0), (-0.15, 0.45))

        editorial_header(
            fig,
            "Post-reform treatment effect turns positive (95% CI > 0 from t = +1)",
            "Simulated panel \u00b7 unit-clustered 90% & 95% CI \u00b7 zero pre-trend slope",
            accent=accent,
            top_rect=0.83,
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
