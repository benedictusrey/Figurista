from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle
import numpy as np
import pandas as pd

from figurista.craft import flow_arrow, raincloud
from figurista.export import export
from figurista.palette import FIVE, _CVD_MATRICES, _hex_to_rgb, _linear_to_srgb, _srgb_to_linear, pick
from figurista.preflight import check, check_figure, format_report
from figurista.profiles import load_profile
from figurista.style import INK_MUTED, INK_PRIMARY, figure

HERE = Path(__file__).resolve().parent


def _sim_hex(hex_c: str, mode: str) -> str:
    rgb = _hex_to_rgb(hex_c)
    lin = _srgb_to_linear(rgb)
    if mode == "gray":
        lum = 0.2126 * float(lin[0]) + 0.7152 * float(lin[1]) + 0.0722 * float(lin[2])
        s = _linear_to_srgb(np.array([lum, lum, lum]))
    else:
        s = _linear_to_srgb(lin @ _CVD_MATRICES[mode].T)
    return "#{:02x}{:02x}{:02x}".format(*(int(round(v * 255)) for v in s))


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(HERE / "data" / "penguins.csv").dropna(subset=["species", "body_mass_g"])
    species = ["Adelie", "Chinstrap", "Gentoo"]

    fig_b, ax_b = plt.subplots(figsize=(5.5, 2.5), layout="constrained")
    ax_b.text(0.5, 0.5, "Penguins -> Plot", ha="center", va="center", fontsize=14)
    ax_b.axis("off")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("elsevier")
    inks = pick(3, "journal")
    accent = inks[0].fill

    # 190 mm x 76 mm at 500 dpi -> 3740 x 1496 px (>= 1328 x 531 px Elsevier GA minimum)
    with figure(prof, "double", 76, look="journal") as fig:
        fig.set_layout_engine(None)
        # Full-canvas stage coordinate axes + real inset axes for embedded Stage 2 data plot
        ax = fig.add_axes([0.015, 0.03, 0.97, 0.94])
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 42)
        ax.axis("off")

        # Top NEJM-style masthead strip
        ax.add_patch(FancyBboxPatch((0.5, 36.2), 99.0, 5.2, boxstyle="round,pad=0.0,rounding_size=0.6", facecolor="#181c24", edgecolor="none", zorder=2))
        ax.text(2.4, 38.8, "FIGURISTA  |  Deterministic Research Graphics & Preflight Engine", color="white", fontsize=7.5, fontweight="bold", va="center", ha="left", zorder=3)
        ax.text(97.6, 38.8, "Code-only  \u00b7  Zero AI generation  \u00b7  Verified journal specs", color="#d1d5db", fontsize=6.5, va="center", ha="right", zorder=3)

        # Three aligned stage cards (x0..x1 exact bounds)
        cards = [
            (0.5, 2.0, 27.5, 31.8, "1", "Data & Claim", "#f8f9fa"),
            (31.5, 2.0, 35.5, 31.8, "2", "Code-Drawn Figure", "#ffffff"),
            (70.5, 2.0, 29.0, 31.8, "3", "Preflight & Proof", "#f8f9fa"),
        ]
        for x0, y0, w, h, num, heading, fc in cards:
            ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0.0,rounding_size=1.0", facecolor=fc, edgecolor="#cbd5e1", linewidth=0.9, zorder=1))
            ax.add_patch(Circle((x0 + 2.4, y0 + h - 2.6), 1.4, facecolor=accent, edgecolor="none", zorder=3))
            ax.text(x0 + 2.4, y0 + h - 2.6, num, color="white", fontsize=6.8, fontweight="bold", ha="center", va="center", zorder=4)
            ax.text(x0 + 4.8, y0 + h - 2.6, heading, color=INK_PRIMARY, fontsize=7.8, fontweight="bold", ha="left", va="center", zorder=4)

        # Border-flush arrows between aligned stage cards
        flow_arrow(ax, (28.0, 17.9), (31.5, 17.9), color=accent, lw=1.4, mutation_scale=10)
        flow_arrow(ax, (67.0, 17.9), (70.5, 17.9), color=accent, lw=1.4, mutation_scale=10)

        # Card 1 content: miniature stylized CSV table + claim banner
        ax.add_patch(FancyBboxPatch((2.0, 14.2), 24.5, 13.8, boxstyle="round,pad=0.0,rounding_size=0.5", facecolor="white", edgecolor="#e2e8f0", linewidth=0.7, zorder=2))
        ax.add_patch(Rectangle((2.0, 24.6), 24.5, 3.4, facecolor="#edf2f7", edgecolor="none", zorder=2))
        ax.text(3.0, 26.3, "species         flipper   mass", fontsize=6.2, fontweight="bold", color=INK_PRIMARY, va="center", ha="left", zorder=3)
        sample_rows = [
            "Adelie           181      3,750 g",
            "Chinstrap     195      3,800 g",
            "Gentoo         221      5,076 g",
        ]
        for r_i, row_txt in enumerate(sample_rows):
            ax.text(3.0, 22.3 - r_i * 3.1, row_txt, fontsize=6.1, color=INK_MUTED, va="center", ha="left", zorder=3)
        ax.add_patch(FancyBboxPatch((2.0, 4.0), 24.5, 8.2, boxstyle="round,pad=0.0,rounding_size=0.5", facecolor="#f4ecf1", edgecolor="none", zorder=2))
        ax.text(3.2, 10.1, "Claim (Palmer Penguins, n = 342)", fontsize=6.2, fontweight="bold", color=accent, va="top", ha="left", zorder=3)
        ax.text(3.2, 6.8, "Gentoo exceed Adelie & Chinstrap\nmass across all cohorts (CC0).", fontsize=6.0, color=INK_PRIMARY, va="top", ha="left", zorder=3)

        # Card 2 content: real embedded Matplotlib raincloud mini-plot clearly inset below heading & above footer
        ax_mini = fig.add_axes([0.362, 0.22, 0.282, 0.44])
        groups = [df.loc[df["species"] == sp, "body_mass_g"].to_numpy() / 1000.0 for sp in species]
        raincloud(ax_mini, groups, [0, 1, 2], inks, width=0.33, summary="mean_sd", point_size=5.0)
        ax_mini.set_xticks([0, 1, 2], ["Adelie", "Chinstrap", "Gentoo"], fontsize=6.0)
        ax_mini.set_ylabel("Mass (kg)", fontsize=6.0)
        ax_mini.tick_params(axis="y", labelsize=6.0)
        ax.text(49.25, 2.75, "190 mm  \u00b7  TrueType Arial  \u00b7  0.6 pt rules", fontsize=6.0, color=INK_MUTED, ha="center", va="bottom", zorder=4)

        # Card 3 content: preflight checks + live 3-row Normal / Deuteranopia / Grayscale proof strip
        checks = [
            "Exact width & DPI floor",
            "TrueType fonts (0 Type 3)",
            "0 collisions / 0 ASCII leaks",
            "SHA-256 data passport",
        ]
        for idx_c, chk in enumerate(checks):
            cy = 26.8 - idx_c * 3.1
            col_c = accent if idx_c == 2 else "#166534"
            ax.plot([72.3, 73.1, 74.4], [cy - 0.1, cy - 0.9, cy + 0.85], color=col_c, linewidth=1.35, solid_capstyle="round", zorder=5)
            ax.text(75.5, cy, chk, fontsize=6.2, fontweight="bold" if idx_c == 2 else "normal", color=accent if idx_c == 2 else INK_PRIMARY, va="center", ha="left", zorder=4)

        ax.text(72.4, 13.8, "Palette Proof Strip (FIVE)", fontsize=6.2, fontweight="bold", color=INK_PRIMARY, va="center", ha="left", zorder=4)
        strip_modes = [("Normal", None), ("Deutan", "deutan"), ("Gray", "gray")]
        for r_i, (mlbl, mkey) in enumerate(strip_modes):
            ry = 10.6 - r_i * 3.1
            ax.text(72.4, ry + 0.9, mlbl, fontsize=6.0, color=INK_MUTED, va="center", ha="left", zorder=4)
            for c_i, hex_c in enumerate(FIVE):
                fill_c = hex_c if mkey is None else _sim_hex(hex_c, mkey)
                ax.add_patch(Rectangle((80.2 + c_i * 3.5, ry), 2.9, 1.9, facecolor=fill_c, edgecolor="#94a3b8", linewidth=0.35, zorder=4))

        extra = check_figure(fig, prof)
        [pdf, _] = export(fig, out_dir / "after", prof, ["pdf", "png"])

    rep = check(pdf, prof, width="double", colors=[i.fill for i in inks], extra_findings=extra)
    (out_dir / "report.txt").write_text(format_report(rep, pdf.name, "elsevier", "double") + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
