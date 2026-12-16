from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from figurista.craft import direct_labels, range_frame, ref_line
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure, format_report
from figurista.profiles import load_profile
from figurista.style import INK_MUTED, INK_PRIMARY, Z_BAND, Z_CI, Z_DATA, Z_LABEL, figure

HERE = Path(__file__).resolve().parent


def _km_with_ci(times: np.ndarray, events: np.ndarray, t_max: float = 8.0) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    order = np.argsort(times)
    t_s, e_s = times[order], events[order]
    uniq_t = np.unique(t_s)
    surv = 1.0
    var_sum = 0.0
    xs, ys, lo_ci, hi_ci = [0.0], [1.0], [1.0], [1.0]
    cens_t, cens_y = [], []
    n_risk = len(t_s)
    for t in uniq_t:
        if t > t_max:
            break
        mask = t_s == t
        d = int(e_s[mask].sum())
        c = int(mask.sum()) - d
        if d > 0 and n_risk > 0:
            if n_risk > d:
                var_sum += d / (n_risk * (n_risk - d))
            surv *= 1.0 - d / n_risk
            se = surv * np.sqrt(var_sum)
            xs.extend([float(t), float(t)])
            ys.extend([ys[-1], surv])
            lo_ci.extend([lo_ci[-1], max(0.0, surv - 1.96 * se)])
            hi_ci.extend([hi_ci[-1], min(1.0, surv + 1.96 * se)])
        if c > 0:
            cens_t.append(float(t))
            cens_y.append(surv)
        n_risk -= d + c
    if xs[-1] < t_max:
        xs.append(float(t_max))
        ys.append(surv)
        lo_ci.append(lo_ci[-1])
        hi_ci.append(hi_ci[-1])
    return np.array(xs), np.array(ys), np.array(lo_ci), np.array(hi_ci), np.column_stack([cens_t, cens_y]) if cens_t else np.empty((0, 2))


