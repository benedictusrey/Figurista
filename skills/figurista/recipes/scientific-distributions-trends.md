# Scientific Distributions, Time Series & Clinical Survival

Covers continuous group comparisons (`n <= 30` or skewed), longitudinal anomalies/trends, and clinical time-to-event data (`[E, S2, S10, S12, S14]`).

## Design Directives

- **Small-n & continuous distributions:** Replace dynamite bars with `craft.raincloud` (half-KDE + deterministic beeswarm + white-haloed diamond/interval), state `n`, center + uncertainty metric, and excluded missing rows (`[E, S2]`).
- **Paired multi-panel comparisons:** Use `sharey=True` with tight `wspace=0.06` to kill duplicate axes and dead gutters; use `craft.direct_labels(..., colored_text=False)` on journals forbidding colored text (`nature`).
- **Longitudinal / climate / dose-response trends:** Shade baseline windows via `craft.regime_band`, plot reference averages as subtle dashed ghost curves behind faceted panels, break gaps cleanly, and label endpoints with exact final values (`[E, S14]`).
- **Clinical KM survival:** Start y-axis at `0.0`–`1.0`, add 95% CI ribbons + censoring ticks + log-rank *P* (`[E, S12]`), and render a shared single x-axis `Number at risk` table with dedicated left gutter padding.

## Idiom: Raincloud + Shared-Y Bivariate Panel + Preflight Gate

```python
from figurista.craft import direct_labels, raincloud, sig_bracket
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure
from figurista.profiles import load_profile
from figurista.style import figure, panel_label

prof = load_profile("nature")
inks = pick(3, "journal")
with figure(prof, "double", 74, look="journal") as fig:
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.35], wspace=0.08)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1], sharey=ax1)
    raincloud(ax1, groups, [0, 1, 2], inks)
    sig_bracket(ax1, 0, 2, y_top, "P < 1e-4")
    # ax2: scatter + OLS trend + direct_labels(ax2, x_end, [(y, label, ink.stroke), ...], colored_text=False)
    ax2.tick_params(labelleft=False)
    panel_label(ax1, 0, prof)
    panel_label(ax2, 1, prof)
    extra = check_figure(fig, prof)
    [pdf, png] = export(fig, out_dir / "fig1", prof, ["pdf", "png"])
rep = check(pdf, prof, width="double", colors=[i.fill for i in inks], extra_findings=extra)
```

## Mistakes

- Hiding small/skewed samples (`n <= 30`) behind bar charts (`[E, S2]`) or repeating identical Y-axes across adjacent panels.
- Truncating Kaplan-Meier survival axes above zero without an explicit break or omitting 95% CIs, censoring ticks, or risk counts (`[E, S12]`).
- Using `bbox_inches="tight"` or leaving raw `ax.text` overlaps unchecked by `check_figure` (`[R, J1]`).
