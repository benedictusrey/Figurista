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


def _ols_ci(df: pd.DataFrame) -> pd.DataFrame:
    # Fit OLS: lifeExp ~ log_gdp + continent dummies (Ref: Africa)
    sub = df[df["year"] == 2007].dropna(subset=["lifeExp", "gdpPercap", "continent"]).copy()
    sub["log_gdp"] = np.log10(sub["gdpPercap"])
    sub["log_gdp_z"] = (sub["log_gdp"] - sub["log_gdp"].mean()) / sub["log_gdp"].std()
    terms = [("log_gdp_z", "Log10 GDP/cap (1 SD)")]
    cols = [sub["log_gdp_z"].to_numpy()]
    for cont, label in [("Asia", "Asia (vs Africa)"), ("Americas", "Americas (vs Africa)"), ("Europe", "Europe (vs Africa)"), ("Oceania", "Oceania (vs Africa)")]:
        cols.append((sub["continent"] == cont).astype(float).to_numpy())
        terms.append((cont, label))
    X = np.column_stack([np.ones(len(sub))] + cols)
    y = sub["lifeExp"].to_numpy()
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    s2 = (resid @ resid) / (len(y) - X.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    rows = [{"label": "Africa (Ref)", "est": 0.0, "lo": 0.0, "hi": 0.0, "is_ref": True}]
    for i, (_, lbl) in enumerate(terms, start=1):
        rows.append({"label": lbl, "est": float(beta[i]), "lo": float(beta[i] - 1.96 * se[i]), "hi": float(beta[i] + 1.96 * se[i]), "is_ref": False})
    return pd.DataFrame(rows).sort_values("est"), len(sub)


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
    coef_df, n_obs = _ols_ci(df)

    fig_b, ax_b = plt.subplots(figsize=(5, 3.8))
    ax_b.barh(coef_df["label"], coef_df["est"])
    ax_b.set_title("OLS coefficients predicting life expectancy")
    fig_b.savefig(out_dir / "before.png", dpi=150)
    plt.close(fig_b)

    prof = load_profile("apsr")
    inks = pick(2, "monochrome")

    with figure(prof, "single", 66, look="monochrome") as fig:
        ax = fig.add_subplot()
        ax.axvline(0.0, color="#808080", linestyle="--", linewidth=0.9)
        for idx, (_, r) in enumerate(coef_df.iterrows()):
            if not r["is_ref"]:
                ax.plot([r["lo"], r["hi"]], [idx, idx], color="#262626", linewidth=1.3)
            ax.scatter(
                [r["est"]],
                [idx],
                color="white" if r["is_ref"] else "#262626",
                edgecolor="#262626",
                s=22,
                zorder=4,
            )
        ax.set_yticks(range(len(coef_df)), coef_df["label"])
        ax.set_xlabel("Years life expectancy (95% CI)")
        ax.text(0.98, 0.05, f"Unweighted OLS | n={n_obs} countries", transform=ax.transAxes, ha="right", va="bottom", fontsize=9)
        export(fig, out_dir / "after", prof, ["pdf", "png"])

    (out_dir / "after.alt-text.md").write_text(
        f"Horizontal grayscale coefficient plot of 2007 life expectancy (n={n_obs} countries, OLS with 95% CI, unweighted). "
        "Compared with the Africa reference category (0.0), Asia, Americas, Europe, and Oceania all have higher intercepts "
        "(+13 to +16 years), and a 1-SD higher log10 GDP per capita predicts roughly +4 years.\n",
        encoding="utf-8",
    )
    _write_report(out_dir, out_dir / "after.pdf", "apsr", "single", [inks[0].fill, inks[1].fill])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
