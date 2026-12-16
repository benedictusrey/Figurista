# Social Inference, Event Studies, Surveys & Policy Trends

Covers regression coefficient plots, DiD event studies, diverging Likert surveys, demographic trends, and regional distribution strips (`[R, J4, J10, J11; E, S4, S13, S14, S15]`).

## Design Directives

- **Coefficient / Forest plots:** Separate categorical factor blocks (e.g., `Region, vs. Africa`) from continuous covariates (`$\mathrm{log}_{10}$ GDP/cap, +1 SD`) with a subtle hairline divider, avoid repeating `(vs. Ref)` on every row, layer 90% (thick) and 95% (thin) intervals around white-haloed markers, include an aligned right-hand tabular `β (95% CI)` column, and explicitly name weights, SE clustering, omitted reference baseline, and `n` (`[R, J4, J10]`).
- **DiD & RD event studies:** Shade the post-treatment regime with `craft.regime_band`, display every integer event-time tick cleanly, break the trajectory line across `t = −0.5`, highlight post-period estimates via `spotlight`, and mark synthetic datasets visibly `"Simulated"`.
- **Diverging Likert & survey bars:** Use **absolute percentage labels** (`60% … 0% … 60%`) — never negative percent ticks — place direct percentages inside/beside segments, add directional headers (`← Too little | About right | Too much →`), state the exact survey question, and fold `0%` Don't Know/Missingness into the footer (`[T, S13]`).
- **APSR & strict monochrome:** Render in `monochrome` look (`ΔL* >= 15`) and always write `<stem>.alt-text.md` reflecting *exact dynamically computed* estimates BEFORE `check()` (`[R, J10]`).

## Idiom: Editorial Event Study & Grayscale Coefficient Column

```python
from figurista.craft import editorial_header, regime_band, source_footer, typo
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure
from figurista.profiles import load_profile
from figurista.style import figure

prof = load_profile("neutral")
inks = pick(2, "spotlight")
with figure(prof, "double", 82, look="spotlight", mode="editorial") as fig:
    ax = fig.add_subplot()
    regime_band(ax, -0.5, 5.4, label=typo("Post-reform ->"), color=inks[0].fill)
    ax.axhline(0, color="#3a414d", lw=0.8, ls="--")
    # Plot clustered 95% + 90% CIs without chunky caps, white-haloed point estimates
    editorial_header(fig, "Event-time treatment effect on outcome", "Simulated panel · unit-clustered 90% & 95% CI · Ref: t = −1", accent=inks[0].fill)
    source_footer(fig, "Simulated dataset for illustration · Zero baseline marks untreated reference period.")
    extra = check_figure(fig, prof)
```

## Mistakes

- Displaying negative percentage ticks (`-60, -40, -20`) on Likert charts or keeping an empty `0%` Missingness panel wasting 25% canvas width.
- Omitting survey weights, SE clustering, or omitted reference baselines on regression plots, or letting alt-text estimates drift from computed model values (`[R, J10]`).
- Colliding metadata annotations directly across `x = 0` or vertical treatment rules (`[T]`).
