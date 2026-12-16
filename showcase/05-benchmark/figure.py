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
    df = pd.read_csv(HERE / "data" / "palette_benchmark.csv")
    order = ["Default Matplotlib", "Okabe-Ito (all 8)", "Okabe-Ito (best 5)", "Figurista Five"]

    fig_b, ax_b = plt.subplots(figsize=(4.5, 3.5))
    means = [df.loc[df["method"] == m, "min_delta_e_cvd"].mean() for m in order]
    ax_b.bar(range(len(order)), means)
    ax_b.set_xticks(range(len(order)), order, rotation=20)
    ax_b.set_ylabel("Min Delta E 2000")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("neutral")
    inks = pick(4, "monochrome")
    rng = np.random.default_rng(11)

    with figure(prof, "single", 62, look="monochrome") as fig:
        ax = fig.add_subplot()
        ax.axvline(10.0, color="#808080", linestyle="--", linewidth=0.8)
        ax.text(10.3, 0.15, "CVD floor (10)", fontsize=6, color="#535353")
        for idx, m in enumerate(order):
            vals = df.loc[df["method"] == m, "min_delta_e_cvd"].to_numpy()
            jitter = rng.uniform(-0.12, 0.12, size=len(vals))
            ax.scatter(vals, np.full(len(vals), idx) + jitter, color="#535353", marker=inks[idx].marker, s=18, alpha=0.8)
            ax.plot([vals.mean()], [idx], marker="|", markersize=12, color="#262626", markeredgewidth=1.6)
        ax.set_yticks(range(len(order)), [f"{m}\n(seeds=5)" for m in order])
        ax.set_xlabel("Worst-case CVD separability (min ΔE2000)")
        ax.set_xlim(0, 24)
        export(fig, out_dir / "after", prof, ["pdf", "png"])

    _write_report(out_dir, out_dir / "after.pdf", "neutral", "single", [i.fill for i in inks])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
