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


def _km_curve(times: np.ndarray, events: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    order = np.argsort(times)
    t_sorted, e_sorted = times[order], events[order]
    uniq_t = np.unique(t_sorted)
    surv = 1.0
    xs, ys = [0.0], [1.0]
    n_at_risk = len(t_sorted)
    for t in uniq_t:
        mask = t_sorted == t
        d = int(e_sorted[mask].sum())
        c = int(mask.sum()) - d
        if d > 0 and n_at_risk > 0:
            surv *= 1.0 - d / n_at_risk
            xs.extend([float(t), float(t)])
            ys.extend([ys[-1], surv])
        n_at_risk -= d + c
    xs.append(float(uniq_t.max()))
    ys.append(surv)
    return np.array(xs), np.array(ys)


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
    raw = pd.read_csv(HERE / "data" / "colon.csv")
    # Use recurrence endpoint (etype == 1) per unique patient
    df = raw[raw["etype"] == 1].copy()
    df["years"] = df["time"] / 365.25
    arms = ["Obs", "Lev", "Lev+5FU"]

    fig_b, ax_b = plt.subplots(figsize=(5.5, 4))
    for arm in arms:
        sub = df[df["rx"] == arm]
        xs, ys = _km_curve(sub["years"].to_numpy(), sub["status"].to_numpy())
        ax_b.step(xs, ys, where="post", label=arm)
    ax_b.legend()
    ax_b.set_xlabel("Years")
    ax_b.set_ylabel("Recurrence-free survival")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("elsevier")
    inks = pick(3, "spotlight")
    # Spotlight Lev+5FU (focal treatment) vs Obs & Lev
    arm_styles = [
        ("Lev+5FU", inks[0].fill, "-", 1.7),
        ("Lev", "#535353", "--", 1.1),
        ("Obs", "#808080", ":", 1.1),
    ]
    ticks = [0, 2, 4, 6, 8]

    with figure(prof, "double", 85, look="spotlight") as fig:
        gs = fig.add_gridspec(2, 1, height_ratios=[3.2, 1.1], hspace=0.28)
        ax = fig.add_subplot(gs[0])
        ax_risk = fig.add_subplot(gs[1], sharex=ax)

        for arm, col, ls, lw in arm_styles:
            sub = df[df["rx"] == arm]
            xs, ys = _km_curve(sub["years"].to_numpy(), sub["status"].to_numpy())
            ax.step(xs, ys, where="post", color=col, linestyle=ls, linewidth=lw)
            ax.text(float(xs[-1]) + 0.15, float(ys[-1]), f"{arm} (n={len(sub)})", color=col, va="center", fontsize=7, fontweight="bold" if arm == "Lev+5FU" else "normal")

        ax.set_xlim(0, 10.6)
        ax.set_ylim(0.35, 1.03)
        ax.set_ylabel("Recurrence-free probability")
        ax.tick_params(labelbottom=False)

        ax_risk.set_ylim(-0.5, 2.5)
        ax_risk.set_yticks([2, 1, 0], ["Lev+5FU", "Lev", "Obs"])
        ax_risk.spines["left"].set_visible(False)
        ax_risk.tick_params(axis="y", length=0)
        for row_y, (arm, _, _, _) in enumerate(arm_styles):
            sub = df[df["rx"] == arm]
            y_pos = 2 - row_y
            for tk in ticks:
                n_r = int((sub["years"] >= tk).sum())
                ax_risk.text(tk, y_pos, str(n_r), ha="center", va="center", fontsize=7)
        ax_risk.set_xticks(ticks)
        ax_risk.set_xlabel("Follow-up time (years) | Number at risk shown below")

        export(fig, out_dir / "after", prof, ["pdf", "png"])

    _write_report(out_dir, out_dir / "after.pdf", "elsevier", "double", [inks[0].fill, "#535353"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
