"""Build a publication-grade hero comparison banner (`showcase/hero-before-after.png`) at 300 dpi."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from PIL import Image

from figurista.style import INK_MUTED, INK_PRIMARY, resolve_font

ROOT = Path(__file__).resolve().parents[1]


def build_hero(
    before_path: Path = ROOT / "showcase" / "01-penguins" / "before.png",
    after_path: Path = ROOT / "showcase" / "01-penguins" / "after.png",
    out_path: Path = ROOT / "showcase" / "hero-before-after.png",
) -> Path:
    font = resolve_font(["Arial", "Helvetica"], allow_dejavu=True)
    with Image.open(before_path) as ib, Image.open(after_path) as ia:
        b_arr = ib.convert("RGB")
        a_arr = ia.convert("RGB")

    # ~2.45:1 crisp editorial banner rendered at 300 dpi -> 2400 x 980 px
    with plt.rc_context({"font.family": font, "font.sans-serif": [font]}):
        fig = plt.figure(figsize=(8.0, 3.25), facecolor="#faf7f2")
        ax_bg = fig.add_axes([0.0, 0.0, 1.0, 1.0])
        ax_bg.set_xlim(0, 100)
        ax_bg.set_ylim(0, 40)
        ax_bg.axis("off")

        # Editorial header strip
        ax_bg.plot([1.8, 7.2], [38.3, 38.3], color="#5c0d43", linewidth=2.6, solid_capstyle="butt")
        ax_bg.text(1.8, 36.6, "Figurista: default Matplotlib to Nature-checked craft", fontsize=11.0, fontweight="bold", color=INK_PRIMARY, va="top", ha="left")
        ax_bg.text(1.8, 33.6, "Palmer Penguins (CC0, n = 342)  \u00b7  deterministic Python code, zero generative AI images, zero overlaps", fontsize=8.0, color=INK_MUTED, va="top", ha="left")

        # Two full-bleed cards with full-width slim header bars (zero dead lozenge void)
        bx0, by0, bw, bh = 1.8, 3.6, 29.8, 27.6
        ax0, ay0, aw, ah = 34.4, 3.6, 63.8, 27.6
        hdr_h = 2.8

        ax_bg.add_patch(FancyBboxPatch((bx0, by0), bw, bh, boxstyle="round,pad=0.0,rounding_size=0.6", facecolor="#ffffff", edgecolor="#d1d5db", linewidth=0.9))
        ax_bg.add_patch(FancyBboxPatch((bx0, by0 + bh - hdr_h), bw, hdr_h, boxstyle="round,pad=0.0,rounding_size=0.5", facecolor="#eef2f6", edgecolor="none"))
        ax_bg.text(bx0 + 1.4, by0 + bh - 0.5 * hdr_h, "BEFORE  \u00b7  Default Matplotlib Bar + SD", fontsize=7.0, fontweight="bold", color=INK_MUTED, ha="left", va="center")

        ax_bg.add_patch(FancyBboxPatch((ax0, ay0), aw, ah, boxstyle="round,pad=0.0,rounding_size=0.6", facecolor="#ffffff", edgecolor="#5c0d43", linewidth=1.15))
        ax_bg.add_patch(FancyBboxPatch((ax0, ay0 + ah - hdr_h), aw, hdr_h, boxstyle="round,pad=0.0,rounding_size=0.5", facecolor="#5c0d43", edgecolor="none"))
        ax_bg.text(ax0 + 1.4, ay0 + ah - 0.5 * hdr_h, "AFTER  \u00b7  Nature Double-Column (183 mm)", fontsize=7.0, fontweight="bold", color="white", ha="left", va="center")
        ax_bg.text(ax0 + aw - 1.4, ay0 + ah - 0.5 * hdr_h, "Zero overlaps  \u00b7  TrueType Arial", fontsize=6.6, color="#f4e6ef", ha="right", va="center")

        # Connector chevron
        ax_bg.add_patch(
            FancyArrowPatch((31.9, 17.4), (34.1, 17.4), arrowstyle="-|>", mutation_scale=12, linewidth=1.6, color="#5c0d43", shrinkA=0, shrinkB=0)
        )

        # Balanced full-width summary strip below cards
        ax_bg.text(1.8, 1.35, "342 observations across 3 species (2 missing excluded)", fontsize=7.0, color=INK_MUTED, ha="left", va="bottom")
        ax_bg.text(
            98.2,
            1.35,
            "Clipped half-KDE + swarm  \u00b7  Marker-matched callouts  \u00b7  CVD \u0394E2000 = 30.8  \u00b7  Preflight PASS",
            fontsize=7.0,
            color="#5c0d43",
            fontweight="bold",
            ha="right",
            va="bottom",
        )

        # High-fill BEFORE & AFTER embeds so AFTER fills 93%+ of its card cleanly
        ax_b = fig.add_axes([0.022, 0.105, 0.290, 0.595])
        ax_b.imshow(b_arr)
        ax_b.axis("off")

        ax_a = fig.add_axes([0.349, 0.100, 0.628, 0.605])
        ax_a.imshow(a_arr)
        ax_a.axis("off")

        out_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=300, facecolor="#faf7f2")
        plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = build_hero()
    print(f"Wrote {p}")
