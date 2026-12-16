from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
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
    df = pd.read_csv(HERE / "data" / "event_study_simulated.csv")

    fig_b, ax_b = plt.subplots(figsize=(5, 3.8))
    ax_b.plot(df["rel_time"], df["estimate"], marker="o")
    ax_b.set_title("Event study estimates")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("neutral")
    inks = pick(2, "spotlight")

    with figure(prof, "single", 62, look="spotlight") as fig:
        ax = fig.add_subplot()
        ax.axhline(0.0, color="#808080", linestyle="--", linewidth=0.8)
        ax.axvline(-0.5, color="#262626", linestyle=":", linewidth=0.9)

        pre = df[df["rel_time"] < 0]
        post = df[df["rel_time"] >= 0]
        ax.errorbar(pre["rel_time"], pre["estimate"], yerr=[pre["estimate"] - pre["ci_low"], pre["ci_high"] - pre["estimate"]],
                    fmt="s", color="#808080", markersize=4, elinewidth=1.0, capsize=2.5)
        ax.errorbar(post["rel_time"], post["estimate"], yerr=[post["estimate"] - post["ci_low"], post["ci_high"] - post["estimate"]],
                    fmt="o", color=inks[0].fill, markersize=4.5, elinewidth=1.2, capsize=2.5)
        ax.scatter([-1], [0.0], color="white", edgecolor="#262626", s=26, zorder=5)
        ax.text(-1, -0.05, "Ref", ha="center", va="top", fontsize=6)
        ax.text(0.03, 0.94, "Simulated data (unit-clustered 95% CI)", transform=ax.transAxes, ha="left", va="top",
                fontsize=6.5, fontweight="bold", color="#535353")
        ax.set_xlabel("Event time relative to reform (periods)")
        ax.set_ylabel("ATT estimate (a.u.)")
        export(fig, out_dir / "after", prof, ["pdf", "png"])

    _write_report(out_dir, out_dir / "after.pdf", "neutral", "single", [inks[0].fill, "#808080"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
