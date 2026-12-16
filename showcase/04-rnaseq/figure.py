from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check
from figurista.profiles import load_profile
from figurista.style import figure, panel_label

HERE = Path(__file__).resolve().parent


def _write_report(out_dir: Path, target: Path, journal: str, width: str, colors: list[str]) -> None:
    prof = load_profile(journal)
    rep = check(target, prof, width=width, colors=colors)
    status = "PASS" if rep.passed else "FAIL"
    lines = [f"Figurista preflight: {status} | file={target.name} | journal={journal} | width={width}"]
    for f in rep.findings:
        lines.append(f"  [{f.level.upper():7s}] {f.id}: {f.message} (measured={f.measured}, required={f.required})")
    (out_dir / "report.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    de = pd.read_csv(HERE / "data" / "nci60_de.csv")
    heat = pd.read_csv(HERE / "data" / "nci60_top_heatmap.csv")

    neg_log10 = -np.log10(np.clip(de["padj"].to_numpy(), 1e-12, 1.0))
    fc = de["log2fc"].to_numpy()

    fig_b, ax_b = plt.subplots(figsize=(5, 4))
    ax_b.scatter(fc, neg_log10, s=8, alpha=0.6)
    ax_b.set_xlabel("log2FC")
    ax_b.set_ylabel("-log10(padj)")
    ax_b.set_title("Melanoma vs Leukemia DE")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("pnas")
    inks = pick(3, "colorful")
    up = (de["padj"] < 0.05) & (de["log2fc"] >= 1.0)
    down = (de["padj"] < 0.05) & (de["log2fc"] <= -1.0)
    ns = ~(up | down)

    with figure(prof, "double", 82, look="colorful") as fig:
        gs = fig.add_gridspec(1, 2, width_ratios=[1.15, 1.15], wspace=0.38)
        ax1 = fig.add_subplot(gs[0])
        ax2 = fig.add_subplot(gs[1])

        ax1.scatter(fc[ns], neg_log10[ns], color="#acacac", s=8, alpha=0.6, label=f"NS ({int(ns.sum())})")
        ax1.scatter(fc[up], neg_log10[up], color=inks[0].fill, marker="^", s=12, alpha=0.85, label=f"Up ({int(up.sum())})")
        ax1.scatter(fc[down], neg_log10[down], color=inks[2].fill, marker="v", s=12, alpha=0.85, label=f"Down ({int(down.sum())})")
        ax1.axhline(-np.log10(0.05), color="#535353", linestyle="--", linewidth=0.7)
        ax1.axvline(1.0, color="#535353", linestyle="--", linewidth=0.7)
        ax1.axvline(-1.0, color="#535353", linestyle="--", linewidth=0.7)
        top_hits = de.assign(score=neg_log10 * np.abs(fc)).nlargest(5, "score")
        for _, r in top_hits.iterrows():
            y_v = -np.log10(max(float(r["padj"]), 1e-12))
            ax1.text(float(r["log2fc"]), y_v + 0.12, str(r["gene"]), fontsize=6, ha="center")
        ax1.set_xlabel("Expression diff. (Melanoma - Leukemia)")
        ax1.set_ylabel("-log10(FDR)")
        ax1.legend(frameon=False, loc="upper left", fontsize=6)
        panel_label(ax1, 0, prof)

        mat = heat.drop(columns=["labs"]).to_numpy(dtype=float).T
        mat_z = (mat - mat.mean(axis=1, keepdims=True)) / (mat.std(axis=1, keepdims=True) + 1e-6)
        im = ax2.imshow(mat_z, aspect="auto", cmap="PuOr", vmin=-2.2, vmax=2.2)
        ax2.set_yticks(range(len(heat.columns) - 1), heat.columns[1:], fontsize=6)
        ax2.set_xticks(range(len(heat)), [f"{'M' if lb=='MELANOMA' else 'L'}{i+1}" for i, lb in enumerate(heat["labs"])], fontsize=6)
        ax2.set_xlabel("Cell lines (M=Melanoma n=8, L=Leukemia n=6)")
        cb = fig.colorbar(im, ax=ax2, fraction=0.045, pad=0.04)
        cb.set_label("Z-score", fontsize=6.5)
        panel_label(ax2, 1, prof)

        export(fig, out_dir / "after", prof, ["pdf", "png"])

    _write_report(out_dir, out_dir / "after.pdf", "pnas", "double", [inks[0].fill, inks[2].fill])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
