from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd

from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check
from figurista.profiles import load_profile
from figurista.style import figure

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
    df = pd.read_csv(HERE / "data" / "penguins.csv").dropna(subset=["species", "body_mass_g"])
    species = ["Adelie", "Chinstrap", "Gentoo"]

    fig_b, ax_b = plt.subplots(figsize=(5.5, 2.5))
    ax_b.text(0.5, 0.5, "Penguins -> Plot", ha="center", va="center", fontsize=14)
    ax_b.axis("off")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("elsevier")
    inks = pick(3, "colorful")
    rng = np.random.default_rng(42)

    # Size >= 1328 x 531 px at 500 dpi (elsevier mixed) -> 190 mm wide x 76 mm tall
    with figure(prof, "double", 76, look="colorful") as fig:
        gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 1.35, 1.0], wspace=0.28)
        ax_l = fig.add_subplot(gs[0])
        ax_m = fig.add_subplot(gs[1])
        ax_r = fig.add_subplot(gs[2])

        ax_l.axis("off")
        ax_l.add_patch(FancyBboxPatch((0.05, 0.25), 0.90, 0.55, boxstyle="round,pad=0.04", facecolor="#d9d9d9", edgecolor="#262626"))
        ax_l.text(0.50, 0.52, "1. CSV + Claim\nPalmer Penguins\n(CC0, n=342)", ha="center", va="center", fontsize=8, fontweight="bold")

        for idx, sp in enumerate(species):
            vals = df.loc[df["species"] == sp, "body_mass_g"].to_numpy()
            ax_m.scatter(np.full(len(vals), idx) + rng.uniform(-0.15, 0.15, len(vals)), vals,
                         color=inks[idx].fill, marker=inks[idx].marker, edgecolor=inks[idx].edge, s=10, alpha=0.55)
            ax_m.errorbar(idx, vals.mean(), yerr=vals.std(ddof=1), fmt="_", color="#262626", markersize=10, capsize=3)
        ax_m.set_xticks(range(3), species, fontsize=7)
        ax_m.set_ylabel("Body mass (g)", fontsize=7)
        ax_m.set_title("2. Code-drawn figure", fontsize=8, fontweight="bold")

        ax_r.axis("off")
        ax_r.add_patch(FancyBboxPatch((0.05, 0.25), 0.90, 0.55, boxstyle="round,pad=0.04", facecolor=inks[0].fill, edgecolor="#262626"))
        ax_r.text(0.50, 0.52, "3. Preflight PASS\nExact mm, TrueType,\nCVD + gray safe", ha="center", va="center", fontsize=8, color="white", fontweight="bold")

        export(fig, out_dir / "after", prof, ["pdf", "png"])

    _write_report(out_dir, out_dir / "after.pdf", "elsevier", "double", [i.fill for i in inks])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
