"""Build a publication-grade hero comparison banner (`showcase/hero-before-after.png`) at 300 dpi."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
import pandas as pd
from PIL import Image

from figurista.palette import FIVE, audit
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

    raw_df = pd.read_csv(ROOT / "showcase" / "01-penguins" / "data" / "penguins.csv")
    clean_df = raw_df.dropna(subset=["species", "body_mass_g", "flipper_length_mm"])
    n_obs = len(clean_df)
    n_miss = len(raw_df) - n_obs
    pa = audit(FIVE)

    # ~2.45:1 crisp editorial banner rendered at 300 dpi -> 2400 x 980 px
    with plt.rc_context({"font.family": font, "font.sans-serif": [font]}):
        fig = plt.figure(figsize=(8.0, 3.25), facecolor="#faf7f2")
        ax_bg = fig.add_axes([0.0, 0.0, 1.0, 1.0])
        ax_bg.set_xlim(0, 100)
        ax_bg.set_ylim(0, 40)
        ax_bg.axis("off")

        # Editorial header strip (deduplicated copy)
        ax_bg.plot([1.6, 6.8], [38.4, 38.4], color="#5c0d43", linewidth=2.6, solid_capstyle="butt")
        ax_bg.text(1.6, 36.8, "Figurista: default Matplotlib to Nature-checked craft", fontsize=11.0, fontweight="bold", color=INK_PRIMARY, va="top", ha="left")
        ax_bg.text(1.6, 33.8, f"Palmer Penguins (CC0, n = {n_obs}, {n_miss} incomplete excluded)  \u00b7  Deterministic Python & verified journal preflight", fontsize=7.8, color=INK_MUTED, va="top", ha="left")

        # Full-bleed cards with sleek clipped flat-bottom header bars (zero corner-notch artifacts)
        bx0, by0, bw, bh = 1.6, 3.6, 28.2, 27.6
        ax0, ay0, aw, ah = 36.2, 3.6, 62.2, 27.6
        hdr_h = 2.8

        card_b = FancyBboxPatch((bx0, by0), bw, bh, boxstyle="round,pad=0.0,rounding_size=0.6", facecolor="#ffffff", edgecolor="#d1d5db", linewidth=0.9, zorder=1)
        ax_bg.add_patch(card_b)
        hdr_b = Rectangle((bx0, by0 + bh - hdr_h), bw, hdr_h, facecolor="#f4ebeb", edgecolor="none", zorder=2)
        ax_bg.add_patch(hdr_b)
        hdr_b.set_clip_path(card_b)
        ax_bg.add_patch(FancyBboxPatch((bx0, by0), bw, bh, boxstyle="round,pad=0.0,rounding_size=0.6", facecolor="none", edgecolor="#d1d5db", linewidth=0.9, zorder=3))
        ax_bg.text(bx0 + 1.2, by0 + bh - 0.5 * hdr_h, "BEFORE  \u00b7  Default Bar + SD", fontsize=6.8, fontweight="bold", color="#7f1d1d", ha="left", va="center", zorder=4)
        ax_bg.text(bx0 + bw - 1.2, by0 + bh - 0.5 * hdr_h, "Hides n & Type 3", fontsize=6.2, color="#991b1b", ha="right", va="center", zorder=4)

        card_a = FancyBboxPatch((ax0, ay0), aw, ah, boxstyle="round,pad=0.0,rounding_size=0.6", facecolor="#ffffff", edgecolor="#5c0d43", linewidth=1.15, zorder=1)
        ax_bg.add_patch(card_a)
        hdr_a = Rectangle((ax0, ay0 + ah - hdr_h), aw, hdr_h, facecolor="#5c0d43", edgecolor="none", zorder=2)
        ax_bg.add_patch(hdr_a)
        hdr_a.set_clip_path(card_a)
        ax_bg.add_patch(FancyBboxPatch((ax0, ay0), aw, ah, boxstyle="round,pad=0.0,rounding_size=0.6", facecolor="none", edgecolor="#5c0d43", linewidth=1.15, zorder=3))
        ax_bg.text(ax0 + 1.4, ay0 + ah - 0.5 * hdr_h, "AFTER  \u00b7  Nature Double-Column (183 mm)", fontsize=7.0, fontweight="bold", color="white", ha="left", va="center", zorder=4)
        ax_bg.text(ax0 + aw - 1.4, ay0 + ah - 0.5 * hdr_h, "Zero overlaps  \u00b7  TrueType Arial  \u00b7  Preflight PASS", fontsize=6.5, color="#f4e6ef", ha="right", va="center", zorder=4)

        # Sleek Figurista transformation badge with generous breathing room across gutter
        ax_bg.add_patch(FancyBboxPatch((30.2, 15.8), 5.6, 3.2, boxstyle="round,pad=0.0,rounding_size=0.75", facecolor="#5c0d43", edgecolor="none", zorder=4))
        ax_bg.text(33.0, 17.75, "Figurista", fontsize=5.6, fontweight="bold", color="white", ha="center", va="center", zorder=5)
        ax_bg.add_patch(FancyArrowPatch((31.6, 16.45), (34.4, 16.45), arrowstyle="-|>", mutation_scale=8, linewidth=1.0, color="#f4e6ef", shrinkA=0, shrinkB=0, zorder=5))

        # Left-aligned footers anchored strictly under each card's left edge
        ax_bg.text(bx0, 1.35, "Bar chart hides skew & group sample size", fontsize=6.8, color=INK_MUTED, ha="left", va="bottom")
        ax_bg.text(
            ax0,
            1.35,
            f"Clipped half-KDE + swarm  \u00b7  Marker-matched callouts  \u00b7  CVD \u0394E2000 = {pa.min_delta_e:.1f}  \u00b7  BT.709 \u0394L* = {pa.min_delta_l:.1f}",
            fontsize=6.8,
            color="#5c0d43",
            fontweight="bold",
            ha="left",
            va="bottom",
        )

        # Crisp near-edge BEFORE & AFTER embeds
        ax_b = fig.add_axes([0.019, 0.098, 0.276, 0.605])
        ax_b.imshow(b_arr)
        ax_b.axis("off")

        ax_a = fig.add_axes([0.365, 0.092, 0.616, 0.616])
        ax_a.imshow(a_arr)
        ax_a.axis("off")

        out_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=300, facecolor="#faf7f2")
        plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = build_hero()
    print(f"Wrote {p}")
