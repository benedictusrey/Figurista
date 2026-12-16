from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd

from figurista.craft import editorial_header, halo_text, range_frame, ref_line, regime_band, source_footer, wrap_axis_labels
from figurista.export import export
from figurista.palette import FIVE
from figurista.preflight import check, check_figure, format_report
from figurista.profiles import load_profile
from figurista.style import INK_MUTED, INK_PRIMARY, Z_DATA, Z_GRID, figure

HERE = Path(__file__).resolve().parent


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(HERE / "data" / "palette_benchmark.csv")
    df_ord = df.iloc[::-1].reset_index(drop=True)

    fig_b, ax_b = plt.subplots(figsize=(4.8, 3.5), layout="constrained")
    ax_b.bar(range(len(df)), df["min_delta_e_cvd"])
    ax_b.set_xticks(range(len(df)), df["palette"], rotation=20, ha="right")
    ax_b.set_ylabel("Min Delta E 2000")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("neutral")
    accent = FIVE[0]
    slate = "#6e7782"

    with figure(prof, "double", 86, look="editorial", mode="editorial") as fig:
        gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.0], wspace=0.12)
        ax1 = fig.add_subplot(gs[0])
        ax2 = fig.add_subplot(gs[1], sharey=ax1)

        y_pos = np.arange(len(df_ord))
        regime_band(ax1, 0.0, 10.0, label="Below CVD floor (< 10)", color="#b83a2d", alpha=0.055, text_color="#8a2c22", fontsize=6.0)
        ref_line(ax1, 10.0, axis="x", span=(-0.55, len(df_ord) - 0.35), color="#8a2c22", linewidth=0.85)

        regime_band(ax2, 0.0, 15.0, label="Below B&W floor (< 15)", color="#6e7782", alpha=0.06, text_color=INK_MUTED, fontsize=6.0)
        ref_line(ax2, 15.0, axis="x", span=(-0.55, len(df_ord) - 0.35), color="#535c68", linewidth=0.85)

        for idx, row in df_ord.iterrows():
            is_five = row["palette"] == "Figurista Five"
            col = accent if is_five else slate
            lw = 2.6 if is_five else 1.5
            v1 = float(row["min_delta_e_cvd"])
            v2 = float(row["min_delta_l_gray"])

            ax1.plot([0, 22.0], [idx, idx], color="#d9dee5", ls=":", lw=0.75, zorder=Z_GRID)
            ax1.plot([0, v1], [idx, idx], color=col, lw=lw, solid_capstyle="round", zorder=Z_DATA)
            ax1.scatter([v1], [idx], color=col, edgecolor="white", lw=0.8, s=55 if is_five else 36, zorder=Z_DATA + 1)
            halo_text(
                ax1,
                v1 + 0.55,
                idx,
                f"{v1:.1f}",
                bg="#f4eaea" if v1 < 10.0 else "#faf7f2",
                va="center",
                ha="left",
                fontsize=7.2,
                fontweight="bold" if is_five else "normal",
                color=col if is_five else INK_PRIMARY,
            )

            ax2.plot([0, 17.5], [idx, idx], color="#d9dee5", ls=":", lw=0.75, zorder=Z_GRID)
            ax2.plot([0, v2], [idx, idx], color=col, lw=lw, solid_capstyle="round", zorder=Z_DATA)
            ax2.scatter([v2], [idx], color=col, edgecolor="white", lw=0.8, s=55 if is_five else 36, zorder=Z_DATA + 1)
            # Place 14.6 cleanly LEFT of dot (far from x=15 line and stem)
            if not is_five and 13.8 <= v2 <= 15.0:
                x_txt2, ha2, bg2 = v2 - 0.55, "right", "#efeeec"
            else:
                x_txt2, ha2, bg2 = v2 + 0.55, "left", "#efeeec" if v2 < 15.0 else "#faf7f2"
            halo_text(
                ax2,
                x_txt2,
                idx,
                f"{v2:.1f}",
                bg=bg2,
                va="center",
                ha=ha2,
                fontsize=7.2,
                fontweight="bold" if is_five else "normal",
                color=col if is_five else INK_PRIMARY,
            )

            cols = str(row["colors"]).split("|")
            for k, hc in enumerate(cols[:5]):
                ax1.add_patch(
                    Rectangle(
                        (-3.9 + k * 0.62, idx - 0.14),
                        0.52,
                        0.28,
                        facecolor=hc,
                        edgecolor="#d1d5db",
                        linewidth=0.35,
                        clip_on=False,
                        zorder=6,
                    )
                )

        ax1.set_yticks(y_pos, wrap_axis_labels(df_ord["palette"].tolist(), max_chars=18))
        for tick_lbl, name in zip(ax1.get_yticklabels(), df_ord["palette"]):
            if name == "Figurista Five":
                tick_lbl.set_fontweight("bold")
                tick_lbl.set_color(accent)
        ax1.tick_params(axis="y", pad=38)

        ax1.set_xticks([0, 5, 10, 15, 20])
        ax1.set_xlim(0, 22.8)
        ax1.set_ylim(-0.6, len(df_ord) - 0.35)
        ax1.set_xlabel("Worst-case CVD separability (min \u0394E2000)")
        ax1.grid(False)
        range_frame(ax1, (0.0, 21.0), (0.0, float(len(df_ord) - 1)))

        ax2.set_xticks([0, 5, 10, 15])
        ax2.set_xlim(0, 18.8)
        ax2.set_xlabel("Grayscale step separability (min \u0394L*)")
        ax2.tick_params(axis="y", left=False, labelleft=False)
        ax2.grid(False)
        range_frame(ax2, (0.0, 17.5), (0.0, float(len(df_ord) - 1)))

        editorial_header(
            fig,
            "Only Figurista Five clears both colorblind and grayscale separation floors",
            "Deterministic Machado (2009) CVD & ITU-R BT.709 luminance audit across 5-color categorical sets",
            accent=accent,
            top_rect=0.84,
        )
        source_footer(fig, "Deterministic pairwise CIEDE2000 & BT.709 L* measurements across full 5-stop categorical palettes.")

        extra = check_figure(fig, prof)
        [pdf, _] = export(fig, out_dir / "after", prof, ["pdf", "png"])

    rep = check(pdf, prof, width="double", colors=FIVE, extra_findings=extra)
    (out_dir / "report.txt").write_text(format_report(rep, pdf.name, "neutral", "double") + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
