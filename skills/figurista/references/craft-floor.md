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
- **No rotated short ticks, bloated margins, or ragged tables:** Wrap long or parenthetical y-tick labels (`set_wrapped_yticks(..., secondary_muted=True)` / `wrap_axis_labels`) so the primary data panel keeps `>= 50%` of figure width; lock `aligned_table` coordinates to shared `ax` limits (`row_ys` or `x_coords_in_data=True`), decimal/right-align numbers, and snap panel letters flush to title baselines via `align_panel_labels`.
- **Snug colorbars, uniform ticks & zero overhang:** Always attach image/heatmap colorbars via `craft.attach_colorbar(ax, im)` (`pad <= 0.08 * ax.width`, never bare `gridspec` gaps floating beside `aspect='equal'`); keep linear tick spacing strictly uniform, ensure all data/whiskers/bars sit inside `range_frame` bounds (0 overhang), keep `inner_pad >= 1.5 pt` in all `flow_box` cards/pills, and never stamp halos or labels across primary data curves.
- **Profile-aware typography & scale floors:** Craft helpers resolve default font sizes from `rcParams` clamped to the active profile. Always run `check_figure(fig, prof)`. Never pass `bbox_inches="tight"`. Use mathtext `$-\mathrm{log}_{10}$` with parent size `>= profile.text_pt[0] / 0.7` (`>= 7.5 pt` Nature, `>= 8.8 pt` PNAS) so subscripts pass `text.min`; Arial lacks Unicode `₁₀`, `⁻`, `′` (use mathtext + ASCII `'`).
- **Journal overrides & honesty:** `nature` bans gridlines and colored text (`colored_text=False` + swatch dots); `science` bans interior figure titles (`editorial_header`). Keep `Simulated` / `Illustrative` visible inside non-empirical figures; state exact `n`, uncertainty type, coherent units, consistent denominators, and unrounded vs displayed calculation notes.
