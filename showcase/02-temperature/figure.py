from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from figurista.craft import align_panel_labels, callout_label, range_frame, ref_line, regime_band
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure, format_report
from figurista.profiles import load_profile
from figurista.style import INK_MUTED, Z_BAND, Z_DATA, Z_LABEL, figure

HERE = Path(__file__).resolve().parent


def _load_gistemp(csv_path: Path) -> pd.DataFrame:
    df = pd.read_csv(csv_path, skiprows=1)
    df = df[["Year", "J-D"]].copy()
    df["J-D"] = pd.to_numeric(df["J-D"], errors="coerce")
    return df.dropna()


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    glb = _load_gistemp(HERE / "data" / "GLB.Ts+dSST.csv")
    nh = _load_gistemp(HERE / "data" / "NH.Ts+dSST.csv")
    sh = _load_gistemp(HERE / "data" / "SH.Ts+dSST.csv")

    fig_b, ax_b = plt.subplots(figsize=(6, 4), layout="constrained")
    ax_b.plot(glb["Year"], glb["J-D"], label="Global")
    ax_b.plot(nh["Year"], nh["J-D"], label="Northern")
    ax_b.plot(sh["Year"], sh["J-D"], label="Southern")
    ax_b.legend()
    ax_b.set_title("Global and Hemispheric Temperature Anomaly")
    ax_b.set_ylabel("Anomaly (\u00b0C)")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("science")
    inks = pick(3, "journal")
    col_nh = inks[2].fill  # #7679cb periwinkle
    col_sh = inks[1].stroke  # #946200 ochre (zero red-green)

    glb_roll = glb["J-D"].rolling(11, center=True).mean()
    nh_roll = nh["J-D"].rolling(11, center=True).mean()
    sh_roll = sh["J-D"].rolling(11, center=True).mean()
    last_yr = int(glb["Year"].iloc[-1])
    last_val = float(glb["J-D"].iloc[-1])
    xticks_hero = [1880, 1900, 1920, 1940, 1960, 1980, 2000, 2020]
    xticks_sub = [1880, 1920, 1960, 2000]

    with figure(prof, "double", 92, look="journal") as fig:
        gs = fig.add_gridspec(2, 2, height_ratios=[1.35, 1.15], hspace=0.28, wspace=0.08)
        ax_hero = fig.add_subplot(gs[0, :])
        ax_nh = fig.add_subplot(gs[1, 0])
        ax_sh = fig.add_subplot(gs[1, 1], sharey=ax_nh)

        regime_band(ax_hero, 1951, 1980, label="1951\u20131980 baseline", color="#6e7782", alpha=0.085, fontsize=6.0)
        ref_line(ax_hero, 0.0, axis="y", span=(1880.0, float(last_yr)), color="#8d96a0", linewidth=0.65)
        ax_hero.plot(glb["Year"], glb["J-D"], color="#9aa1aa", linewidth=0.75, alpha=0.75, zorder=Z_DATA - 0.5)
        ax_hero.plot(glb["Year"], glb_roll, color=inks[0].fill, linewidth=1.95, zorder=Z_DATA + 0.5)

        ax_hero.scatter([last_yr], [last_val], facecolor="white", edgecolor=inks[0].fill, linewidth=1.35, s=26, zorder=Z_LABEL)
        callout_label(ax_hero, 1941, float(glb.loc[glb["Year"] == 1941, "J-D"].iloc[0]), "Annual mean", -12, 16, color=INK_MUTED, fontsize=6.0)
        callout_label(
            ax_hero,
            2014,
            float(glb_roll.loc[glb["Year"] == 2014].iloc[0]),
            f"11-yr rolling mean\n(annual 1880\u2013{last_yr}, n = {len(glb)})",
            -26,
            22,
            color=inks[0].fill,
            fontsize=6.2,
            fontweight="bold",
        )
        ax_hero.text(last_yr + 2.5, last_val, f"{last_yr} annual:\n+{last_val:.2f} \u00b0C", color=inks[0].fill, fontsize=6.0, fontweight="bold", va="center", ha="left")
        ax_hero.set_title("Global mean (vs. 1951\u201380)", fontsize=7.5, fontweight="bold", loc="left", pad=4)
        ax_hero.set_xticks(xticks_hero)
        ax_hero.set_yticks([-0.5, 0.0, 0.5, 1.0, 1.5])
        ax_hero.set_xlim(1878, last_yr + 24)
        ax_hero.set_ylim(-0.62, 1.60)
        ax_hero.set_ylabel("Temp. anomaly (\u00b0C)")
        range_frame(ax_hero, (1880.0, float(last_yr)), (-0.6, 1.5))

        glb_last_roll = float(glb_roll.dropna().iloc[-1])
        for ax, df_h, roll_h, title_h, col_h in [
            (ax_nh, nh, nh_roll, "Northern Hemisphere (amplified post-1980)", col_nh),
            (ax_sh, sh, sh_roll, "Southern Hemisphere (ocean-buffered)", col_sh),
        ]:
            regime_band(ax, 1951, 1980, color="#6e7782", alpha=0.08)
            ref_line(ax, 0.0, axis="y", span=(1880.0, float(last_yr)), color="#8d96a0", linewidth=0.6)
            valid = glb_roll.notna() & roll_h.notna()
            ax.fill_between(
                glb.loc[valid, "Year"],
                glb_roll.loc[valid],
                roll_h.loc[valid],
                color=col_h,
                alpha=0.22,
                lw=0,
                zorder=Z_BAND + 0.5,
            )
            ax.plot(glb["Year"], glb_roll, color="#8d96a0", linestyle="--", linewidth=1.0, zorder=Z_DATA - 0.5)
            ax.plot(df_h["Year"], df_h["J-D"], color="#9aa1aa", linewidth=0.55, alpha=0.55, zorder=Z_DATA - 0.8)
            ax.plot(df_h["Year"], roll_h, color=col_h, linewidth=1.65, zorder=Z_DATA + 0.5)
            y_last = float(df_h["J-D"].iloc[-1])
            ax.scatter([last_yr], [y_last], facecolor="white", edgecolor=col_h, linewidth=1.25, s=22, zorder=Z_LABEL)
            ax.text(last_yr + 2.5, y_last, f"{last_yr}:\n+{y_last:.2f} \u00b0C", color=col_h, fontsize=6.0, fontweight="bold", va="center", ha="left")
            delta_roll = float(roll_h.dropna().iloc[-1]) - glb_last_roll
            sign = "+" if delta_roll >= 0 else "\u2212"
            ax.text(0.03, 0.94, f"Rolling end: {sign}{abs(delta_roll):.2f} \u00b0C vs. global", transform=ax.transAxes, fontsize=6.0, fontweight="bold", color=col_h, va="top", ha="left")
            ax.set_xticks(xticks_sub)
            ax.set_xticks([1900, 1940, 1980, 2020], minor=True)
            ax.set_yticks([-0.5, 0.0, 0.5, 1.0, 1.5])
            ax.set_xlim(1878, last_yr + 24)
            ax.set_ylim(-0.72, 1.88)
            ax.set_title(title_h, fontsize=7.5, fontweight="bold", loc="left", pad=4)
            ax.set_xlabel("Year")
            range_frame(ax, (1880.0, float(last_yr)), (-0.7, 1.8))

        callout_label(ax_nh, 2012, float(glb_roll.loc[glb["Year"] == 2012].iloc[0]), "Global 11-yr ref.", 0, -22, ha="center", color="#4a5160", fontsize=6.0)
        ax_nh.set_ylabel("Anomaly (\u00b0C)")
        ax_sh.spines["left"].set_visible(False)
        ax_sh.tick_params(axis="y", left=False, labelleft=False)

        align_panel_labels(fig, [ax_hero, ax_nh, ax_sh], prof, left_edge_fig=0.015)
        extra = check_figure(fig, prof)
        [pdf, _] = export(fig, out_dir / "after", prof, ["pdf", "png"])

    rep = check(pdf, prof, width="double", colors=[inks[0].fill, col_nh, col_sh], extra_findings=extra)
    (out_dir / "report.txt").write_text(format_report(rep, pdf.name, "science", "double") + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
