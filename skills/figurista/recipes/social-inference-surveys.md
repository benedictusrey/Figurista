# Social Inference, Event Studies, Surveys & Policy Trends

Covers regression coefficient plots, DiD event studies, diverging Likert surveys, demographic trends, and regional distribution strips (`[R, J4, J10, J11; E, S4, S13, S14, S15]`).

## Design Directives

- **Coefficient / Forest plots:** Wrap long covariate descriptions (`set_wrapped_yticks(..., secondary_muted=True)`) so the plot keeps `>= 50%` width, extend axis limits past all outer CI whiskers (`0` overhang), span one unbroken block divider & zero `ref_line` across both covariate blocks, layer 90% (thick) and 95% (thin) intervals with **matched marker & right-column bolding**, align a decimal-consistent `β (95% CI)` column (`aligned_table(..., row_ys=ys)`), keep the `━━ 90% ── 95%` key clear of section titles, and name weights, clustering, reference, and `n` (`[R, J4, J10, S19]`).
- **DiD & RD event studies:** Shade the post-treatment regime with `craft.regime_band` extending symmetrically past outer periods (`t + 0.45`), anchor `Mean post ATT` onto a matching dashed `ref_line`, keep x-ticks horizontal (`0°`) and y-label inside the left title grid, tuck a compact neutral-ink CI key neatly under the deck subtitle, state whether `t = 0` clears `90%` vs `95%` CI accurately, and mark synthetic panels `"Simulated"`.
- **Diverging Likert & survey bars:** Stack country/group + sample size (`set_wrapped_yticks(..., secondary_muted=True)`), render the `0%` dotted rule at `Z_BAND` *behind* horizontal bars (`Z_DATA`), drop contradictory negative/clipped numeric x-ticks when every bar is directly labeled, right-align the `Net gap` column on `pp`, document unrounded-vs-displayed arithmetic notes in `source_footer`, and verify `"Majority"` wording (`[T, S13, S17]`).
- **APSR & strict monochrome:** Render in `monochrome` look (`ΔL* >= 15`) and always write `<stem>.alt-text.md` reflecting *exact dynamically computed* estimates BEFORE `check()` (`[R, J10]`).

## Idiom: Editorial Event Study & Grayscale Coefficient Column

```python
from figurista.craft import editorial_header, inline_top_unit, range_frame, ref_line, regime_band, source_footer, typo
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure
from figurista.profiles import load_profile
from figurista.style import figure

prof = load_profile("neutral")
inks = pick(2, "spotlight")
with figure(prof, "double", 76, look="spotlight", mode="editorial") as fig:
    ax = fig.add_subplot()
    regime_band(ax, -0.5, 5.2, label=typo("Post-reform ->"), color=inks[0].fill)
    ref_line(ax, 0.0, axis="y", span=(-5.0, 5.0))
    # Plot clustered 90%/95% CIs + mean ATT ref_line + inline_top_unit(ax, "a.u.")
    range_frame(ax, (-5.0, 5.0), "auto")
    editorial_header(fig, "Post-reform treatment effect turns positive from t = +1", "Simulated panel · unit-clustered 90% & 95% CI · Ref: t = −1", accent=inks[0].fill)
    source_footer(fig, "Simulated dataset for illustration · Dashed zero line marks untreated baseline.")
    extra = check_figure(fig, prof)
```

## Mistakes

- Displaying negative percentage ticks (`-60, -40, -20`) on Likert charts or keeping an empty `0%` Missingness panel wasting 25% canvas width.
- Omitting survey weights, SE clustering, or omitted reference baselines on regression plots, or letting alt-text estimates drift from computed model values (`[R, J10]`).
- Colliding metadata annotations directly across `x = 0` or vertical treatment rules (`[T]`).
