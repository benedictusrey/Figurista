from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from figurista.craft import range_frame, ref_line
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure, format_report
from figurista.profiles import load_profile
from figurista.style import INK_MUTED, INK_PRIMARY, Z_DATA, Z_GRID, Z_LABEL, figure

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
    rows = [{"label": "Africa (Ref.)", "est": 0.0, "lo": 0.0, "hi": 0.0, "lo90": 0.0, "hi90": 0.0, "block": "Region", "is_ref": True}]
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
    col_focal = inks[0].stroke  # #262626 dark focal ink for key economic covariate
    col_reg = "#535c68"         # uniform slate for reference comparison block

    with figure(prof, "double", 80, look="monochrome") as fig:
        gs = fig.add_gridspec(1, 2, width_ratios=[1.55, 0.72], wspace=0.04)
        ax = fig.add_subplot(gs[0])
        ax_tbl = fig.add_subplot(gs[1], sharey=ax)
        ax.grid(False)

        ref_line(ax, 0.0, axis="x", span=(-0.45, 5.15), color="#535353", linewidth=0.95)
        ax.plot([-1.0, 22.8], [0.62, 0.62], color="#cbd5e1", linestyle="-", linewidth=0.75, zorder=Z_GRID)

        for idx, (_, r) in enumerate(coef_df.iterrows()):
            is_cont = r["block"] == "Continuous"
            col = col_focal if is_cont else col_reg
            # Faint horizontal eye-guide track across empty canvas to right numeric column
            guide_start = 0.4 if r["is_ref"] else float(r["hi"]) + 0.4
            ax.plot([guide_start, 22.6], [idx, idx], color="#e2e8f0", linestyle=":", linewidth=0.75, zorder=Z_GRID)

            if not r["is_ref"]:
                ax.plot([r["lo"], r["hi"]], [idx, idx], color=col, linewidth=1.3, zorder=Z_DATA - 0.5)
                ax.plot([r["lo90"], r["hi90"]], [idx, idx], color=col, linewidth=3.0, solid_capstyle="round", zorder=Z_DATA)
            ax.scatter(
                [r["est"]],
                [idx],
                color="white" if r["is_ref"] else col,
                edgecolor=col if r["is_ref"] else "white",
                linewidth=0.95,
                s=42 if is_cont else 32,
                zorder=Z_LABEL,
            )

        # Inline block headers & compact 90%/95% CI micro-key (matching marker emphasis 100%)
        ax.text(0.0, 5.38, "Region intercepts (vs. Africa)", fontsize=9.0, fontweight="bold", color=INK_MUTED, va="bottom", ha="left")
        ax.text(0.0, 0.72, "Economic covariate", fontsize=9.0, fontweight="bold", color=col_focal, va="bottom", ha="left")
        ax.plot([12.2, 13.4], [5.52, 5.52], color=col_focal, lw=2.8, solid_capstyle="round", clip_on=False)
        ax.text(13.7, 5.52, "90% CI", fontsize=9.0, va="center", ha="left", color=INK_MUTED)
        ax.plot([17.6, 18.8], [5.52, 5.52], color=col_focal, lw=1.2, clip_on=False)
        ax.text(19.1, 5.52, "95% CI", fontsize=9.0, va="center", ha="left", color=INK_MUTED)

        ax.set_yticks(range(len(coef_df)), coef_df["label"], fontsize=9.0)
        for tlbl, (_, r) in zip(ax.get_yticklabels(), coef_df.iterrows()):
            if r["block"] == "Continuous":
                tlbl.set_fontweight("bold")
                tlbl.set_color(col_focal)
        ax.set_xticks([0, 5, 10, 15, 20])
        ax.set_xlim(-1.0, 22.8)
        ax.set_ylim(-0.6, 5.95)
        ax.set_xlabel(f"Life expectancy difference in years \u00b7 Unweighted OLS, n = {n_obs} countries", fontsize=9.0)
        range_frame(ax, (0.0, 20.0), (0.0, 5.0))

        # Dedicated aligned right table panel (consistent 1-dp precision, matching bolding on focal row)
        ax_tbl.set_xlim(0.0, 1.0)
        for side in ("left", "right", "top", "bottom"):
            ax_tbl.spines[side].set_visible(False)
        ax_tbl.tick_params(axis="both", length=0, labelleft=False, labelbottom=False)
        ax_tbl.text(0.32, 5.38, "\u03b2", fontsize=9.0, fontweight="bold", color=INK_PRIMARY, ha="right", va="bottom")
        ax_tbl.text(0.98, 5.38, "(95% CI)", fontsize=9.0, fontweight="bold", color=INK_PRIMARY, ha="right", va="bottom")
        ax_tbl.plot([0.0, 1.0], [0.62, 0.62], color="#cbd5e1", lw=0.75, zorder=Z_GRID)
        for idx, (_, r) in enumerate(coef_df.iterrows()):
            is_cont = r["block"] == "Continuous"
            wt = "bold" if is_cont else "normal"
            tc = col_focal if is_cont else col_reg
            if r["is_ref"]:
                ax_tbl.text(0.32, idx, "0.0", fontsize=9.0, ha="right", va="center", color=INK_MUTED)
                ax_tbl.text(0.98, idx, "(Ref.)", fontsize=9.0, ha="right", va="center", color=INK_MUTED)
            else:
                ax_tbl.text(0.32, idx, f"+{r['est']:.1f}", fontsize=9.0, fontweight=wt, ha="right", va="center", color=tc)
                ax_tbl.text(0.98, idx, f"({r['lo']:.1f}, {r['hi']:.1f})", fontsize=9.0, fontweight=wt, ha="right", va="center", color=tc)

        alt_path = out_dir / "after.alt-text.md"
        gdp_row = coef_df.loc[coef_df["block"] == "Continuous"].iloc[0]
        oce_row = coef_df.loc[coef_df["label"] == "Oceania"].iloc[0]
        alt_path.write_text(
            f"Monochrome coefficient plot with right-hand tabular table from an unweighted OLS regression of 2007 life expectancy "
            f"across {n_obs} countries (Gapminder). A +1 SD increase in log10 GDP per capita associates with "
            f"+{gdp_row['est']:.2f} years (95% CI: {gdp_row['lo']:.1f} to {gdp_row['hi']:.1f}). "
            f"Regional intercepts relative to Africa range up to Oceania at +{oce_row['est']:.2f} years.\n",
            encoding="utf-8",
        )

        extra = check_figure(fig, prof)
        [pdf, _] = export(fig, out_dir / "after", prof, ["pdf", "png"])

    rep = check(pdf, prof, width="double", colors=[inks[0].fill, inks[1].fill], extra_findings=extra)
    (out_dir / "report.txt").write_text(format_report(rep, pdf.name, "apsr", "double") + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
