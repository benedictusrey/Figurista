from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pandas as pd

from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check
from figurista.profiles import load_profile
from figurista.style import figure

HERE = Path(__file__).resolve().parent


def _box(ax, x, y, w, h, text, fc="#ffffff", ec="#262626", tc="#262626", bold=False):
    patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.015", facecolor=fc, edgecolor=ec, linewidth=1.0)
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8, color=tc, fontweight="bold" if bold else "normal")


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
    df = pd.read_csv(HERE / "data" / "prisma_counts.csv")
    counts = dict(zip(df["stage"], df["n"]))

    fig_b, ax_b = plt.subplots(figsize=(5, 3.8))
    ax_b.barh(df["stage"], df["n"])
    ax_b.set_title("Corpus screening counts")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("plos")
    inks = pick(2, "colorful")

    with figure(prof, "double", 88, look="colorful") as fig:
        ax = fig.add_subplot()
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")

        _box(ax, 0.04, 0.78, 0.42, 0.16, f"Identification: OpenAlex OA\nRecords identified (n = {counts['Records identified (OpenAlex OA)']})", fc="#d9d9d9", bold=True)
        _box(ax, 0.54, 0.78, 0.42, 0.16, f"Duplicate DOIs removed\n(n = {counts['Duplicate DOIs removed']})")
        _box(ax, 0.04, 0.53, 0.42, 0.16, f"JATS XML screened\n(n = {counts['Full-text JATS XML screened']})")
        _box(ax, 0.54, 0.53, 0.42, 0.16, f"Excluded: unverified licence\n(n = {counts['Excluded: missing/unverified CC BY']})")
        _box(ax, 0.04, 0.28, 0.42, 0.16, f"Candidate CC BY figures\n(n = {counts['Candidate figures extracted']})")
        _box(ax, 0.54, 0.28, 0.42, 0.16, f"Excluded: CDN 404 or <100 px\n(n = {counts['Excluded: CDN 404 or <100 px']})")
        _box(ax, 0.04, 0.04, 0.42, 0.16, f"Included Gold Corpus\n(n = {counts['Included in Gold Corpus (24 x 10)']}; 24 x 10 fields)", fc=inks[0].fill, tc="white", bold=True)
        ax.text(0.96, 0.04, "Illustrative intermediate counts\n-> actual 240 corpus items", ha="right", va="bottom", fontsize=8, color="#535353")

        for y0, y1 in [(0.78, 0.69), (0.53, 0.44), (0.28, 0.20)]:
            ax.annotate("", xy=(0.25, y1), xytext=(0.25, y0), arrowprops=dict(arrowstyle="->", lw=1.2, color="#262626"))
        for y in (0.86, 0.61, 0.36):
            ax.annotate("", xy=(0.54, y), xytext=(0.46, y), arrowprops=dict(arrowstyle="->", lw=1.2, color="#535353"))

        export(fig, out_dir / "after", prof, ["tiff", "pdf", "png"])

    _write_report(out_dir, out_dir / "after.tiff", "plos", "double", [inks[0].fill, "#d9d9d9"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
