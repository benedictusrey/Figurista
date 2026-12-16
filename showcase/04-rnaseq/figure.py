from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from figurista.craft import callout_label, range_frame
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure, format_report
from figurista.profiles import load_profile
from figurista.style import INK_MUTED, INK_PRIMARY, figure, panel_label

HERE = Path(__file__).resolve().parent


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    de = pd.read_csv(HERE / "data" / "nci60_de.csv")
    heat = pd.read_csv(HERE / "data" / "nci60_top_heatmap.csv")

    neg_log10 = -np.log10(np.clip(de["padj"].to_numpy(), 1e-12, 1.0))
    fc = de["log2fc"].to_numpy()

    fig_b, ax_b = plt.subplots(figsize=(5, 4), layout="constrained")
    ax_b.scatter(fc, neg_log10, s=8, alpha=0.6)
    ax_b.set_xlabel("log2FC")
    ax_b.set_ylabel("-log10(padj)")
    ax_b.set_title("Melanoma vs Leukemia DE")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("pnas")
    inks = pick(3, "journal")
    up = (de["padj"] < 0.05) & (de["log2fc"] >= 1.0)
    down = (de["padj"] < 0.05) & (de["log2fc"] <= -1.0)
    ns = ~(up | down)

    with figure(prof, "double", 92, look="journal") as fig:
        gs = fig.add_gridspec(1, 2, width_ratios=[1.05, 1.25], wspace=0.34)
        ax1 = fig.add_subplot(gs[0])
        gs_r = gs[1].subgridspec(2, 1, height_ratios=[0.08, 1.0], hspace=0.03)
        ax_bar = fig.add_subplot(gs_r[0])
        ax2 = fig.add_subplot(gs_r[1], sharex=ax_bar)

        ax1.scatter(fc[ns], neg_log10[ns], color="#b8bec6", s=8, alpha=0.55, zorder=2)
        ax1.scatter(fc[up], neg_log10[up], color=inks[0].fill, marker="^", edgecolor="white", lw=0.25, s=16, alpha=0.9, zorder=4)
        ax1.scatter(fc[down], neg_log10[down], color=inks[2].fill, marker="v", edgecolor="white", lw=0.25, s=16, alpha=0.9, zorder=4)

        fdr_y = -np.log10(0.05)
        ax1.axhline(fdr_y, color="#8d96a0", linestyle="--", linewidth=0.65)
        ax1.axvline(1.0, color="#8d96a0", linestyle="--", linewidth=0.65)
        ax1.axvline(-1.0, color="#8d96a0", linestyle="--", linewidth=0.65)
        ax1.text(
            0.0,
            fdr_y + 0.14,
            "FDR = 0.05",
            fontsize=6.0,
            color=INK_MUTED,
            ha="center",
            va="bottom",
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.6},
        )

        ax1.text(0.03, 0.97, f"\u2190 Down ({int(down.sum())})", transform=ax1.transAxes, color=inks[2].stroke, fontsize=6.5, fontweight="bold", va="top", ha="left")
        ax1.text(0.97, 0.97, f"Up ({int(up.sum())}) \u2192", transform=ax1.transAxes, color=inks[0].stroke, fontsize=6.5, fontweight="bold", va="top", ha="right")
        ax1.text(0.50, 0.04, f"NS ({int(ns.sum())})", transform=ax1.transAxes, color=INK_MUTED, fontsize=6.0, va="bottom", ha="center")

        # Carefully spaced top extreme markers so leaders never cross
        top_up = de[up].nlargest(2, "log2fc")
        top_sig = de.assign(nl=-np.log10(np.clip(de["padj"], 1e-12, 1.0))).nlargest(2, "nl")
        top_down = de[down].nsmallest(1, "log2fc")
        pick_rows = pd.concat([top_up, top_sig, top_down]).drop_duplicates(subset=["gene"])
        offsets_by_gene = {
            "Probe_4354": (10, -10),
            "Probe_4244": (10, 12),
            "Probe_5872": (-24, 10),
            "Probe_5868": (8, -18),
            "Probe_2080": (20, 0),
        }
        for idx_hit, (_, r) in enumerate(pick_rows.iterrows()):
            yv = -np.log10(max(float(r["padj"]), 1e-12))
            xv = float(r["log2fc"])
            gene_id = str(r["gene"])
            lbl = gene_id.replace("Probe_", "ID ")
            dx, dy = offsets_by_gene.get(gene_id, (18 if xv < 0 else -22, 10 if idx_hit % 2 == 0 else -10))
            callout_label(ax1, xv, yv, lbl, dx, dy, color=INK_PRIMARY, fontsize=6.0)

        ax1.set_xticks([-6, -4, -2, 0, 2, 4, 6])
        ax1.set_yticks([0, 1, 2, 3, 4, 5, 6])
        ax1.set_xlim(-6.4, 7.4)
        ax1.set_ylim(-0.2, float(neg_log10.max()) * 1.15)
        ax1.set_xlabel("Mean diff. (Melanoma \u2212 Leukemia)")
        ax1.set_ylabel(r"$-\mathrm{log}_{10}(\mathrm{FDR})$", fontsize=8.8)
        range_frame(ax1, (-6.0, 6.0), (0.0, float(np.ceil(neg_log10.max()))))
        panel_label(ax1, 0, prof, x_pt=-22.0, y_pt=4.0)

        # Panel b: grouped strictly by sample cohort (Leukemia then Melanoma) and up/down block
        leuk_idx = [i for i, lb in enumerate(heat["labs"]) if lb == "LEUKEMIA"]
        mel_idx = [i for i, lb in enumerate(heat["labs"]) if lb == "MELANOMA"]
        col_order = leuk_idx + mel_idx
        probe_cols = list(heat.columns[1:])
        raw_mat = heat.iloc[col_order][probe_cols].to_numpy(dtype=float).T
        mat_z = (raw_mat - raw_mat.mean(axis=1, keepdims=True)) / (raw_mat.std(axis=1, keepdims=True) + 1e-6)
        diff_z = mat_z[:, len(leuk_idx) :].mean(axis=1) - mat_z[:, : len(leuk_idx)].mean(axis=1)
        row_order = np.argsort(diff_z)[::-1]
        mat_sorted = mat_z[row_order]
        probes_sorted = [probe_cols[i].replace("Probe_", "ID ") for i in row_order]

        gap_col = np.full((mat_sorted.shape[0], 1), np.nan)
        mat_plot = np.hstack([mat_sorted[:, : len(leuk_idx)], gap_col, mat_sorted[:, len(leuk_idx) :]])
        cmap = plt.get_cmap("PuOr").copy()
        cmap.set_bad("#ffffff")

        ax_bar.set_xlim(-0.5, mat_plot.shape[1] - 0.5)
        ax_bar.set_ylim(0, 1)
        ax_bar.add_patch(plt.Rectangle((-0.5, 0), len(leuk_idx), 1, facecolor=inks[2].fill))
        ax_bar.add_patch(plt.Rectangle((len(leuk_idx) + 0.5, 0), len(mel_idx), 1, facecolor=inks[0].fill))
        ax_bar.text((len(leuk_idx) - 1) / 2.0, 0.5, f"Leukemia (n={len(leuk_idx)})", color="white", fontsize=6.0, fontweight="bold", ha="center", va="center")
        ax_bar.text(len(leuk_idx) + 1 + (len(mel_idx) - 1) / 2.0, 0.5, f"Melanoma (n={len(mel_idx)})", color="white", fontsize=6.0, fontweight="bold", ha="center", va="center")
        ax_bar.axis("off")

        im = ax2.imshow(mat_plot, aspect="auto", cmap=cmap, vmin=-2.2, vmax=2.2)
        ax2.set_yticks(range(len(probes_sorted)), probes_sorted, fontsize=6.0)
        xticks_pos = list(range(len(leuk_idx))) + list(range(len(leuk_idx) + 1, mat_plot.shape[1]))
        xticks_lbl = [f"L{i+1}" for i in range(len(leuk_idx))] + [f"M{i+1}" for i in range(len(mel_idx))]
        ax2.set_xticks(xticks_pos, xticks_lbl, fontsize=6.0, rotation=45, ha="right")
        ax2.set_xlabel("Grouped NCI-60 cell lines")
        for s in ax2.spines.values():
            s.set_visible(False)

        cb = fig.colorbar(im, ax=ax2, fraction=0.045, pad=0.04)
        cb.outline.set_linewidth(0.5)
        cb.ax.tick_params(labelsize=6.0)
        cb.set_label("Row Z-score", fontsize=6.2)
        panel_label(ax_bar, 1, prof, x_pt=-22.0, y_pt=2.0)

        extra = check_figure(fig, prof)
        [pdf, _] = export(fig, out_dir / "after", prof, ["pdf", "png"])

    rep = check(pdf, prof, width="double", colors=[inks[0].fill, inks[2].fill], extra_findings=extra)
    (out_dir / "report.txt").write_text(format_report(rep, pdf.name, "pnas", "double") + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
