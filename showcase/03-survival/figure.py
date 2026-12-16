from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from figurista.craft import aligned_table, direct_labels, range_frame, ref_line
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
        gs = fig.add_gridspec(2, 1, height_ratios=[3.6, 1.1], hspace=0.14)
        ax = fig.add_subplot(gs[0])
        ax_risk = fig.add_subplot(gs[1], sharex=ax)

        label_entries = []
        five_yr = {}
        for arm_key, label_txt, col, ls, lw in arm_styles:
            sub = df[df["rx"] == arm_key]
            xs, ys, lo, hi, cens = _km_with_ci(sub["years"].to_numpy(), sub["status"].to_numpy(), t_max=8.0)
            ys_p, lo_p, hi_p = ys * 100.0, lo * 100.0, hi * 100.0
            ax.fill_between(xs, lo_p, hi_p, step="post", color=col, alpha=0.14 if arm_key == "Lev+5FU" else 0.06, lw=0, zorder=Z_CI)
            ax.step(xs, ys_p, where="post", color=col, linestyle=ls, linewidth=lw, zorder=Z_DATA + (0.6 if arm_key == "Lev+5FU" else 0.0))
            if len(cens):
                ax.scatter(cens[::5, 0], cens[::5, 1] * 100.0, marker="|", s=10, linewidths=0.6, color=col, alpha=0.60, zorder=Z_DATA + 0.8)
            s5 = float(ys_p[np.searchsorted(xs, 5.0, side="right") - 1])
            five_yr[arm_key] = s5
            label_entries.append((float(ys_p[-1]), f"{label_txt} (n = {len(sub)})", col))

        chi2 = _logrank_chi2(df)
        ref_line(ax, 5.0, axis="x", span=(0.0, 100.0), color="#c7cfd9", linestyle="-.", linewidth=0.7)
        s5_hi, s5_mid, s5_lo = five_yr["Lev+5FU"], five_yr["Lev"], five_yr["Obs"]
        ax.annotate("", xy=(5.16, s5_hi), xytext=(5.16, s5_lo), arrowprops={"arrowstyle": "<->", "color": inks[0].fill, "lw": 0.9}, zorder=Z_LABEL)
        gap_lev = int(round(s5_hi - s5_mid))
        gap_obs = int(round(s5_hi - s5_lo))
        ax.text(
            5.32,
            0.5 * (s5_hi + s5_lo) + 23.0,
            f"5-yr RFS (+{gap_lev} pp vs. Lev, +{gap_obs} pp vs. Obs):\nLev + 5-FU {s5_hi:.0f}% \u00b7 Lev {s5_mid:.0f}% \u00b7 Obs {s5_lo:.0f}%",
            fontsize=6.3,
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
        ax.set_ylim(0.0, 104.0)
        ax.set_yticks([0, 20, 40, 60, 80, 100])
        ax.set_xticks(ticks)
        ax.set_ylabel("Recurrence-free survival (%)")
        ax.set_xlabel("Follow-up time (years)", x=0.376)
        range_frame(ax, (0.0, 8.0), (0.0, 100.0))

        direct_labels(ax, 8.0, label_entries, min_sep=9.0, x_pad_frac=0.02, fontsize=6.8, colored_text=True, auto_xlim=True)

        ax_risk.set_ylim(-0.55, 2.75)
        ax_risk.text(-0.22, 2.55, "Number at risk", fontsize=7.0, fontweight="bold", color=INK_PRIMARY, ha="right", va="bottom", clip_on=False)
        risk_rows = []
        risk_cols = []
        for row_y, (arm_key, label_txt, col, _, _) in enumerate(arm_styles):
            sub = df[df["rx"] == arm_key]
            y_pos = 2 - row_y
            ax_risk.plot([-0.26, -0.26], [y_pos - 0.24, y_pos + 0.24], color=col, lw=2.5, solid_capstyle="butt", clip_on=False, zorder=Z_DATA + 1)
            ax_risk.text(-0.38, y_pos, label_txt, ha="right", va="center", fontsize=6.6, fontweight="bold" if row_y == 0 else "normal", color=col if row_y == 0 else INK_PRIMARY, clip_on=False)
            risk_rows.append([str(int((sub["years"] >= tk).sum())) for tk in ticks])
            risk_cols.append(col)
        aligned_table(
            ax_risk,
            headers=[""] * len(ticks),
            rows=risk_rows,
            col_x=ticks,
            col_ha=["center"] * len(ticks),
            row_ys=[2.0, 1.0, 0.0],
            header_y=2.55,
            fontsize=6.6,
            zebra=True,
            span_x=(-0.22, 8.22),
            row_colors=risk_cols,
            x_coords_in_data=True,
        )

        extra = check_figure(fig, prof)
        [pdf, _] = export(fig, out_dir / "after", prof, ["pdf", "png"])

    rep = check(pdf, prof, width="double", colors=[inks[0].fill, "#3b5b76", "#6e7782"], extra_findings=extra)
    (out_dir / "report.txt").write_text(format_report(rep, pdf.name, "elsevier", "double") + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
