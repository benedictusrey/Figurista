from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from figurista.craft import range_frame
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure, format_report
from figurista.profiles import load_profile
from figurista.style import INK_MUTED, INK_PRIMARY, figure, panel_label

HERE = Path(__file__).resolve().parent


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    img = np.load(HERE / "data" / "cell_qpi.npy")
    cells = pd.read_csv(HERE / "data" / "cell_measurements.csv")
    px_um = 0.107

    fig_b, ax_b = plt.subplots(figsize=(5, 4), layout="constrained")
    ax_b.imshow(img, cmap="jet")
    ax_b.set_title("Quantitative phase cell")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("plos")
    inks = pick(2, "journal")

    with figure(prof, "double", 82, look="journal") as fig:
        gs = fig.add_gridspec(1, 2, width_ratios=[1.12, 1.15], wspace=0.22)
        ax1 = fig.add_subplot(gs[0])
        ax2 = fig.add_subplot(gs[1])

        h, w = img.shape
        x_um_max, y_um_max = w * px_um, h * px_um
        im = ax1.imshow(img, cmap="viridis", extent=[0, x_um_max, y_um_max, 0])
        row_idx = h // 2
        row_um = row_idx * px_um
        ax1.plot([1.0, x_um_max - 1.0], [row_um, row_um], color="white", linestyle="--", linewidth=0.9, alpha=0.9)
        ax1.text(1.5, row_um - 1.8, "A", color="white", fontsize=8.0, fontweight="bold", ha="left", va="bottom")
        ax1.text(x_um_max - 1.5, row_um - 1.8, "A'", color="white", fontsize=8.0, fontweight="bold", ha="right", va="bottom")

        # Exact 10 µm scale bar
        ax1.plot([x_um_max - 12.5, x_um_max - 2.5], [y_um_max - 3.0, y_um_max - 3.0], color="white", linewidth=2.4)
        ax1.text(x_um_max - 7.5, y_um_max - 4.4, "10 \u00b5m", color="white", ha="center", va="bottom", fontsize=8.0, fontweight="bold")
        ax1.axis("off")

        cb = fig.colorbar(im, ax=ax1, fraction=0.045, pad=0.03)
        cb.outline.set_linewidth(0.5)
        cb.ax.tick_params(labelsize=8.0)
        cb.set_label("Phase (8-bit)", fontsize=8.0)
        panel_label(ax1, 0, prof, x_pt=-14.0, y_pt=5.0)

        x_um = np.arange(w) * px_um
        profile = img[row_idx, :].astype(float)
        cell_mask = profile > 30.0
        span_um = x_um[cell_mask]
        ax2.axvspan(float(span_um.min()), float(span_um.max()), color=inks[0].fill, alpha=0.06, lw=0, zorder=0)
        ax2.fill_between(x_um, 0.0, profile, color=inks[0].fill, alpha=0.14, lw=0, zorder=1)
        ax2.plot(x_um, profile, color=inks[0].fill, linewidth=1.4, zorder=3)
        ax2.set_ylim(0, float(profile.max()) * 1.18)
        ax2.set_xlim(0, max(float(x_um_max) * 1.04, 63.0))
        ax2.set_xticks([0, 15, 30, 45, 60])
        ax2.set_xlabel("Lateral position A \u2192 A' (\u00b5m)")
        ax2.set_ylabel("Phase intensity (8-bit)")

        top_area = float(cells["area_um2"].max()) if len(cells) else 0.0
        ax2.text(
            0.04,
            0.94,
            f"Main cell area: {top_area:.1f} \u00b5m\u00b2\nResolution: 0.107 \u00b5m/px\nSpan: {span_um.max() - span_um.min():.1f} \u00b5m",
            transform=ax2.transAxes,
            ha="left",
            va="top",
            fontsize=8.0,
            color=INK_PRIMARY,
        )
        range_frame(ax2, (0.0, 60.0), (0.0, float(np.ceil(profile.max() / 25) * 25)))
        panel_label(ax2, 1, prof, x_pt=-24.0, y_pt=5.0)

        extra = check_figure(fig, prof)
        [tiff, _, _] = export(fig, out_dir / "after", prof, ["tiff", "pdf", "png"])

    rep = check(tiff, prof, width="double", colors=[i.fill for i in inks], extra_findings=extra)
    (out_dir / "report.txt").write_text(format_report(rep, tiff.name, "plos", "double") + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
