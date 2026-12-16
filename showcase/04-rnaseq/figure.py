from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from figurista.craft import align_panel_labels, callout_label, range_frame, ref_line
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure, format_report
from figurista.profiles import load_profile
from figurista.style import INK_MUTED, INK_PRIMARY, Z_DATA, Z_LABEL, figure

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

    with figure(prof, "double", 90, look="journal") as fig:
        gs = fig.add_gridspec(1, 2, width_ratios=[1.02, 1.28], wspace=0.30)
        ax1 = fig.add_subplot(gs[0])
        gs_r = gs[1].subgridspec(2, 2, height_ratios=[0.075, 1.0], width_ratios=[1.0, 0.055], hspace=0.03, wspace=0.07)
        ax_bar = fig.add_subplot(gs_r[0, 0])
        ax2 = fig.add_subplot(gs_r[1, 0], sharex=ax_bar)
        cax = fig.add_subplot(gs_r[1, 1])

        ax1.scatter(fc[ns], neg_log10[ns], color="#b8bec6", s=8, alpha=0.55, zorder=Z_DATA - 1)
        ax1.scatter(fc[up], neg_log10[up], color=inks[0].fill, marker="^", edgecolor="white", lw=0.25, s=16, alpha=0.9, zorder=Z_DATA + 1)
        ax1.scatter(fc[down], neg_log10[down], color=inks[2].fill, marker="v", edgecolor="white", lw=0.25, s=16, alpha=0.9, zorder=Z_DATA + 1)

        fdr_y = -np.log10(0.05)
        ref_line(ax1, fdr_y, axis="y", span=(-6.0, 6.0), color="#8d96a0", linewidth=0.65)
        ref_line(ax1, 1.0, axis="x", span=(0.0, 6.0), color="#8d96a0", linewidth=0.65)
        ref_line(ax1, -1.0, axis="x", span=(0.0, 6.0), color="#8d96a0", linewidth=0.65)
        ax1.text(0.0, fdr_y + 0.14, "FDR = 0.05", fontsize=6.0, color=INK_MUTED, ha="center", va="bottom", zorder=Z_LABEL)

        ax1.text(0.02, 0.99, f"\u2190 Down ({int(down.sum())})", transform=ax1.transAxes, color=inks[2].stroke, fontsize=6.2, fontweight="bold", va="top", ha="left")
        ax1.text(0.50, 0.99, f"NS ({int(ns.sum())})", transform=ax1.transAxes, color=INK_MUTED, fontsize=6.0, va="top", ha="center")
        ax1.text(0.98, 0.99, f"Up ({int(up.sum())}) \u2192", transform=ax1.transAxes, color=inks[0].stroke, fontsize=6.2, fontweight="bold", va="top", ha="right")

        top_up = de[up].nlargest(2, "log2fc")
        top_sig = de.assign(nl=-np.log10(np.clip(de["padj"], 1e-12, 1.0))).nlargest(2, "nl")
        top_down = de[down].nsmallest(1, "log2fc")
        pick_rows = pd.concat([top_up, top_sig, top_down]).drop_duplicates(subset=["gene"])
        called_genes = set(pick_rows["gene"].astype(str))
        offsets_by_gene = {
            "Probe_5872": (-28, -8),
            "Probe_5868": (8, -14),
            "Probe_4244": (-12, 14),
            "Probe_4354": (-14, -14),
            "Probe_2080": (22, 0),
        }
        for _, r in pick_rows.iterrows():
            yv = -np.log10(max(float(r["padj"]), 1e-12))
            xv = float(r["log2fc"])
            gid = str(r["gene"])
            dx, dy = offsets_by_gene.get(gid, (16, 10))
            if gid == "Probe_5872":
                # Keep cleanly left of x=+1 dashed threshold in open space
                dx, dy = -20, -2
            callout_label(ax1, xv, yv, gid.replace("Probe_", "ID "), dx, dy, color=INK_PRIMARY, fontsize=6.0)

        ax1.set_xticks([-6, -4, -2, 0, 2, 4, 6])
        ax1.set_yticks([0, 1, 2, 3, 4, 5, 6])
        ax1.set_xlim(-6.2, 6.2)
        ax1.set_ylim(-0.2, float(neg_log10.max()) * 1.15)
        ax1.set_xlabel("Mean diff. (Melanoma \u2212 Leukemia)")
        ax1.set_ylabel(r"$-\mathrm{log}_{10}(\mathrm{FDR})$", fontsize=8.8)
        range_frame(ax1, (-6.0, 6.0), (0.0, float(np.ceil(neg_log10.max()))))

        # Panel b: grouped strictly by cohort + split Up/Down block + bolded called probes linking to Panel a
        leuk_idx = [i for i, lb in enumerate(heat["labs"]) if lb == "LEUKEMIA"]
        mel_idx = [i for i, lb in enumerate(heat["labs"]) if lb == "MELANOMA"]
        col_order = leuk_idx + mel_idx
        probe_cols = list(heat.columns[1:])
        raw_mat = heat.iloc[col_order][probe_cols].to_numpy(dtype=float).T
        mat_z = (raw_mat - raw_mat.mean(axis=1, keepdims=True)) / (raw_mat.std(axis=1, keepdims=True) + 1e-6)
        diff_z = mat_z[:, len(leuk_idx) :].mean(axis=1) - mat_z[:, : len(leuk_idx)].mean(axis=1)
        row_order = np.argsort(diff_z)[::-1]
        mat_sorted = mat_z[row_order]
        probes_raw_sorted = [probe_cols[i] for i in row_order]

        n_up_rows = int(np.sum(diff_z[row_order] > 0))
        gap_col = np.full((mat_sorted.shape[0], 1), np.nan)
        mat_cols = np.hstack([mat_sorted[:, : len(leuk_idx)], gap_col, mat_sorted[:, len(leuk_idx) :]])
        gap_row = np.full((1, mat_cols.shape[1]), np.nan)
        mat_plot = np.vstack([mat_cols[:n_up_rows], gap_row, mat_cols[n_up_rows:]])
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
        ypos_probes = list(range(n_up_rows)) + list(range(n_up_rows + 1, mat_plot.shape[0]))
        probes_lbls = [p.replace("Probe_", "ID ") for p in probes_raw_sorted]
        ax2.set_yticks(ypos_probes, probes_lbls, fontsize=6.0)
        for tick_lbl, orig_p in zip(ax2.get_yticklabels(), probes_raw_sorted):
            if orig_p in called_genes:
                tick_lbl.set_fontweight("bold")
                tick_lbl.set_color(inks[0].stroke if diff_z[probe_cols.index(orig_p)] > 0 else inks[2].stroke)

        xticks_pos = list(range(len(leuk_idx))) + list(range(len(leuk_idx) + 1, mat_plot.shape[1]))
        xticks_lbl = [f"L{i+1}" for i in range(len(leuk_idx))] + [f"M{i+1}" for i in range(len(mel_idx))]
        ax2.set_xticks(xticks_pos, xticks_lbl, fontsize=6.0, rotation=0, ha="center")
        ax2.set_xlabel("Grouped NCI-60 cell lines (bold IDs = volcano hits)")
        for s in ax2.spines.values():
            s.set_visible(False)

        cb = fig.colorbar(im, cax=cax)
        cb.outline.set_linewidth(0.5)
        cb.ax.tick_params(labelsize=6.0)
        cb.set_label("Row Z-score", fontsize=6.2)

        align_panel_labels(fig, [ax1, ax_bar], prof)
        extra = check_figure(fig, prof)
        [pdf, _] = export(fig, out_dir / "after", prof, ["pdf", "png"])

    rep = check(pdf, prof, width="double", colors=[inks[0].fill, inks[2].fill], extra_findings=extra)
    (out_dir / "report.txt").write_text(format_report(rep, pdf.name, "pnas", "double") + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
