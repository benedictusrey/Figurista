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
    df = pd.read_csv(HERE / "data" / "gapminder_indicators.csv")
    reg = df.groupby(["continent", "year"])["lifeExp"].mean().reset_index()
    latest = df[df["year"] == 2007].copy()

    fig_b, ax_b = plt.subplots(figsize=(5.5, 4))
    for c in sorted(reg["continent"].unique()):
        sub = reg[reg["continent"] == c]
        ax_b.plot(sub["year"], sub["lifeExp"], label=c)
    ax_b.legend()
    ax_b.set_title("Life expectancy by continent")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("neutral")
    conts = ["Africa", "Asia", "Americas", "Europe", "Oceania"]
    inks = pick(len(conts), "fierce")

    with figure(prof, "double", 74, look="fierce") as fig:
        gs = fig.add_gridspec(1, 2, width_ratios=[1.5, 1.0], wspace=0.35)
        ax1 = fig.add_subplot(gs[0])
        ax2 = fig.add_subplot(gs[1])

        for idx, c in enumerate(conts):
            sub = reg[reg["continent"] == c]
            ax1.plot(sub["year"], sub["lifeExp"], color=inks[idx].fill, marker=inks[idx].marker,
                     linestyle=inks[idx].linestyle, markersize=3, linewidth=1.3)
            end_y = float(sub["lifeExp"].iloc[-1])
            nudge = 1.2 if c == "Oceania" else (-1.2 if c == "Europe" else 0.0)
            ax1.text(2008.2, end_y + nudge, c, fontsize=6.5, va="center", color="#262626", fontweight="bold" if idx == 0 else "normal")
        ax1.set_xlim(1950, 2019)
        ax1.set_xlabel("Year")
        ax1.set_ylabel("Mean life expectancy (years)")
        panel_label(ax1, 0, prof)

        medians = latest.groupby("continent")["lifeExp"].agg(["median", "min", "max"]).loc[conts].sort_values("median")
        for idx, (c, r) in enumerate(medians.iterrows()):
            ink = inks[conts.index(c)]
            ax2.plot([r["min"], r["max"]], [idx, idx], color="#808080", linewidth=1.2)
            ax2.scatter([r["median"]], [idx], color=ink.fill, edgecolor=ink.edge, marker=ink.marker, s=26, zorder=4)
        ax2.set_yticks(range(len(medians)), medians.index)
        ax2.set_xlabel("2007 range & median (yr)")
        panel_label(ax2, 1, prof)

        export(fig, out_dir / "after", prof, ["pdf", "png"])

    _write_report(out_dir, out_dir / "after.pdf", "neutral", "double", [i.fill for i in inks])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
