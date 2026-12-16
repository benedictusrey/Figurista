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
    img = np.load(HERE / "data" / "human_mitosis.npy")
    nuc = pd.read_csv(HERE / "data" / "nuclei_measurements.csv")

    fig_b, ax_b = plt.subplots(figsize=(5, 4))
    ax_b.imshow(img, cmap="jet")
    ax_b.set_title("Mitosis sample")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("plos")
    inks = pick(2, "colorful")

    with figure(prof, "double", 75, look="colorful") as fig:
        gs = fig.add_gridspec(1, 2, width_ratios=[1.1, 1.1], wspace=0.35)
        ax1 = fig.add_subplot(gs[0])
        ax2 = fig.add_subplot(gs[1])

        ax1.imshow(img, cmap="gray")
        ax1.axis("off")
        h, w = img.shape
        bar_px = max(20, int(w * 0.2))
        ax1.plot([w - bar_px - 15, w - 15], [h - 15, h - 15], color="white", linewidth=2.5)
        ax1.text(w - 15 - bar_px / 2, h - 24, "25 um", color="white", ha="center", va="bottom", fontsize=8, fontweight="bold")
        panel_label(ax1, 0, prof)

        ax2.scatter(nuc["area_px"], nuc["mean_intensity"], color=inks[0].fill, edgecolor=inks[0].edge, s=16, alpha=0.75)
        ax2.set_xlabel("Segmented region area (px)")
        ax2.set_ylabel("Mean intensity (a.u.)")
        ax2.text(0.96, 0.94, f"Regions n={len(nuc)}", transform=ax2.transAxes, ha="right", va="top", fontsize=8)
        panel_label(ax2, 1, prof)

        export(fig, out_dir / "after", prof, ["tiff", "pdf", "png"])

    _write_report(out_dir, out_dir / "after.tiff", "plos", "double", [inks[0].fill])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
