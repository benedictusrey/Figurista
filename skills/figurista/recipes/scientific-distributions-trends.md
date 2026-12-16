# Scientific Distributions, Time Series & Clinical Survival

Covers continuous group comparisons (`n <= 30` or skewed), longitudinal anomalies/trends, and clinical time-to-event data (`[E, S2, S10, S12, S14]`).

## Design Directives

- **Small-n & continuous distributions:** Replace dynamite bars with `craft.raincloud` (KDE clipped cleanly to `[min_obs, max_obs]` + one-sided beeswarm + white-haloed interval); place `sig_bracket` above returned `max_y + pad`; state `n`, uncertainty metric, and excluded missing rows (`[E, S2, S17]`).
- **Paired multi-panel comparisons:** Use `sharey=True` with tight `wspace=0.06`, match every direct-callout marker shape (`●`/`■`/`▲`) to its plot glyph (`place_callouts` or `direct_labels(..., colored_text=False, markers=...)`), and snap letters with `align_panel_labels(fig, [ax1, ax2], prof)` (`[E, S18]`).
- **Longitudinal / climate / dose-response trends:** Shade baseline windows via `craft.regime_band`, clip zero baselines via `craft.ref_line`, clearly separate truncated rolling means from latest single-year markers, and expand x-limits cleanly with `direct_labels(..., auto_xlim=True)` (`[E, S14, S19]`).
- **Clinical KM survival:** Start y-axis at `0.0`–`1.0`, add 95% CI ribbons + censoring ticks + log-rank *P* (`[E, S12]`), truncate unreliable low-risk tails flush to spine/callout bounds, and align a color-coded `Number at risk` footer via `craft.aligned_table` (`span_x` matching plot ticks cleanly).

## Idiom: Raincloud + Shared-Y Bivariate Panel + Preflight Gate

```python
from figurista.craft import align_panel_labels, direct_labels, raincloud, range_frame, sig_bracket
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure
from figurista.profiles import load_profile
from figurista.style import figure

prof = load_profile("nature")
inks = pick(3, "journal")
with figure(prof, "double", 76, look="journal") as fig:
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.35], wspace=0.08)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1], sharey=ax1)
    _, y_hi = raincloud(ax1, groups, [0, 1, 2], inks)
    sig_bracket(ax1, 0, 2, y_hi * 1.05, "P < 1e-4")
    # ax2: scatter + OLS trend + direct_labels(..., auto_xlim=True, colored_text=False, markers=[i.marker for i in inks])
    ax2.tick_params(labelleft=False)
    range_frame(ax1, (0.0, 2.0))
    align_panel_labels(fig, [ax1, ax2], prof)
    extra = check_figure(fig, prof)
    [pdf, png] = export(fig, out_dir / "fig1", prof, ["pdf", "png"])
rep = check(pdf, prof, width="double", colors=[i.fill for i in inks], extra_findings=extra)
```

## Mistakes

- Hiding small/skewed samples (`n <= 30`) behind bar charts (`[E, S2]`) or repeating identical Y-axes across adjacent panels.
- Truncating Kaplan-Meier survival axes above zero without an explicit break or omitting 95% CIs, censoring ticks, or risk counts (`[E, S12]`).
- Using `bbox_inches="tight"` or leaving raw `ax.text` overlaps unchecked by `check_figure` (`[R, J1]`).
