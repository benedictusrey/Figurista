# Scientific Distributions, Time Series & Clinical Survival

Covers continuous group comparisons (`n <= 30` or skewed), longitudinal anomalies/trends, and clinical time-to-event data (`[E, S2, S10, S12, S14]`).

## Design Directives

- **Small-n & continuous distributions:** Replace dynamite bars with `craft.raincloud` (KDE clipped cleanly to `[min_obs, max_obs]` + one-sided beeswarm + white-haloed interval); place `sig_bracket` above returned `max_y + pad`, size top breathing room via `spatial.auto_headroom(ax, brackets=1, top_note=True)`, place statistical notes via `spatial.smart_note` + `typography.smart_typo`, and state `n`, uncertainty metric, and excluded missing rows (`[E, S2, S17]`).
- **Paired multi-panel comparisons:** Use `sharey=True` with tight `wspace=0.06`, match every direct-callout marker shape (`●`/`■`/`▲`) to its plot glyph (`place_callouts` or `direct_labels(..., colored_text=False, markers=...)`), and snap letters with `align_panel_labels(fig, [ax1, ax2], prof)` (`[E, S18]`).
- **Longitudinal / climate / dose-response trends:** Keep numeric x-ticks uniformly spaced (`1950, 1960, 1970...`), shade baseline windows via `craft.regime_band`, clip zero baselines via `craft.ref_line`, retarget leader lines to isolated non-crossing segments, state rolling-window vs annual `n` accurately, and expand x-limits cleanly with `direct_labels(..., auto_xlim=True)` (`[E, S14, S19]`).
- **Clinical KM survival:** Label survival `0–100%` (matching `%` RFS callouts) or `0.0–1.0` consistently, add 95% CI ribbons + crisp censoring ticks + log-rank *P* & HR (`[E, S12]`), offset summary span arrows clear of vertical cutoffs, and center-align a color-coded `Number at risk` footer directly at x-tick coordinates via `craft.aligned_table(..., sharex=ax, x_coords_in_data=True)`.

## Idiom: Raincloud + Shared-Y Bivariate Panel + Preflight Gate

```python
from figurista.craft import align_panel_labels, direct_labels, raincloud, range_frame, sig_bracket
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure
from figurista.profiles import load_profile
from figurista.spatial import auto_headroom, smart_note
from figurista.style import figure
from figurista.typography import smart_typo

prof = load_profile("nature")
inks = pick(3, "journal")
with figure(prof, "double", 76, look="journal") as fig:
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.35], wspace=0.08)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1], sharey=ax1)
    _, y_hi = raincloud(ax1, groups, [0, 1, 2], inks)
    sig_bracket(ax1, 0, 2, y_hi * 1.05, "P < 1e-4")
    auto_headroom(ax1, brackets=1, top_note=True)
    smart_note(ax1, smart_typo("Half-KDE · Mean · +/-1 SD"), corner="top-left")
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
