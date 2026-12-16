from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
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
    inks = pick(2, "journal")
    accent = inks[0].fill

    n_id = int(counts["Records identified (OpenAlex OA)"])
    n_dup = int(counts["Duplicate DOIs removed"])
    n_scr = int(counts["Full-text JATS XML screened"])
    n_lic = int(counts["Excluded: missing/unverified CC BY"])
    n_cand = int(counts["Candidate figures extracted"])
    n_404 = int(counts["Excluded: CDN 404 or <100 px"])
    n_inc = int(counts["Included in Gold Corpus (24 x 10)"])

    with figure(prof, "double", 96, look="journal") as fig:
        ax = fig.add_subplot()
        ax.set_xlim(0, 12)
        ax.set_ylim(0, 8.3)
        ax.axis("off")

        # Vertical left PRISMA 2020 phase rail
        phases = [
            (5.95, 2.05, "IDENTIFICATION", "#e8eef5", INK_PRIMARY, 6.4),
            (2.25, 3.50, "SCREENING", "#eef2f6", INK_PRIMARY, 7.6),
            (0.30, 1.65, "INCLUDED", accent, "white", 7.6),
        ]
        for y0, h, lbl, bg, tc, pt in phases:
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
            ax.text(0.57, y0 + h / 2, lbl, rotation=90, ha="center", va="center", fontsize=pt, fontweight="bold", color=tc, zorder=3)

        # Primary flow spine (left column centered at x=4.05, width=4.8)
        b_id = flow_box(ax, 4.05, 7.0, 4.8, 1.35, "Records identified (OpenAlex OA)", f"n = {n_id:,} candidate papers", facecolor="#ffffff", edgecolor="#3a414d", accent=accent, title_pt=8.4, body_pt=8.0)
        b_scr = flow_box(ax, 4.05, 5.0, 4.8, 1.35, "Full-text JATS XML screened", f"n = {n_scr:,} unique DOIs", facecolor="#ffffff", edgecolor="#3a414d", accent=accent, title_pt=8.4, body_pt=8.0)
        b_cand = flow_box(ax, 4.05, 3.0, 4.8, 1.35, "Candidate CC BY figures", f"n = {n_cand:,} extracted links", facecolor="#ffffff", edgecolor="#3a414d", accent=accent, title_pt=8.4, body_pt=8.0)
        b_inc = flow_box(ax, 4.05, 1.05, 4.8, 1.35, "Included Gold Corpus", f"n = {n_inc} figures (24 \u00d7 10 fields)", facecolor=accent, edgecolor=accent, title_color="white", body_color="white", title_pt=8.6, body_pt=8.0)

        # Exclusion column (right column centered at x=9.5, narrower width=4.0, light fill)
        ex_dup = flow_box(ax, 9.5, 7.0, 4.0, 1.15, "Duplicate DOIs removed", f"n = {n_dup:,} (\u2212{100*n_dup/n_id:.1f}%)", facecolor="#f8f9fa", edgecolor="#cbd5e1", title_pt=8.0, body_pt=8.0)
        ex_lic = flow_box(ax, 9.5, 5.0, 4.0, 1.15, "Excluded: unverified licence", f"n = {n_lic:,} (\u2212{100*n_lic/n_scr:.1f}%)", facecolor="#f8f9fa", edgecolor="#cbd5e1", title_pt=8.0, body_pt=8.0)
        ex_404 = flow_box(ax, 9.5, 3.0, 4.0, 1.15, "Excluded: CDN 404 or < 100 px", f"n = {n_404:,} (\u2212{100*n_404/n_cand:.1f}%)", facecolor="#f8f9fa", edgecolor="#cbd5e1", title_pt=8.0, body_pt=8.0)

        # Exact border-flush arrows (zero wall penetration)
        flow_arrow(ax, (4.05, b_id[1]), (4.05, b_scr[3]), color=INK_PRIMARY, lw=1.2)
        flow_arrow(ax, (4.05, b_scr[1]), (4.05, b_cand[3]), color=INK_PRIMARY, lw=1.2)
        flow_arrow(ax, (4.05, b_cand[1]), (4.05, b_inc[3]), color=accent, lw=1.3)

        flow_arrow(ax, (b_id[2], 7.0), (ex_dup[0], 7.0), color=INK_MUTED, lw=1.0)
        flow_arrow(ax, (b_scr[2], 5.0), (ex_lic[0], 5.0), color=INK_MUTED, lw=1.0)
        flow_arrow(ax, (b_cand[2], 3.0), (ex_404[0], 3.0), color=INK_MUTED, lw=1.0)

        ax.text(
            9.5,
            1.05,
            "Illustrative intermediate screening counts\n\u2192 verified 240 CC BY Gold Corpus items",
            ha="center",
            va="center",
            fontsize=8.0,
            color=INK_MUTED,
        )

        extra = check_figure(fig, prof)
        [tiff, _, _] = export(fig, out_dir / "after", prof, ["tiff", "pdf", "png"])

    rep = check(tiff, prof, width="double", colors=[accent, "#f8f9fa"], extra_findings=extra)
    (out_dir / "report.txt").write_text(format_report(rep, tiff.name, "plos", "double") + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