def _logrank_chi2(df: pd.DataFrame) -> float:
    times = np.sort(df.loc[df["status"] == 1, "years"].unique())
    arms = ["Obs", "Lev", "Lev+5FU"]
    obs = np.zeros(3)
    exp = np.zeros(3)
    cov = np.zeros((3, 3))
    for t in times:
        at_risk = np.array([int((df.loc[df["rx"] == a, "years"] >= t).sum()) for a in arms], dtype=float)
        events = np.array([int(((df["rx"] == a) & (df["years"] == t) & (df["status"] == 1)).sum()) for a in arms], dtype=float)
        n_tot = at_risk.sum()
        d_tot = events.sum()
        if n_tot <= 1 or d_tot == 0:
            continue
        p = at_risk / n_tot
        obs += events
        exp += d_tot * p
        factor = d_tot * (n_tot - d_tot) / (n_tot - 1.0)
        cov += factor * (np.diag(p) - np.outer(p, p))
    diff = (obs - exp)[:2]
    return float(diff @ np.linalg.pinv(cov[:2, :2]) @ diff)


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(HERE / "data" / "colon.csv")
    df = raw[raw["etype"] == 1].copy()
    df["years"] = df["time"] / 365.25
    arms = ["Obs", "Lev", "Lev+5FU"]

    fig_b, ax_b = plt.subplots(figsize=(5.5, 4), layout="constrained")
    for arm in arms:
        sub = df[df["rx"] == arm]
        xs, ys, *_ = _km_with_ci(sub["years"].to_numpy(), sub["status"].to_numpy(), t_max=9.0)
        ax_b.step(xs, ys, where="post", label=arm)
    ax_b.legend()
    ax_b.set_xlabel("Years")
    ax_b.set_ylabel("Recurrence-free survival")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("elsevier")
    inks = pick(3, "spotlight")
    arm_styles = [
        ("Lev+5FU", "Lev + 5-FU", inks[0].fill, "-", 1.9),
        ("Lev", "Levamisole", "#3b5b76", "--", 1.25),
        ("Obs", "Observation", "#6e7782", ":", 1.3),
    ]
    ticks = [0, 2, 4, 6, 8]

    with figure(prof, "double", 90, look="spotlight") as fig:
        gs = fig.add_gridspec(2, 1, height_ratios=[3.6, 1.15], hspace=0.22)
        ax = fig.add_subplot(gs[0])
        ax_risk = fig.add_subplot(gs[1], sharex=ax)

        label_entries = []
        five_yr = {}
        for arm_key, label_txt, col, ls, lw in arm_styles:
            sub = df[df["rx"] == arm_key]
            xs, ys, lo, hi, cens = _km_with_ci(sub["years"].to_numpy(), sub["status"].to_numpy(), t_max=8.0)
            ax.fill_between(xs, lo, hi, step="post", color=col, alpha=0.14 if arm_key == "Lev+5FU" else 0.06, lw=0, zorder=Z_CI)
            ax.step(xs, ys, where="post", color=col, linestyle=ls, linewidth=lw, zorder=Z_DATA + (0.6 if arm_key == "Lev+5FU" else 0.0))
            if len(cens):
                ax.scatter(cens[::4, 0], cens[::4, 1], marker="|", s=14, linewidths=0.7, color=col, alpha=0.65, zorder=Z_DATA + 0.8)
            s5 = float(ys[np.searchsorted(xs, 5.0, side="right") - 1])
            five_yr[arm_key] = s5
            label_entries.append((float(ys[-1]), f"{label_txt} (n = {len(sub)})", col))

        chi2 = _logrank_chi2(df)
        ref_line(ax, 5.0, axis="x", span=(0.0, 1.0), color="#c7cfd9", linestyle="-.", linewidth=0.7)
        s5_hi, s5_lo = five_yr["Lev+5FU"], five_yr["Obs"]
        ax.annotate("", xy=(5.05, s5_hi), xytext=(5.05, s5_lo), arrowprops={"arrowstyle": "<->", "color": inks[0].fill, "lw": 0.9}, zorder=Z_LABEL)
        gap_pp = round((s5_hi - s5_lo) * 100)
        ax.text(
            5.20,
            0.5 * (s5_hi + s5_lo) + 0.24,
            f"5-yr survival (+{gap_pp} pp benefit):\nLev + 5-FU {s5_hi:.0%} \u00b7 Lev {five_yr['Lev']:.0%} \u00b7 Obs {s5_lo:.0%}",
            fontsize=6.4,
            color=INK_PRIMARY,
            va="center",
            ha="left",
            zorder=Z_LABEL,
        )
        ax.text(
            0.02,
            0.08,
            f"Log-rank \u03c7\u00b2 = {chi2:.1f} (2 df, P < 0.001)\nShaded bands: 95% Greenwood CI \u00b7 ticks: censored \u00b7 clipped at 8 yr",
            transform=ax.transAxes,
            fontsize=6.2,
            color=INK_MUTED,
            va="bottom",
            ha="left",
        )

        ax.set_xlim(-0.35, 10.75)
        ax.set_ylim(0.0, 1.04)
        ax.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
        ax.set_xticks(ticks)
        ax.set_ylabel("Recurrence-free probability")
        ax.set_xlabel("Follow-up time (years)", x=0.376)
        range_frame(ax, (0.0, 8.0), (0.0, 1.0))

        direct_labels(ax, 8.0, label_entries, min_sep=0.09, x_pad_frac=0.02, fontsize=6.8, colored_text=True, auto_xlim=True)

        ax_risk.set_ylim(-0.5, 2.75)
        ax_risk.text(-1.25, 2.55, "Number at risk", fontsize=7.2, fontweight="bold", color=INK_PRIMARY, ha="left", va="bottom")
        ax_risk.set_yticks([])
        for side in ("left", "bottom", "top", "right"):
            ax_risk.spines[side].set_visible(False)
        ax_risk.tick_params(axis="both", length=0, labelbottom=False)
        for row_y, (arm_key, label_txt, col, _, _) in enumerate(arm_styles):
            sub = df[df["rx"] == arm_key]
            y_pos = 2 - row_y
            if row_y % 2 == 0:
                ax_risk.axhspan(y_pos - 0.40, y_pos + 0.40, xmin=0.02, xmax=0.79, color="#f4f6f8", zorder=Z_BAND)
            ax_risk.plot([-1.32, -1.32], [y_pos - 0.25, y_pos + 0.25], color=col, lw=2.5, solid_capstyle="butt", clip_on=False, zorder=Z_DATA)
            ax_risk.text(-1.18, y_pos, label_txt, ha="left", va="center", fontsize=6.6, fontweight="bold" if row_y == 0 else "normal", color=col if row_y == 0 else INK_PRIMARY, clip_on=False)
            for tk in ticks:
                n_r = int((sub["years"] >= tk).sum())
                ax_risk.text(tk, y_pos, f"{n_r}", ha="center", va="center", fontsize=6.6, color=col, fontweight="bold" if row_y == 0 else "normal")

        extra = check_figure(fig, prof)
        [pdf, _] = export(fig, out_dir / "after", prof, ["pdf", "png"])

    rep = check(pdf, prof, width="double", colors=[inks[0].fill, "#3b5b76"], extra_findings=extra)
    (out_dir / "report.txt").write_text(format_report(rep, pdf.name, "elsevier", "double") + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
