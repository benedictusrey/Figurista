# Figurista Craft Floor (Decision Matrix, Spatial Geometry & Anti-Slop)

A compliant figure is not finished until it looks art-directed and survives peer review at 400% zoom.

## 1. Smart Chart-Selection Matrix (`[S17, S18, S19]`)

| Data Shape & Sample (`n`, `k`) | Optimal Visual Form | Paired Panel / Escalation | Hard-Banned Alternative |
|---|---|---|---|
| **1 Numeric × `k` Categories** (`n <= 30` or skewed) | `craft.raincloud` (clipped half-KDE + one-sided swarm + summary) | Shared-Y bivariate scatter + `sig_bracket` | Bar + error bar (`mean ± SE` hides $n$, bimodality, skew) `[S2, S17]` |
| **1 Numeric × `k > 8` Categories** | Sorted horizontal Cleveland dot or ridgeline | Faceted small multiples (sorted, uniform scale) | Overlapping KDE/histograms >4 groups |
| **Categorical Ranking** | **Sorted** horizontal bar (`y=0`) or lollipop | Split panel if magnitudes span orders | Alphabetical bar, pie/donut, radar, truncated bar `[S17]` |
| **2 Numeric** (`n <= 500` vs `n > 500`) | Scatter + OLS/95% CI (`n <= 500`); hexbin/density (`n > 500`) | Marginal 1D GridSpec distributions | Unmitigated overplotting or 3D scatter `[S17]` |
| **Time Series** (`k <= 5` vs `k > 5`) | Direct-labeled lines (`direct_labels` + `regime_band`) (`k <= 5`) | Faceted small multiples + gray background ghost ref (`k > 5`) | Spaghetti >5 lines; legend lookup box; dual arbitrary y-axes `[S18, S19]` |
| **Clinical Survival / Matrix / Survey** | KM + 95% CI + censoring + `aligned_table` risk; clustered heatmap; diverging Likert (`0%` behind bars + `Net`) | Cohort top track & bold linked gene IDs | Truncated KM; negative Likert `%`; empty `Missing=0%` side panel |

## 2. Spatial Organization, Alignment & Z-Order Contract (`[S18, S20]`)

- **Strict Z-order stack (`figurista.style`):** `Z_BAND (0.0)` bands/zebra -> `Z_GRID (0.5)` perpendicular major grids -> spines/ticks -> `Z_REF (1.5)` `ref_line` clipped strictly to data/spine bounds -> `Z_CI (2.0)` ribbons/KDE fills -> `Z_DATA (3.0)` bars/lines/points -> `Z_SUMMARY (4.5)` intervals/diamonds -> `Z_LABEL (6.0)` `halo_text` / `place_callouts` / `direct_labels` -> `Z_INSET (7.0)`.
- **No Tipp-Ex stickers:** On tinted ground or bands, draw labels with `craft.halo_text(...)` (`patheffects.withStroke`) matching local facecolor — never opaque `#FFFFFF` rectangles.
- **No floating ticks or clipped curves:** Use `craft.range_frame(..., clip_ticks=True)` and `craft.ref_line(...)` so ticks and reference lines NEVER float past trimmed spines; use matched marker glyphs (`●`/`■`/`▲`) in `direct_labels(..., markers=...)` and `place_callouts`.
- **No rotated short ticks or ragged tables:** Keep x-ticks horizontal (`0°`) unless genuinely long/dense; align numeric tables via `craft.aligned_table` (decimal/right-aligned numbers, uniform precision, exact span-matched zebra stripes).
- **Consistent multi-panel rhythm:** Put colorbars and marginals in dedicated `GridSpec` tracks (equal top/bottom heights); snap panel letters cleanly with `craft.align_panel_labels(fig, axes, prof)`.
- **Typography & scale floors:** Always check `check_figure(fig, prof)`. Never pass `bbox_inches="tight"`. Use mathtext `$-\mathrm{log}_{10}$` with parent size `>= profile.text_pt[0] / 0.7` (`>= 7.5 pt` Nature, `>= 8.8 pt` PNAS) so subscripts pass `text.min`; Arial lacks Unicode `₁₀`, `⁻`, `′` (use mathtext + ASCII `'`).
- **Journal overrides & honesty:** `nature` bans gridlines and colored text (`colored_text=False` + swatch dots). Keep `Simulated` / `Illustrative` visible inside non-empirical figures; state exact `n`, uncertainty type, and excluded rows.
