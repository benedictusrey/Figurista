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
    img = np.load(HERE / "data" / "cell_qpi.npy")
    cells = pd.read_csv(HERE / "data" / "cell_measurements.csv")
    px_um = 0.107

    fig_b, ax_b = plt.subplots(figsize=(5, 4))
    ax_b.imshow(img, cmap="jet")
    ax_b.set_title("Quantitative phase cell")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("plos")
    inks = pick(2, "colorful")

    with figure(prof, "double", 78, look="colorful") as fig:
        gs = fig.add_gridspec(1, 2, width_ratios=[1.05, 1.15], wspace=0.35)
        ax1 = fig.add_subplot(gs[0])
        ax2 = fig.add_subplot(gs[1])

        ax1.imshow(img, cmap="viridis")
        ax1.axis("off")
        h, w = img.shape
        bar_px = 10.0 / px_um  # exact 10 um = 93.46 px at 0.107 um/px
        ax1.plot([w - bar_px - 22, w - 22], [h - 24, h - 24], color="white", linewidth=2.5)
        ax1.text(w - 22 - bar_px / 2, h - 38, "10 um", color="white", ha="center", va="bottom", fontsize=8, fontweight="bold")
        panel_label(ax1, 0, prof)

        # Horizontal phase cross-section through cell center (row h // 2)
        row_idx = h // 2
        x_um = np.arange(w) * px_um
        profile = img[row_idx, :]
        ax1.axhline(row_idx, color="white", linestyle="--", linewidth=0.8, alpha=0.8)
        ax2.plot(x_um, profile, color=inks[0].fill, linewidth=1.2)
        ax2.fill_between(x_um, profile.min(), profile, color=inks[1].fill, alpha=0.22)
        ax2.set_xlabel("Lateral position (um)")
        ax2.set_ylabel("Phase intensity (8-bit)")
        top_area = float(cells["area_um2"].max()) if len(cells) else 0.0
        ax2.text(0.96, 0.94, f"Main cell area: {top_area:.1f} um2\n(0.107 um/px)", transform=ax2.transAxes, ha="right", va="top", fontsize=8)
        panel_label(ax2, 1, prof)

        export(fig, out_dir / "after", prof, ["tiff", "pdf", "png"])

    _write_report(out_dir, out_dir / "after.tiff", "plos", "double", [i.fill for i in inks])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
