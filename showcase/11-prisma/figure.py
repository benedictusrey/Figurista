from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
import pandas as pd

from figurista.craft import flow_arrow, flow_box
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure, format_report
from figurista.profiles import load_profile
from figurista.style import INK_MUTED, INK_PRIMARY, figure

HERE = Path(__file__).resolve().parent


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(HERE / "data" / "prisma_counts.csv")
    counts = dict(zip(df["stage"], df["n"]))

    fig_b, ax_b = plt.subplots(figsize=(5, 3.8), layout="constrained")
    ax_b.barh(df["stage"], df["n"])
    ax_b.set_title("Corpus screening counts")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("plos")
    [ink] = pick(1, "journal")
    accent = ink.fill

    n_id = int(counts["Records identified (OpenAlex OA)"])
    n_dup = int(counts["Duplicate DOIs removed"])
    n_scr = int(counts["Full-text JATS XML screened"])
    n_lic = int(counts["Excluded: missing/unverified CC BY"])
    n_cand = int(counts["Candidate figures extracted"])
    n_404 = int(counts["Excluded: CDN 404 or <100 px"])
    n_inc = int(counts["Included in Gold Corpus (24 x 10)"])

    with figure(prof, "double", 98, look="journal") as fig:
        ax = fig.add_subplot()
        ax.set_xlim(0, 12)
        ax.set_ylim(0, 8.6)
        ax.axis("off")

        # Vertical left PRISMA 2020 rail aligned pixel-for-pixel with flow box vertical spans (all text >= 8.0 pt for PLOS)
        phases = [
            (6.40, 1.35, "IDENTIFIED", "#e8eef5", INK_PRIMARY),
            (2.40, 3.35, "SCREENING", "#eef2f6", INK_PRIMARY),
            (0.40, 1.35, "INCLUDED", accent, "white"),
        ]
        for y0, h, lbl, bg, tc in phases:
            ax.add_patch(
                FancyBboxPatch(
                    (0.15, y0),
                    0.85,
                    h,
                    boxstyle="round,pad=0.0,rounding_size=0.10",
                    facecolor=bg,
                    edgecolor="none",
                    zorder=2,
                )
            )
            ax.text(0.575, y0 + 0.5 * h, lbl, rotation=90, ha="center", va="center", fontsize=8.0, fontweight="bold", color=tc, zorder=3)

        # Primary flow spine with remaining-share progress track bars showing the -84.5% bottleneck
        b_id = flow_box(ax, 4.05, 7.075, 4.8, 1.35, "Records identified (OpenAlex OA)", f"n = {n_id:,} candidate papers (100%)", facecolor="#ffffff", edgecolor="#3a414d", accent=accent, title_pt=8.4, body_pt=8.0)
        b_scr = flow_box(ax, 4.05, 5.075, 4.8, 1.35, "Full-text JATS XML screened", f"n = {n_scr:,} unique DOIs ({100*n_scr/n_id:.1f}%)", facecolor="#ffffff", edgecolor="#3a414d", accent=accent, title_pt=8.4, body_pt=8.0)
        b_cand = flow_box(ax, 4.05, 3.075, 4.8, 1.35, "Candidate CC BY figures", f"n = {n_cand:,} links ({100*n_cand/n_id:.1f}%)", facecolor="#ffffff", edgecolor="#3a414d", accent=accent, title_pt=8.4, body_pt=8.0)
        b_inc = flow_box(ax, 4.05, 1.075, 4.8, 1.35, "Included Gold Corpus", f"n = {n_inc} figures (13.0% \u00b7 24 \u00d7 10 fields)", facecolor=accent, edgecolor=accent, title_color="white", body_color="white", title_pt=8.6, body_pt=8.0)

        # Proportional remaining-share bar inside bottom margin of the 3 intermediate white boxes
        for bx0, by0, bx1, _by1, frac in [(*b_id, 1.0), (*b_scr, n_scr / n_id), (*b_cand, n_cand / n_id)]:
            ax.add_patch(Rectangle((bx0 + 0.25, by0 + 0.09), 4.30, 0.08, facecolor="#e2e8f0", edgecolor="none", zorder=3))
            ax.add_patch(Rectangle((bx0 + 0.25, by0 + 0.09), 4.30 * frac, 0.08, facecolor=accent, edgecolor="none", zorder=4))

        # Matched exclusion column (right column aligned at identical row centers, height=1.35 matching spine)
        ex_dup = flow_box(ax, 9.5, 7.075, 4.0, 1.35, "Duplicate DOIs removed", f"n = {n_dup:,} (\u2212{100*n_dup/n_id:.1f}%)", facecolor="#faf6f7", edgecolor="#d8c3cc", title_pt=8.0, body_pt=8.0)
        ex_lic = flow_box(ax, 9.5, 5.075, 4.0, 1.35, "Excluded: unverified license", f"n = {n_lic:,} (\u2212{100*n_lic/n_scr:.1f}%)", facecolor="#faf6f7", edgecolor="#d8c3cc", title_pt=8.0, body_pt=8.0)
        ex_404 = flow_box(ax, 9.5, 3.075, 4.0, 1.35, "Excluded: CDN 404 or < 100 px", f"n = {n_404:,} (\u2212{100*n_404/n_cand:.1f}%)", facecolor="#faf6f7", edgecolor="#d8c3cc", title_pt=8.0, body_pt=8.0)

        flow_arrow(ax, (4.05, b_id[1]), (4.05, b_scr[3]), color=INK_PRIMARY, lw=1.2)
        flow_arrow(ax, (4.05, b_scr[1]), (4.05, b_cand[3]), color=INK_PRIMARY, lw=1.2)
        flow_arrow(ax, (4.05, b_cand[1]), (4.05, b_inc[3]), color=accent, lw=1.5)

        flow_arrow(ax, (b_id[2], 7.075), (ex_dup[0], 7.075), color=INK_MUTED, lw=1.0)
        flow_arrow(ax, (b_scr[2], 5.075), (ex_lic[0], 5.075), color=INK_MUTED, lw=1.0)
        flow_arrow(ax, (b_cand[2], 3.075), (ex_404[0], 3.075), color=INK_MUTED, lw=1.0)

        ax.text(
            9.5,
            1.075,
            "Illustrative intermediate screening counts\n\u2192 240 verified CC BY Gold Corpus items",
            ha="center",
            va="center",
            fontsize=8.0,
            color=INK_MUTED,
        )

        extra = check_figure(fig, prof)
        [tiff, _, _] = export(fig, out_dir / "after", prof, ["tiff", "pdf", "png"])

    rep = check(tiff, prof, width="double", colors=[accent, "#faf6f7"], extra_findings=extra)
    (out_dir / "report.txt").write_text(format_report(rep, tiff.name, "plos", "double") + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
