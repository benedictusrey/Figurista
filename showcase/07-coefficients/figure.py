from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from figurista.craft import range_frame
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure, format_report
from figurista.profiles import load_profile
from figurista.style import INK_MUTED, INK_PRIMARY, figure

HERE = Path(__file__).resolve().parent


def _ols_ci(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Fit unweighted OLS: lifeExp ~ log10_gdp_z + continent dummies (Ref: Africa)."""
    sub = df[df["year"] == 2007].dropna(subset=["lifeExp", "gdpPercap", "continent"]).copy()
    sub["log_gdp"] = np.log10(sub["gdpPercap"])
    sub["log_gdp_z"] = (sub["log_gdp"] - sub["log_gdp"].mean()) / sub["log_gdp"].std()
    terms = [
        ("log_gdp_z", "Log GDP/cap (base 10, +1 SD)", "Continuous"),
        ("Oceania", "Oceania", "Region"),
        ("Americas", "Americas", "Region"),
        ("Europe", "Europe", "Region"),
        ("Asia", "Asia", "Region"),
    ]
    cols = [sub["log_gdp_z"].to_numpy()]
    for cont, _, _ in terms[1:]:
        cols.append((sub["continent"] == cont).astype(float).to_numpy())
    X = np.column_stack([np.ones(len(sub))] + cols)
    y = sub["lifeExp"].to_numpy()
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    s2 = (resid @ resid) / (len(y) - X.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    rows = [{"label": "Africa (Reference)", "est": 0.0, "lo": 0.0, "hi": 0.0, "lo90": 0.0, "hi90": 0.0, "block": "Region", "is_ref": True}]
    for i, (_, lbl, blk) in enumerate(terms, start=1):
        rows.append(
            {
                "label": lbl,
                "est": float(beta[i]),
                "lo": float(beta[i] - 1.96 * se[i]),
                "hi": float(beta[i] + 1.96 * se[i]),
                "lo90": float(beta[i] - 1.645 * se[i]),
                "hi90": float(beta[i] + 1.645 * se[i]),
                "block": blk,
                "is_ref": False,
            }
        )
    out = pd.DataFrame(rows)
    region_rows = out[out["block"] == "Region"].sort_values("est")
    cont_rows = out[out["block"] == "Continuous"]
    return pd.concat([cont_rows, region_rows], ignore_index=True), len(sub)


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(HERE / "data" / "gapminder_indicators.csv")
    coef_df, n_obs = _ols_ci(df)

    fig_b, ax_b = plt.subplots(figsize=(5, 3.8), layout="constrained")
    ax_b.barh(coef_df["label"], coef_df["est"])
    ax_b.set_title("OLS coefficients predicting life expectancy")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("apsr")
    inks = pick(2, "monochrome")

    with figure(prof, "double", 76, look="monochrome") as fig:
        ax = fig.add_subplot()
        ax.grid(False)
        ax.plot([0.0, 0.0], [-0.5, 5.15], color="#535c68", linestyle="--", linewidth=0.95, zorder=1)
        ax.plot([-2.2, 34.0], [0.5, 0.5], color="#cbd5e1", linestyle="-", linewidth=0.75, zorder=1)

        for idx, (_, r) in enumerate(coef_df.iterrows()):
            if not r["is_ref"]:
                ax.plot([r["lo"], r["hi"]], [idx, idx], color="#535353", linestyle="-", linewidth=1.25, zorder=2)
                ax.plot([r["lo90"], r["hi90"]], [idx, idx], color="#262626", linestyle="-", linewidth=2.8, solid_capstyle="round", zorder=3)
            marker_face = "white" if r["is_ref"] else ("#535353" if r["block"] == "Continuous" else "#262626")
            ax.scatter(
                [r["est"]],
                [idx],
                color=marker_face,
                edgecolor="white" if not r["is_ref"] else "#262626",
                linewidth=0.9,
                s=34,
                zorder=5,
            )
            val_txt = "0.0 (Ref.)" if r["is_ref"] else f"+{r['est']:.2f} ({r['lo']:.1f}, {r['hi']:.1f})"
            ax.text(
                25.8,
                idx,
                val_txt,
                fontsize=9.0,
                fontweight="bold" if r["block"] == "Continuous" else "normal",
                color=INK_PRIMARY,
                va="center",
                ha="left",
            )

        ax.text(25.8, 5.38, "\u03b2 (95% CI)", fontsize=9.0, fontweight="bold", color=INK_PRIMARY, va="bottom", ha="left")
        ax.text(-2.2, 5.38, "Region intercepts vs. Africa", fontsize=9.0, fontweight="bold", color=INK_MUTED, va="bottom", ha="left")
        ax.set_yticks(range(len(coef_df)), coef_df["label"], fontsize=9.0)
        ax.set_xticks([0, 5, 10, 15, 20, 25])
        ax.set_xlim(-2.5, 34.5)
        ax.set_ylim(-0.6, 5.85)
        ax.set_xlabel(f"Life expectancy difference in years (90% / 95% CI) \u00b7 Unweighted OLS, n = {n_obs} countries", fontsize=9.0)
        range_frame(ax, (0.0, 25.0), (0.0, 5.0))

        extra = check_figure(fig, prof)
        [pdf, _] = export(fig, out_dir / "after", prof, ["pdf", "png"])

    gdp_row = coef_df.loc[coef_df["block"] == "Continuous"].iloc[0]
    reg_nonref = coef_df[(coef_df["block"] == "Region") & (~coef_df["is_ref"])]
    reg_min = float(reg_nonref["est"].min())
    reg_max = float(reg_nonref["est"].max())
    (out_dir / "after.alt-text.md").write_text(
        f"Horizontal grayscale coefficient plot of 2007 life expectancy across n = {n_obs} countries (unweighted OLS with 90% and 95% CI). "
        f"Compared with the omitted Africa reference category (0.0 years), regional intercepts span +{reg_min:.2f} (Asia) to +{reg_max:.2f} years (Oceania), "
        f"and a 1-SD higher log10 GDP per capita predicts +{gdp_row['est']:.2f} years (95% CI {gdp_row['lo']:.1f} to {gdp_row['hi']:.1f}).\n",
        encoding="utf-8",
    )

    rep = check(pdf, prof, width="double", colors=[inks[0].fill, inks[1].fill], extra_findings=extra)
    (out_dir / "report.txt").write_text(format_report(rep, pdf.name, "apsr", "double") + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
