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
    raw_df = pd.read_csv(HERE / "data" / "penguins.csv")
    df = raw_df.dropna(subset=["species", "body_mass_g", "flipper_length_mm"])
    n_missing = len(raw_df) - len(df)
    species = ["Adelie", "Chinstrap", "Gentoo"]

    # Honest baseline Matplotlib chart without Figurista
    fig_b, ax_b = plt.subplots(figsize=(5, 4))
    means = [df.loc[df["species"] == s, "body_mass_g"].mean() for s in species]
    sds = [df.loc[df["species"] == s, "body_mass_g"].std(ddof=1) for s in species]
    ax_b.bar(species, means, yerr=sds, capsize=4)
    ax_b.set_ylabel("Body mass (g)")
    ax_b.set_title("Penguin body mass by species")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    # Figurista Nature double-column figure: raw points + summary + flipper-mass relationship
    prof = load_profile("nature")
    inks = pick(3, "colorful")
    rng = np.random.default_rng(42)

    with figure(prof, "double", 72, look="colorful") as fig:
        gs = fig.add_gridspec(1, 2, width_ratios=[1.1, 1.3], wspace=0.35)
        ax1 = fig.add_subplot(gs[0])
        ax2 = fig.add_subplot(gs[1])

        labels = []
        for idx, sp in enumerate(species):
            vals = df.loc[df["species"] == sp, "body_mass_g"].to_numpy()
            labels.append(f"{sp}\n(n={len(vals)})")
            jitter = rng.uniform(-0.18, 0.18, size=len(vals))
            ax1.scatter(
                np.full(len(vals), idx) + jitter,
                vals,
                color=inks[idx].fill,
                edgecolor=inks[idx].edge,
                marker=inks[idx].marker,
                s=11,
                alpha=0.55,
                linewidth=0.35,
            )
            m, sd = float(vals.mean()), float(vals.std(ddof=1))
            ax1.errorbar(idx, m, yerr=sd, fmt="_", color="#262626", markersize=11, elinewidth=1.2, capsize=3, zorder=5)
        ax1.set_xticks(range(3), labels)
        ax1.set_ylabel("Body mass (g)")
        ax1.text(0.03, 0.96, f"Mean ± SD\nExcluded (missing): {n_missing}", transform=ax1.transAxes, va="top", fontsize=6)
        panel_label(ax1, 0, prof)

        for idx, sp in enumerate(species):
            sub = df[df["species"] == sp]
            ax2.scatter(
                sub["flipper_length_mm"],
                sub["body_mass_g"],
                color=inks[idx].fill,
                edgecolor=inks[idx].edge,
                marker=inks[idx].marker,
                s=12,
                alpha=0.65,
                linewidth=0.35,
            )
            ax2.text(
                float(sub["flipper_length_mm"].mean()),
                float(sub["body_mass_g"].max()) + 120,
                sp,
                color="#262626",
                fontsize=6.5,
                fontweight="bold",
                ha="center",
            )
        ax2.set_xlabel("Flipper length (mm)")
        ax2.set_ylabel("Body mass (g)")
        panel_label(ax2, 1, prof)

        export(fig, out_dir / "after", prof, ["pdf", "png"])

    _write_report(out_dir, out_dir / "after.pdf", "nature", "double", [i.fill for i in inks])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
