from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from figurista.craft import raincloud, range_frame, sig_bracket
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure, format_report
from figurista.profiles import load_profile
from figurista.style import INK_MUTED, INK_PRIMARY, INK_SPINE, figure, panel_label

HERE = Path(__file__).resolve().parent


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_df = pd.read_csv(HERE / "data" / "penguins.csv")
    df = raw_df.dropna(subset=["species", "body_mass_g", "flipper_length_mm"])
    n_missing = len(raw_df) - len(df)
    species = ["Adelie", "Chinstrap", "Gentoo"]

    # Honest baseline Matplotlib chart without Figurista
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
        gs = fig.add_gridspec(1, 2, width_ratios=[1.05, 1.35], wspace=0.07)
        ax1 = fig.add_subplot(gs[0])
        ax2 = fig.add_subplot(gs[1], sharey=ax1)

        groups = [df.loc[df["species"] == sp, "body_mass_g"].to_numpy() for sp in species]
        raincloud(ax1, groups, [0, 1, 2], inks, width=0.33, summary="mean_sd", point_size=9.0)
        delta_g = int(round(groups[2].mean() - groups[0].mean()))
        sig_bracket(ax1, 0, 2, 6420, f"+{delta_g:,} g mean shift", height=120, fontsize=5.8)

        labels = [f"{sp}\n(n = {len(g)})" for sp, g in zip(species, groups)]
        ax1.set_xticks([0, 1, 2], labels)
        ax1.set_yticks([3000, 4000, 5000, 6000])
        ax1.set_xlim(-0.55, 2.55)
        ax1.set_ylim(2500, 7000)
        ax1.set_ylabel("Body mass (g)")
        ax1.text(
            0.98,
            0.03,
            f"Half-KDE + Mean \u00b1 SD\nExcluded (incomplete): n = {n_missing}",
            transform=ax1.transAxes,
            va="bottom",
            ha="right",
            fontsize=5.5,
            color=INK_MUTED,
        )
        range_frame(ax1, (0.0, 2.0), (2500.0, 6800.0))
        panel_label(ax1, 0, prof, x_pt=-22.0, y_pt=4.0)

        # Panel b: OLS trend + 95% CI ribbons + non-colliding direct swatch callouts (Nature: dark text only)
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
                zorder=3,
            )
            slope, intercept = np.polyfit(x, y, 1)
            xg = np.linspace(x.min(), x.max(), 60)
            yg = slope * xg + intercept
            resid = y - (slope * x + intercept)
            s_err = np.sqrt(np.sum(resid**2) / max(len(x) - 2, 1))
            se_fit = s_err * np.sqrt(1.0 / len(x) + (xg - x.mean()) ** 2 / np.sum((x - x.mean()) ** 2))
            ax2.fill_between(xg, yg - 1.96 * se_fit, yg + 1.96 * se_fit, color=inks[idx].fill, alpha=0.14, lw=0, zorder=2)
            ax2.plot(xg, yg, color=inks[idx].stroke, lw=1.25, zorder=4)

            # Anchor each species callout cleanly in open plot margin
            if sp == "Adelie":
                ax_x, ax_y = 179.0, slope * 179.0 + intercept
                tx, ty = 172.0, 5150.0
                ha = "left"
            elif sp == "Chinstrap":
                ax_x, ax_y = float(x.max()), slope * float(x.max()) + intercept
                tx, ty = 207.0, 3260.0
                ha = "left"
            else:
                ax_x, ax_y = float(x.min() + 4.0), slope * float(x.min() + 4.0) + intercept
                tx, ty = 197.0, 5880.0
                ha = "right"
            ax2.plot([ax_x, tx], [ax_y, ty], color=INK_SPINE, lw=0.55, alpha=0.7, zorder=4)
            ax2.scatter([tx], [ty], color=inks[idx].fill, edgecolor="white", linewidth=0.3, s=16, zorder=6)
            x_txt = tx + (2.0 if ha == "left" else -2.0)
            ax2.text(
                x_txt,
                ty,
                f"{sp} (r = {np.corrcoef(x, y)[0, 1]:.2f})",
                color=INK_PRIMARY,
                fontsize=6.0,
                fontweight="bold",
                ha=ha,
                va="center",
            )

        ax2.set_xticks([170, 180, 190, 200, 210, 220, 230])
        ax2.set_xlim(169, 234)
        ax2.set_xlabel("Flipper length (mm)")
        ax2.tick_params(labelleft=False)
        range_frame(ax2, (170.0, 230.0), (2500.0, 6800.0))
        panel_label(ax2, 1, prof, x_pt=-10.0, y_pt=4.0)

        extra = check_figure(fig, prof)
        [pdf, _] = export(fig, out_dir / "after", prof, ["pdf", "png"])

    rep = check(pdf, prof, width="double", colors=[i.fill for i in inks], extra_findings=extra)
    (out_dir / "report.txt").write_text(format_report(rep, pdf.name, "nature", "double") + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
