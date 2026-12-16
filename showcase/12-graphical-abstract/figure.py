from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle
import pandas as pd

from figurista.craft import aligned_table, flow_arrow, raincloud
from figurista.export import export
from figurista.palette import FIVE, pick, simulate_hex
from figurista.preflight import check, check_figure, format_report
from figurista.profiles import load_profile
from figurista.style import INK_MUTED, INK_PRIMARY, Z_BAND, Z_DATA, Z_LABEL, figure

HERE = Path(__file__).resolve().parent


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
        ax = fig.add_axes([0.015, 0.03, 0.97, 0.94])
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 42)
        ax.axis("off")

        # Top masthead strip
        ax.add_patch(FancyBboxPatch((0.5, 36.2), 99.0, 5.2, boxstyle="round,pad=0.0,rounding_size=0.6", facecolor="#181c24", edgecolor="none", zorder=2))
        ax.text(2.4, 38.8, "FIGURISTA  |  Deterministic Research Graphics & Preflight Engine", color="white", fontsize=7.5, fontweight="bold", va="center", ha="left", zorder=3)
        ax.text(97.6, 38.8, "Code-only  \u00b7  Zero AI generation  \u00b7  Verified journal specs", color="#d1d5db", fontsize=6.5, va="center", ha="right", zorder=3)

        # Three aligned stage cards (26 / 41 / 28 proportions giving Card 2 generous left axis gutter)
        cards = [
            (0.5, 2.0, 26.0, 31.8, "1", "Data & Claim", "#f8f9fa"),
            (29.0, 2.0, 40.5, 31.8, "2", "Code-Drawn Figure", "#ffffff"),
            (72.0, 2.0, 27.5, 31.8, "3", "Preflight & Proof", "#f8f9fa"),
        ]
        for x0, y0, w, h, num, heading, fc in cards:
            ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0.0,rounding_size=1.0", facecolor=fc, edgecolor="#cbd5e1", linewidth=0.9, zorder=1))
            ax.add_patch(Circle((x0 + 2.2, y0 + h - 2.6), 1.35, facecolor=accent, edgecolor="none", zorder=3))
            ax.text(x0 + 2.2, y0 + h - 2.6, num, color="white", fontsize=6.8, fontweight="bold", ha="center", va="center", zorder=4)
            ax.text(x0 + 4.5, y0 + h - 2.6, heading, color=INK_PRIMARY, fontsize=7.8, fontweight="bold", ha="left", va="center", zorder=4)

        flow_arrow(ax, (26.5, 17.9), (29.0, 17.9), color=accent, lw=1.4, mutation_scale=10)
        flow_arrow(ax, (69.5, 17.9), (72.0, 17.9), color=accent, lw=1.4, mutation_scale=10)

        # Card 1: Clean aligned proportional table + balanced Claim box (exact sample means matching showcase 01)
        ax.add_patch(FancyBboxPatch((1.8, 15.0), 23.4, 13.0, boxstyle="round,pad=0.0,rounding_size=0.5", facecolor="white", edgecolor="#e2e8f0", linewidth=0.7, zorder=2))
        ax_tbl = fig.add_axes([0.036, 0.365, 0.218, 0.285])
        ax_tbl.patch.set_alpha(0.0)
        summary_rows = []
        for sp in species:
            sub_sp = df[df["species"] == sp]
            summary_rows.append([
                f"{sp} ({len(sub_sp)})",
                f"{sub_sp['flipper_length_mm'].mean():.0f}",
                f"{sub_sp['body_mass_g'].mean():,.0f}",
            ])
        aligned_table(
            ax_tbl,
            headers=["Species (n)", "Flipper (mm)", "Mean (g)"],
            rows=summary_rows,
            col_x=[0.02, 0.67, 0.98],
            col_ha=["left", "right", "right"],
            y_top=0.94,
            row_h=0.22,
            fontsize=5.9,
            zebra=True,
        )

        ax.add_patch(FancyBboxPatch((1.8, 3.6), 23.4, 9.6, boxstyle="round,pad=0.0,rounding_size=0.5", facecolor="#f4ecf1", edgecolor="none", zorder=2))
        ax.text(3.0, 11.4, f"Claim (Palmer Penguins, n = {len(df)})", fontsize=6.2, fontweight="bold", color=accent, va="top", ha="left", zorder=3)
        delta_kg = (df.loc[df["species"] == "Gentoo", "body_mass_g"].mean() - df.loc[df["species"].isin(["Adelie", "Chinstrap"]), "body_mass_g"].mean()) / 1000.0
        ax.text(3.0, 8.2, f"Gentoo average +{delta_kg:.2f} kg heavier\nthan Adelie & Chinstrap (CC0).", fontsize=6.0, color=INK_PRIMARY, va="top", ha="left", zorder=3)

        # Card 2: Embedded Matplotlib raincloud mini-plot with ample left margin for y-label
        ax_mini = fig.add_axes([0.365, 0.225, 0.295, 0.435])
        groups = [df.loc[df["species"] == sp, "body_mass_g"].to_numpy() / 1000.0 for sp in species]
        raincloud(ax_mini, groups, [0, 1, 2], inks, width=0.33, summary="mean_sd", point_size=5.0)
        ax_mini.set_xticks([0, 1, 2], ["Adelie", "Chinstrap", "Gentoo"], fontsize=6.0)
        ax_mini.set_yticks([3, 4, 5, 6])
        ax_mini.set_ylabel("Mass (kg)", fontsize=6.0)
        ax_mini.tick_params(axis="y", labelsize=6.0)
        ax.text(49.25, 3.1, "190 mm  \u00b7  TrueType Arial  \u00b7  0.6 pt rules", fontsize=6.0, color=INK_MUTED, ha="center", va="bottom", zorder=4)

        # Card 3: Consistent emerald green checkmarks + 3-row CVD/gray strip via public simulate_hex
        checks = [
            ("Exact width & DPI floor", False),
            ("TrueType fonts (0 Type 3)", False),
            ("0 collisions / 0 ASCII leaks", True),
            ("SHA-256 data passport", False),
        ]
        for idx_c, (chk, emph) in enumerate(checks):
            cy = 26.8 - idx_c * 3.1
            ax.plot([73.6, 74.4, 75.7], [cy - 0.1, cy - 0.9, cy + 0.85], color="#166534", linewidth=1.35, solid_capstyle="round", zorder=5)
            ax.text(76.8, cy, chk, fontsize=6.2, fontweight="bold" if emph else "normal", color=accent if emph else INK_PRIMARY, va="center", ha="left", zorder=4)

        ax.text(73.6, 13.8, "Palette Proof Strip (FIVE)", fontsize=6.2, fontweight="bold", color=INK_PRIMARY, va="center", ha="left", zorder=4)
        strip_modes = [("Normal", None), ("Deutan", "deutan"), ("Gray", "gray")]
        for r_i, (mlbl, mkey) in enumerate(strip_modes):
            ry = 10.6 - r_i * 3.1
            ax.text(73.6, ry + 0.95, mlbl, fontsize=6.0, color=INK_MUTED, va="center", ha="left", zorder=4)
            for c_i, hex_c in enumerate(FIVE):
                fill_c = hex_c if mkey is None else simulate_hex(hex_c, mkey)
                ax.add_patch(Rectangle((81.0 + c_i * 3.4, ry), 2.8, 1.9, facecolor=fill_c, edgecolor="#94a3b8", linewidth=0.35, zorder=4))

        extra = check_figure(fig, prof)
        [pdf, png] = export(fig, out_dir / "after", prof, ["pdf", "png"])

    rep_pdf = check(pdf, prof, width="double", colors=[i.fill for i in inks], extra_findings=extra)
    rep_png = check(png, prof, width="graphical_abstract", colors=[i.fill for i in inks])
    combined = (
        format_report(rep_pdf, pdf.name, "elsevier", "double")
        + "\n"
        + format_report(rep_png, png.name, "elsevier", "graphical_abstract")
        + "\n"
    )
    (out_dir / "report.txt").write_text(combined, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
