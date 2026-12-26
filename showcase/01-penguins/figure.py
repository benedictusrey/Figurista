from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from figurista.craft import align_panel_labels, halo_text, raincloud, range_frame, sig_bracket
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure, format_report
from figurista.profiles import load_profile
from figurista.spatial import auto_headroom, smart_note
from figurista.style import INK_MUTED, INK_PRIMARY, INK_SPINE, Z_BAND, Z_DATA, Z_LABEL, figure
from figurista.typography import smart_typo

HERE = Path(__file__).resolve().parent


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_df = pd.read_csv(HERE / "data" / "penguins.csv")
    df = raw_df.dropna(subset=["species", "body_mass_g", "flipper_length_mm"])
    n_missing = len(raw_df) - len(df)
    species = ["Adelie", "Chinstrap", "Gentoo"]

    fig_b, ax_b = plt.subplots(figsize=(5.2, 3.8), layout="constrained")
    means = [df.loc[df["species"] == s, "body_mass_g"].mean() for s in species]
    sds = [df.loc[df["species"] == s, "body_mass_g"].std(ddof=1) for s in species]
    ax_b.bar(species, means, yerr=sds, capsize=4)
    ax_b.set_ylabel("Body mass (g)")
    ax_b.set_title("Penguin body mass by species")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("nature")
    inks = pick(3, "journal")

    with figure(prof, "double", 76, look="journal") as fig:
        gs = fig.add_gridspec(1, 2, width_ratios=[1.04, 1.36], wspace=0.06)
        ax1 = fig.add_subplot(gs[0])
        ax2 = fig.add_subplot(gs[1], sharey=ax1)

        groups = [df.loc[df["species"] == sp, "body_mass_g"].to_numpy() for sp in species]
        _, y_hi = raincloud(ax1, groups, [0, 1, 2], inks, width=0.33, summary="mean_sd", point_size=9.5)
        delta_g = int(round(groups[2].mean() - groups[0].mean()))
        sig_bracket(ax1, 0, 2, y_hi + 260, f"+{delta_g:,} g vs. Adelie", height=105, fontsize=5.8)

        labels = [f"{sp}\n(n = {len(g)})" for sp, g in zip(species, groups)]
        ax1.set_xticks([0, 1, 2], labels)
        yticks_g = [2500, 3500, 4500, 5500, 6500]
        ax1.set_yticks(yticks_g, [f"{y:,}" for y in yticks_g])
        ax1.set_xlim(-0.55, 2.55)
        ax1.set_ylim(2450, 6500)
        auto_headroom(ax1, brackets=1, top_note=True)
        ax1.set_ylabel("Body mass (g)")
        smart_note(
            ax1,
            smart_typo(f"Half-KDE \u00b7 Mean \u00b7 +/-1 SD  \u00b7  Excluded: n = {n_missing} incomplete"),
            corner="top-left",
            fontsize=5.6,
            color="#444444",
        )
        range_frame(ax1, (0.0, 2.0), (2500.0, 6500.0))

        # Panel b: OLS + 95% CI + unobstructed marker-matched callout badges (Nature: dark text only)
        for idx, sp in enumerate(species):
            sub = df[df["species"] == sp]
            x = sub["flipper_length_mm"].to_numpy(dtype=float)
            y = sub["body_mass_g"].to_numpy(dtype=float)
            ax2.scatter(
                x,
                y,
                color=inks[idx].fill,
                edgecolor="white",
                marker=inks[idx].marker,
                s=13,
                alpha=0.78,
                linewidth=0.35,
                zorder=Z_DATA,
            )
            slope, intercept = np.polyfit(x, y, 1)
            xg = np.linspace(x.min(), x.max(), 60)
            yg = slope * xg + intercept
            resid = y - (slope * x + intercept)
            s_err = np.sqrt(np.sum(resid**2) / max(len(x) - 2, 1))
            se_fit = s_err * np.sqrt(1.0 / len(x) + (xg - x.mean()) ** 2 / np.sum((x - x.mean()) ** 2))
            ax2.fill_between(xg, yg - 1.96 * se_fit, yg + 1.96 * se_fit, color=inks[idx].fill, alpha=0.14, lw=0, zorder=Z_BAND + 1)
            ax2.plot(xg, yg, color=inks[idx].stroke, lw=1.25, zorder=Z_DATA + 0.5)

            if sp == "Adelie":
                ax_x, ax_y = 175.5, slope * 175.5 + intercept
                tx, ty, ha_mode, text_dx = 166.0, 4920.0, "left", 2.4
            elif sp == "Chinstrap":
                ax_x, ax_y = 211.5, slope * 211.5 + intercept
                tx, ty, ha_mode, text_dx = 214.0, 3020.0, "left", 2.4
            else:
                ax_x, ax_y = 221.5, slope * 221.5 + intercept
                tx, ty, ha_mode, text_dx = 197.0, 6520.0, "left", 2.4
            ax2.plot([ax_x, tx], [ax_y, ty], color=INK_SPINE, lw=0.55, alpha=0.72, zorder=Z_LABEL - 0.5, scalex=False, scaley=False)
            ax2.scatter([tx], [ty], color=inks[idx].fill, marker=inks[idx].marker, edgecolor="white", linewidth=0.35, s=20, zorder=Z_LABEL)
            halo_text(
                ax2,
                tx + text_dx,
                ty,
                f"{sp} (r = {np.corrcoef(x, y)[0, 1]:.2f})",
                color=INK_PRIMARY,
                fontsize=6.0,
                fontweight="bold",
                ha=ha_mode,
                va="center",
            )

        ax2.set_xticks([160, 180, 200, 220, 240])
        ax2.set_xlim(158, 244)
        ax2.set_xlabel("Flipper length (mm)")
        ax2.spines["left"].set_visible(False)
        ax2.tick_params(axis="y", left=False, labelleft=False)
        range_frame(ax2, (160.0, 240.0), None)

        align_panel_labels(fig, [ax1, ax2], prof)
        extra = check_figure(fig, prof)
        [pdf, _] = export(fig, out_dir / "after", prof, ["pdf", "png"])

    rep = check(pdf, prof, width="double", colors=[i.fill for i in inks], extra_findings=extra)
    (out_dir / "report.txt").write_text(format_report(rep, pdf.name, "nature", "double") + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
