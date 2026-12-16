from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from skimage import filters, measure

from figurista.craft import align_panel_labels, attach_colorbar, callout_label, range_frame, ref_line
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure, format_report
from figurista.profiles import load_profile
from figurista.style import INK_MUTED, INK_PRIMARY, Z_BAND, Z_DATA, Z_LABEL, figure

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

    # Crop tightly around main segmented cell centroid so cell fills the FOV heroically
    lbl = measure.label(img > filters.threshold_otsu(img))
    main_reg = max(measure.regionprops(lbl, intensity_image=img), key=lambda p: p.area)
    cy, cx = int(round(main_reg.centroid[0])), int(round(main_reg.centroid[1]))
    h_img, w_img = img.shape
    half = 115
    y0 = max(0, min(h_img - 2 * half, cy - half))
    y1 = y0 + 2 * half
    x0 = max(0, min(w_img - 2 * half, cx - half))
    x1 = x0 + 2 * half
    crop = img[y0:y1, x0:x1]
    crop_row = cy - y0
    crop_w_um = crop.shape[1] * px_um
    crop_h_um = crop.shape[0] * px_um
    row_um = crop_row * px_um
    bg_med = float(np.median(crop))

    prof = load_profile("plos")
    [ink] = pick(1, "journal")
    col_prof = "#2d1e5f"  # Deep viridis indigo harmonizing image and line profile

    with figure(prof, "double", 74, look="journal") as fig:
        gs = fig.add_gridspec(1, 2, width_ratios=[1.05, 1.38], wspace=0.22)
        ax1 = fig.add_subplot(gs[0])
        ax2 = fig.add_subplot(gs[1])

        im = ax1.imshow(crop, cmap="viridis", extent=[0, crop_w_um, crop_h_um, 0])
        ax1.plot([1.0, crop_w_um - 1.0], [row_um, row_um], color="white", linestyle="--", linewidth=0.95, alpha=0.92)
        ax1.text(1.4, row_um - 1.0, "A", color="white", fontsize=8.0, fontweight="bold", ha="left", va="bottom")
        ax1.text(crop_w_um - 1.4, row_um - 1.0, "A'", color="white", fontsize=8.0, fontweight="bold", ha="right", va="bottom")

        # Exact 5 µm calibrated scale bar inside crop
        ax1.plot([crop_w_um - 6.8, crop_w_um - 1.8], [crop_h_um - 1.8, crop_h_um - 1.8], color="white", linewidth=2.4)
        ax1.text(crop_w_um - 4.3, crop_h_um - 2.6, "5 \u00b5m", color="white", ha="center", va="bottom", fontsize=8.0, fontweight="bold")
        ax1.axis("off")

        attach_colorbar(ax1, im, size="4.8%", pad=0.06, label="Phase (8-bit)", fontsize=8.0)

        x_um = np.arange(crop.shape[1]) * px_um
        profile = crop[crop_row, :].astype(float)
        cell_mask = profile > bg_med + 12.0
        span_um = x_um[cell_mask]
        x_lo, x_hi = float(span_um.min()), float(span_um.max())
        x_peak = float(x_um[int(np.argmax(profile))])
        y_peak = float(profile.max())
        trough_idx = int(np.argmin(profile))
        x_trough = float(x_um[trough_idx])
        y_trough = float(profile[trough_idx])

        ax2.axvspan(x_lo, x_hi, color=col_prof, alpha=0.06, lw=0, zorder=Z_BAND)
        ax2.fill_between(x_um, 0.0, profile, color=col_prof, alpha=0.14, lw=0, zorder=Z_BAND + 1)
        ax2.plot(x_um, profile, color=col_prof, linewidth=1.6, zorder=Z_DATA)
        ref_line(ax2, bg_med, axis="y", span=(0.0, 24.0), color="#64748b", linestyle="--", linewidth=0.8)

        # Match peak dot to bright Viridis yellow-green intensity
        peak_viridis = plt.get_cmap("viridis")(y_peak / 255.0)
        ax2.scatter([x_peak], [y_peak], color=peak_viridis, edgecolor=ink.stroke, linewidth=0.9, s=36, zorder=Z_LABEL)
        ax2.set_ylim(0, max(282.0, y_peak * 1.20))
        ax2.set_xlim(0.0, 25.2)
        ax2.set_xticks([0, 6, 12, 18, 24])
        ax2.set_yticks([0, 50, 100, 150, 200, 250])
        ax2.set_xlabel("Lateral position A \u2192 A' (\u00b5m)")
        ax2.set_ylabel("Phase intensity (8-bit)")

        top_area = float(cells["area_um2"].max()) if len(cells) else 0.0
        ax2.annotate("", xy=(x_lo, 260.0), xytext=(x_hi, 260.0), arrowprops={"arrowstyle": "<->", "color": INK_MUTED, "lw": 0.75}, zorder=Z_LABEL)
        ax2.text(0.5 * (x_lo + x_hi), 265.0, f"\u00d8 {x_hi - x_lo:.1f} \u00b5m", ha="center", va="bottom", fontsize=8.0, color=INK_PRIMARY, fontweight="bold")
        ax2.text(
            0.98,
            0.98,
            f"Area: {top_area:.1f} \u00b5m\u00b2",
            transform=ax2.transAxes,
            ha="right",
            va="top",
            fontsize=8.0,
            color=INK_PRIMARY,
        )
        range_frame(ax2, (0.0, crop_w_um), (0.0, 250.0))
        callout_label(ax2, x_peak, y_peak, f"Core peak ({int(round(y_peak))})", -14, 0, ha="right", color=INK_PRIMARY, fontsize=8.0, fontweight="bold")
        ax2.annotate(
            f"Phase halo\n({int(round(y_trough))})",
            xy=(x_trough, y_trough),
            xytext=(0.45, 118.0),
            textcoords="data",
            ha="left",
            va="center",
            color=INK_MUTED,
            fontsize=8.0,
            arrowprops={"arrowstyle": "-", "color": INK_MUTED, "lw": 0.6, "shrinkA": 2, "shrinkB": 2},
            zorder=Z_LABEL,
        )
        ax2.annotate(
            f"Background\n({int(round(bg_med))})",
            xy=(23.6, bg_med),
            xytext=(24.4, 108.0),
            textcoords="data",
            ha="right",
            va="center",
            color=INK_MUTED,
            fontsize=8.0,
            arrowprops={"arrowstyle": "-", "color": INK_MUTED, "lw": 0.6, "shrinkA": 2, "shrinkB": 2},
            zorder=Z_LABEL,
        )

        align_panel_labels(fig, [ax1, ax2], prof)
        extra = check_figure(fig, prof)
        [tiff, _, _] = export(fig, out_dir / "after", prof, ["tiff", "pdf", "png"])

    rep = check(tiff, prof, width="double", colors=[col_prof], extra_findings=extra)
    (out_dir / "report.txt").write_text(format_report(rep, tiff.name, "plos", "double") + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
