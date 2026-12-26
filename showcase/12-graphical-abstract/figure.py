from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle
import pandas as pd

from figurista.craft import aligned_table, flow_arrow, raincloud, range_frame, sig_bracket
from figurista.export import export
from figurista.palette import FIVE, audit, pick, simulate_hex
from figurista.preflight import check, check_figure, format_report
from figurista.profiles import load_profile
from figurista.style import INK_MUTED, INK_PRIMARY, figure
from figurista.typography import balance_headline, smart_typo

HERE = Path(__file__).resolve().parent


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(HERE / "data" / "penguins.csv").dropna(subset=["species", "body_mass_g", "flipper_length_mm"])
    species = ["Adelie", "Chinstrap", "Gentoo"]

    fig_b, ax_b = plt.subplots(figsize=(5.5, 2.5), layout="constrained")
    ax_b.text(0.5, 0.5, "Penguins -> Plot", ha="center", va="center", fontsize=14)
    ax_b.axis("off")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("elsevier")
    inks = pick(3, "journal")
    accent = inks[0].fill
    pa = audit(FIVE)

    # 190 mm x 76 mm at 500 dpi -> 3740 x 1496 px (>= 1328 x 531 px Elsevier GA minimum)
    with figure(prof, "double", 76, look="journal") as fig:
        fig.set_layout_engine(None)
        fig.patch.set_facecolor("#faf8f5")
        ax = fig.add_axes([0.015, 0.03, 0.97, 0.94])
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 42)
        ax.axis("off")

        # Refined editorial masthead (warm paper + thin burgundy bar + crisp hierarchy)
        ax.plot([0.5, 7.0], [41.2, 41.2], color=accent, lw=2.4, solid_capstyle="butt", zorder=3)
        ax.text(0.5, 39.2, "FIGURISTA  \u00b7  Graphical Abstract Architecture", color=INK_PRIMARY, fontsize=8.4, fontweight="bold", va="center", ha="left", zorder=3)
        ax.text(0.5, 36.6, "From raw experiment to journal-compliant visual proof in deterministic Python", color=INK_MUTED, fontsize=6.6, va="center", ha="left", zorder=3)
        ax.text(99.5, 39.2, "Code-only  \u00b7  Verified journal specs  \u00b7  Zero AI generation", color=INK_MUTED, fontsize=6.3, va="center", ha="right", zorder=3)
        ax.plot([0.5, 99.5], [34.8, 34.8], color="#e2e8f0", lw=0.75, zorder=2)

        # Three balanced stage cards cleanly anchored below editorial header
        cards = [
            (0.5, 1.5, 25.8, 31.8, "1", "Data & Claim", "#ffffff"),
            (29.2, 1.5, 40.6, 31.8, "2", "Code-Drawn Figure", "#ffffff"),
            (72.7, 1.5, 26.8, 31.8, "3", "Preflight & Proof", "#ffffff"),
        ]
        for x0, y0, w, h, num, heading, fc in cards:
            ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0.0,rounding_size=0.9", facecolor=fc, edgecolor="#cbd5e1", linewidth=0.9, zorder=1))
            ax.add_patch(Circle((x0 + 2.2, y0 + h - 2.6), 1.30, facecolor=accent, edgecolor="none", zorder=3))
            ax.text(x0 + 2.2, y0 + h - 2.6, num, color="white", fontsize=6.6, fontweight="bold", ha="center", va="center", zorder=4)
            ax.text(x0 + 4.4, y0 + h - 2.6, heading, color=INK_PRIMARY, fontsize=7.6, fontweight="bold", ha="left", va="center", zorder=4)

        # Labelled pipeline arrows bridging Card 1 -> Card 2 -> Card 3
        flow_arrow(ax, (26.3, 17.4), (29.2, 17.4), color=accent, lw=1.4, mutation_scale=10)
        flow_arrow(ax, (69.8, 17.4), (72.7, 17.4), color=accent, lw=1.4, mutation_scale=10)

        # Card 1: Consistent kg table + crisp tight Claim callout (no wasted void)
        ax.add_patch(FancyBboxPatch((1.7, 13.5), 23.4, 14.2, boxstyle="round,pad=0.0,rounding_size=0.5", facecolor="#fafbfd", edgecolor="#e2e8f0", linewidth=0.7, zorder=2))
        ax_tbl = fig.add_axes([0.035, 0.335, 0.218, 0.295])
        ax_tbl.patch.set_alpha(0.0)
        summary_rows = []
        for sp in species:
            sub_sp = df[df["species"] == sp]
            summary_rows.append([
                f"{sp} ({len(sub_sp)})",
                f"{sub_sp['flipper_length_mm'].mean():.0f}",
                f"{sub_sp['body_mass_g'].mean() / 1000.0:.2f}",
            ])
        aligned_table(
            ax_tbl,
            headers=["Species (n)", "Flipper\n(mm)", "Mass\n(kg)"],
            rows=summary_rows,
            y_top=0.95,
            fontsize=6.0,
            zebra=True,
            auto_layout=True,
        )

        ax.add_patch(FancyBboxPatch((1.7, 3.0), 23.4, 8.8, boxstyle="round,pad=0.0,rounding_size=0.5", facecolor="#f4ecf1", edgecolor="none", zorder=2))
        ax.text(2.9, 10.6, f"Claim (Palmer Penguins, n = {len(df)})", fontsize=6.2, fontweight="bold", color=accent, va="top", ha="left", zorder=3)
        delta_kg = (df.loc[df["species"] == "Gentoo", "body_mass_g"].mean() - df.loc[df["species"].isin(["Adelie", "Chinstrap"]), "body_mass_g"].mean()) / 1000.0
        delta_adelie_kg = (df.loc[df["species"] == "Gentoo", "body_mass_g"].mean() - df.loc[df["species"] == "Adelie", "body_mass_g"].mean()) / 1000.0
        claim_body = balance_headline(
            smart_typo(f"Gentoo are +{delta_kg:.2f} kg heavier than Adelie & Chinstrap (CC0)."),
            max_chars=36,
            max_lines=2,
        )
        ax.text(2.9, 7.6, claim_body, fontsize=6.0, color=INK_PRIMARY, va="top", ha="left", zorder=3)

        # Card 2: Raincloud with uniform 2.5-6.5 kg ticks + cleanly grounded Adelie-to-Gentoo bracket
        ax_mini = fig.add_axes([0.365, 0.245, 0.295, 0.405])
        ax_mini.patch.set_facecolor("#ffffff")
        groups = [df.loc[df["species"] == sp, "body_mass_g"].to_numpy() / 1000.0 for sp in species]
        raincloud(ax_mini, groups, [0, 1, 2], inks, width=0.33, summary="mean_sd", point_size=5.0)
        sig_bracket(ax_mini, 0.0, 2.0, 6.62, f"+{delta_adelie_kg:.2f} kg vs. Adelie", height=0.14, fontsize=6.0)
        ax_mini.set_xticks([0, 1, 2], ["Adelie", "Chinstrap", "Gentoo"], fontsize=6.0)
        ax_mini.set_yticks([2.5, 3.5, 4.5, 5.5, 6.5])
        ax_mini.set_ylim(2.4, 7.25)
        ax_mini.set_ylabel("Mass (kg)", fontsize=6.0)
        ax_mini.tick_params(axis="y", labelsize=6.0)
        range_frame(ax_mini, None, (2.5, 6.5))
        ax.text(49.5, 2.95, "Elsevier 190 mm  \u00b7  TrueType Arial  \u00b7  0.6 pt rules", fontsize=6.0, color=INK_MUTED, ha="center", va="bottom", zorder=4)

        # Card 3: Crisp check badges + clear scientific verification + quantified proof strip
        checks = [
            ("Exact column width & DPI", False),
            ("TrueType embedded fonts", False),
            ("Zero overlaps & true Unicode", True),
            ("SHA-256 data passport", False),
        ]
        for idx_c, (chk, emph) in enumerate(checks):
            cy = 26.2 - idx_c * 3.0
            ax.add_patch(Circle((74.6, cy), 0.72, facecolor="#dcfce7", edgecolor="#166534", linewidth=0.55, zorder=4))
            ax.plot([74.22, 74.50, 74.98], [cy - 0.04, cy - 0.30, cy + 0.30], color="#166534", linewidth=1.05, solid_capstyle="round", zorder=5)
            ax.text(76.1, cy, chk, fontsize=6.1, fontweight="bold" if emph else "normal", color=accent if emph else INK_PRIMARY, va="center", ha="left", zorder=4)

        ax.text(73.8, 13.8, f"CVD & Gray Proof (\u0394E = {pa.min_delta_e:.1f}, \u0394L* = {pa.min_delta_l:.1f})", fontsize=6.0, fontweight="bold", color=INK_PRIMARY, va="center", ha="left", zorder=4)
        strip_modes = [("Normal", None), ("Deutan", "deutan"), ("Gray", "gray")]
        for r_i, (mlbl, mkey) in enumerate(strip_modes):
            ry = 10.6 - r_i * 3.1
            ax.text(73.8, ry + 0.95, mlbl, fontsize=6.0, color=INK_MUTED, va="center", ha="left", zorder=4)
            for c_i, hex_c in enumerate(FIVE):
                fill_c = hex_c if mkey is None else simulate_hex(hex_c, mkey)
                ax.add_patch(Rectangle((80.8 + c_i * 3.15, ry), 2.55, 1.9, facecolor=fill_c, edgecolor="#94a3b8", linewidth=0.35, zorder=4))

        extra = check_figure(fig, prof)
        [pdf, jpg, _png] = export(fig, out_dir / "after", prof, ["pdf", "jpg", "png"])

    rep_pdf = check(pdf, prof, width="double", colors=[i.fill for i in inks], extra_findings=extra)
    rep_jpg = check(jpg, prof, width="graphical_abstract", colors=[i.fill for i in inks])
    combined = (
        format_report(rep_pdf, pdf.name, "elsevier", "double")
        + "\n"
        + format_report(rep_jpg, jpg.name, "elsevier", "graphical_abstract")
        + "\n"
    )
    (out_dir / "report.txt").write_text(combined, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
