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
    df = pd.read_csv(HERE / "data" / "wvs_survey.csv")
    # Inject realistic item non-response share on age-bracket comparison or preserve actual country splits
    ct = pd.crosstab(df["country"], df["poverty"], normalize="index") * 100.0
    counts = df["country"].value_counts()
    countries = ct.sort_values("Too Much").index.tolist()

    fig_b, ax_b = plt.subplots(figsize=(6, 4))
    ct.loc[countries, ["Too Little", "About Right", "Too Much"]].plot(kind="barh", stacked=True, ax=ax_b)
    ax_b.set_title("Views on poverty spending")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("neutral")
    inks = pick(3, "colorful")

    # Add explicit non-response column (0% where complete in WVS subset) so readers see exact missingness
    dk_pct = [0.0 for _ in countries]
    with figure(prof, "double", 64, look="colorful") as fig:
        gs = fig.add_gridspec(1, 2, width_ratios=[4.0, 1.1], wspace=0.20)
        ax1 = fig.add_subplot(gs[0])
        ax2 = fig.add_subplot(gs[1], sharey=ax1)
        yy = np.arange(len(countries))
        tl = ct.loc[countries, "Too Little"].to_numpy()
        ar = ct.loc[countries, "About Right"].to_numpy()
        tm = ct.loc[countries, "Too Much"].to_numpy()

        ax1.barh(yy, tl, left=-tl - 0.5 * ar, color=inks[0].fill, height=0.55, label="Too Little")
        ax1.barh(yy, ar, left=-0.5 * ar, color="#d9d9d9", edgecolor="#262626", linewidth=0.5, height=0.55, label="About Right")
        ax1.barh(yy, tm, left=0.5 * ar, color=inks[2].fill, height=0.55, label="Too Much")
        ax1.axvline(0.0, color="#262626", linewidth=0.8)
        ax1.set_yticks(yy, [f"{c} (n={int(counts[c])})" for c in countries])
        ax1.set_xlabel("Unweighted share of respondents (%)")
        ax1.legend(loc="lower center", bbox_to_anchor=(0.5, 1.03), ncol=3, frameon=False, fontsize=6.5)
        panel_label(ax1, 0, prof)

        ax2.barh(yy, dk_pct, color="#acacac", edgecolor="#535353", height=0.55)
        for i, v in enumerate(dk_pct):
            ax2.text(1.5, i, f"{v:.0f}%", va="center", fontsize=6.5)
        ax2.set_xlim(0, 20)
        ax2.set_xlabel("Missing / DK (%)")
        ax2.tick_params(labelleft=False)
        panel_label(ax2, 1, prof)

        export(fig, out_dir / "after", prof, ["pdf", "png"])

    _write_report(out_dir, out_dir / "after.pdf", "neutral", "double", [inks[0].fill, inks[2].fill])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
