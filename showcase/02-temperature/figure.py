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


def _load_gistemp(csv_path: Path) -> pd.DataFrame:
    df = pd.read_csv(csv_path, skiprows=1)
    df = df[["Year", "J-D"]].copy()
    df["J-D"] = pd.to_numeric(df["J-D"], errors="coerce")
    return df.dropna()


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
    glb = _load_gistemp(HERE / "data" / "GLB.Ts+dSST.csv")
    nh = _load_gistemp(HERE / "data" / "NH.Ts+dSST.csv")
    sh = _load_gistemp(HERE / "data" / "SH.Ts+dSST.csv")

    fig_b, ax_b = plt.subplots(figsize=(6, 4))
    ax_b.plot(glb["Year"], glb["J-D"], label="Global")
    ax_b.plot(nh["Year"], nh["J-D"], label="Northern")
    ax_b.plot(sh["Year"], sh["J-D"], label="Southern")
    ax_b.legend()
    ax_b.set_title("Global and Hemispheric Temperature Anomaly")
    ax_b.set_ylabel("Anomaly (C)")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("science")
    inks = pick(3, "fierce")

    with figure(prof, "double", 88, look="fierce") as fig:
        gs = fig.add_gridspec(2, 2, height_ratios=[1.8, 1.0], hspace=0.45, wspace=0.28)
        ax_hero = fig.add_subplot(gs[0, :])
        ax_nh = fig.add_subplot(gs[1, 0], sharey=ax_hero)
        ax_sh = fig.add_subplot(gs[1, 1], sharey=ax_hero)

        ax_hero.axhline(0.0, color="#808080", linestyle="--", linewidth=0.7)
        ax_hero.plot(glb["Year"], glb["J-D"], color="#acacac", linewidth=0.7)
        roll = glb["J-D"].rolling(11, center=True).mean()
        ax_hero.plot(glb["Year"], roll, color=inks[0].fill, linewidth=1.8)
        ax_hero.text(2005, 1.15, "11-yr mean\n(Global, n=145 yr)", color=inks[0].fill, fontsize=7, fontweight="bold", ha="right")
        ax_hero.set_ylabel("Temp. anomaly (°C vs 1951–80)")
        panel_label(ax_hero, 0, prof)

        for ax, df_h, label, ink, idx in [
            (ax_nh, nh, "Northern Hemisphere", inks[1], 1),
            (ax_sh, sh, "Southern Hemisphere", inks[2], 2),
        ]:
            ax.axhline(0.0, color="#808080", linestyle="--", linewidth=0.6)
            ax.plot(df_h["Year"], df_h["J-D"], color="#acacac", linewidth=0.6)
            ax.plot(df_h["Year"], df_h["J-D"].rolling(11, center=True).mean(), color=ink.fill, linewidth=1.4)
            ax.text(0.04, 0.90, label, transform=ax.transAxes, fontsize=7, fontweight="bold")
            ax.set_xlabel("Year")
            panel_label(ax, idx, prof)
        ax_nh.set_ylabel("Anomaly (°C)")

        export(fig, out_dir / "after", prof, ["pdf", "png"])

    _write_report(out_dir, out_dir / "after.pdf", "science", "double", [i.fill for i in inks])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
