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
        ax_bg.plot([2.0, 7.5], [38.2, 38.2], color="#5c0d43", linewidth=2.6, solid_capstyle="butt")
        ax_bg.text(2.0, 36.4, "Figurista v2: default Matplotlib to Nature-checked craft", fontsize=11.0, fontweight="bold", color=INK_PRIMARY, va="top", ha="left")
        ax_bg.text(2.0, 33.4, "Palmer Penguins (CC0, n = 342)  \u00b7  deterministic code, zero AI image generation, zero overlaps", fontsize=8.0, color=INK_MUTED, va="top", ha="left")

        # Two framed showcase cards side by side
        ax_bg.add_patch(FancyBboxPatch((2.0, 3.6), 31.0, 27.6, boxstyle="round,pad=0.0,rounding_size=0.8", facecolor="#ffffff", edgecolor="#d1d5db", linewidth=0.9))
        ax_bg.add_patch(FancyBboxPatch((37.0, 3.6), 61.0, 27.6, boxstyle="round,pad=0.0,rounding_size=0.8", facecolor="#ffffff", edgecolor="#5c0d43", linewidth=1.1))

        # Section pills inside cards
        ax_bg.add_patch(FancyBboxPatch((3.2, 27.6), 19.0, 2.5, boxstyle="round,pad=0.0,rounding_size=0.6", facecolor="#f1f5f9", edgecolor="none"))
        ax_bg.text(12.7, 28.85, "BEFORE  \u00b7  Default Matplotlib", fontsize=7.0, fontweight="bold", color=INK_MUTED, ha="center", va="center")

        ax_bg.add_patch(FancyBboxPatch((38.2, 27.6), 32.0, 2.5, boxstyle="round,pad=0.0,rounding_size=0.6", facecolor="#5c0d43", edgecolor="none"))
        ax_bg.text(54.2, 28.85, "AFTER  \u00b7  Figurista (nature / journal)", fontsize=7.0, fontweight="bold", color="white", ha="center", va="center")

        # Connector arrow badge
        ax_bg.add_patch(
            FancyArrowPatch((33.3, 17.5), (36.7, 17.5), arrowstyle="-|>", mutation_scale=12, linewidth=1.6, color="#5c0d43", shrinkA=0, shrinkB=0)
        )

        # Callout footer inside hero
        ax_bg.text(
            98.0,
            1.4,
            "Raincloud + OLS CI ribbons  \u00b7  TrueType Arial  \u00b7  Machado CVD \u0394E2000 = 30.8  \u00b7  Preflight PASS",
            fontsize=7.2,
            color="#5c0d43",
            fontweight="bold",
            ha="right",
            va="bottom",
        )

        # Crisp embedded before & after images aligned at identical bottom/top baselines
        ax_b = fig.add_axes([0.028, 0.125, 0.295, 0.54])
        ax_b.imshow(b_arr)
        ax_b.axis("off")

        ax_a = fig.add_axes([0.38, 0.125, 0.59, 0.54])
        ax_a.imshow(a_arr)
        ax_a.axis("off")

        out_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=300, facecolor="#faf7f2")
        plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = build_hero()
    print(f"Wrote {p}")
