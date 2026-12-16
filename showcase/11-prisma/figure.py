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

    with figure(prof, "double", 104, look="journal") as fig:
        ax = fig.add_subplot()
        ax.set_xlim(0, 12.2)
        ax.set_ylim(0, 9.0)
        ax.axis("off")

        # Generously padded vertical PRISMA 2020 rail aligned pixel-for-pixel with flow box vertical spans
        phases = [
            (6.60, 1.55, "IDENTIFY", "#e8eef5", INK_PRIMARY),
            (2.40, 3.65, "SCREENING", "#eef2f6", INK_PRIMARY),
            (0.30, 1.55, "INCLUDED", accent, "white"),
        ]
        for y0, h, lbl, bg, tc in phases:
            pill = FancyBboxPatch(
                (0.15, y0),
                0.95,
                h,
                boxstyle="round,pad=0.0,rounding_size=0.12",
                facecolor=bg,
                edgecolor="none",
                zorder=2,
            )
            ax.add_patch(pill)
            t_p = ax.text(0.625, y0 + 0.5 * h, lbl, rotation=90, ha="center", va="center", fontsize=8.0, fontweight="bold", color=tc, zorder=3)
            t_p._figurista_box_patch = pill

        # Primary flow spine with consistent initial-paper denominators (6.5 + 10.0 + 70.5 + 13.0 = 100.0%)
        b_id = flow_box(ax, 4.15, 7.375, 4.85, 1.55, "Records identified (OpenAlex OA)", f"n = {n_id:,} candidate papers (100% initial)", facecolor="#ffffff", edgecolor="#3a414d", accent=accent, title_pt=8.4, body_pt=8.0)
        b_scr = flow_box(ax, 4.15, 5.275, 4.85, 1.55, "Full-text JATS XML screened", f"n = {n_scr:,} unique DOIs ({100*n_scr/n_id:.1f}% initial)", facecolor="#ffffff", edgecolor="#3a414d", accent=accent, title_pt=8.4, body_pt=8.0)
        b_cand = flow_box(ax, 4.15, 3.175, 4.85, 1.55, "Candidate CC BY figures", f"n = {n_cand:,} links ({100*n_cand/n_id:.1f}% initial)", facecolor="#ffffff", edgecolor="#3a414d", accent=accent, title_pt=8.4, body_pt=8.0)
        b_inc = flow_box(ax, 4.15, 1.075, 4.85, 1.55, "Included Gold Corpus", f"n = {n_inc} figures ({100*n_inc/n_id:.1f}% \u00b7 24 \u00d7 10 fields)", facecolor=accent, edgecolor=accent, title_color="white", body_color="white", title_pt=8.6, body_pt=8.0)

        # Proportional remaining-share bar seated with breathing room inside lower box margin
        for bx0, by0, _bx1, _by1, frac in [(*b_id, 1.0), (*b_scr, n_scr / n_id), (*b_cand, n_cand / n_id)]:
            ax.add_patch(Rectangle((bx0 + 0.30, by0 + 0.14), 4.25, 0.08, facecolor="#e2e8f0", edgecolor="none", zorder=3))
            ax.add_patch(Rectangle((bx0 + 0.30, by0 + 0.14), 4.25 * frac, 0.08, facecolor=accent, edgecolor="none", zorder=4))

        # Matched exclusion column using uniform initial-paper denominators (6.5 + 10.0 + 70.5 = 87.0%)
        ex_dup = flow_box(ax, 9.65, 7.375, 4.15, 1.55, "Duplicate DOIs removed", f"n = {n_dup:,} (\u2212{100*n_dup/n_id:.1f}% of initial)", facecolor="#faf6f7", edgecolor="#d8c3cc", title_pt=8.0, body_pt=8.0)
        ex_lic = flow_box(ax, 9.65, 5.275, 4.15, 1.55, "Excluded: unverified license", f"n = {n_lic:,} (\u2212{100*n_lic/n_id:.1f}% of initial)", facecolor="#faf6f7", edgecolor="#d8c3cc", title_pt=8.0, body_pt=8.0)
        ex_404 = flow_box(ax, 9.65, 3.175, 4.15, 1.55, "Excluded: CDN 404 or < 100 px", f"n = {n_404:,} (\u2212{100*n_404/n_id:.1f}% of initial)", facecolor="#faf6f7", edgecolor="#d8c3cc", title_pt=8.0, body_pt=8.0)

        flow_arrow(ax, (4.15, b_id[1]), (4.15, b_scr[3]), color=INK_PRIMARY, lw=1.2)
        flow_arrow(ax, (4.15, b_scr[1]), (4.15, b_cand[3]), color=INK_PRIMARY, lw=1.2)
        flow_arrow(ax, (4.15, b_cand[1]), (4.15, b_inc[3]), color=accent, lw=1.5)

        flow_arrow(ax, (b_id[2], 7.375), (ex_dup[0], 7.375), color=INK_MUTED, lw=1.0)
        flow_arrow(ax, (b_scr[2], 5.275), (ex_lic[0], 5.275), color=INK_MUTED, lw=1.0)
        flow_arrow(ax, (b_cand[2], 3.175), (ex_404[0], 3.175), color=INK_MUTED, lw=1.0)

        ax.plot([7.65, 7.65], [0.55, 1.60], color="#cbd5e1", lw=1.8, zorder=3)
        ax.text(
            7.85,
            1.075,
            "Illustrative intermediate screening counts\n\u2192 240 verified CC BY Gold Corpus items",
            ha="left",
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
