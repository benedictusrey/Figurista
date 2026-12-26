# Fresh-Context Visual Figure Review (4-Point Art-Director Gate)

Never trust the drafting context to spot its own overlaps, z-order punches, dead margins, or headline exaggerations. First pass the **zero-token offline gate**: run `figurista_cli.py check` and `figurista_cli.py score` (`>= 9.0/10`, `ship`). If any defect appears, run `figurista_cli.py diagnose <figure.py> --journal <name> --crops ./crops` and patch ONLY the flagged line windows and tiny zoomed defect crops (saving `~77–92%` revision tokens vs. re-reading full scripts and full-page PNGs). Once offline `score` returns `ship` (`0` defects), build the 3-view proof (`Original | Grayscale | Deuteranopia`) via `figurista.craft.contact_sheet(png_path, sheet_path)` and pass BOTH the full-resolution PNG and contact sheet to a fresh read-only critic once (without drafting history).

## Mandatory 4-Point Peer-Reviewer Gate (Every Item Must Pass for `ship`)

1. **Zero Overlaps, Curve Chewing, Overhang & Cramped Pills:** Scan every label, bracket, KDE tail, reference line, and zebra stripe at high zoom. Reject text stamping over primary data curves (halos are NOT license to chew lines/markers), bars/whiskers/bands overhanging past trimmed spines or ticks, unequal linear tick intervals (`40/40/40/20`), cramped card/pill padding (`< 1.5 pt`), unclipped accent bars, or unspaced `direct_labels` markers.
2. **Plot-Width Ratio, Tight Colorbars & Grid Alignment:** Confirm long/parenthetical y-labels wrap cleanly (`Country\nn = ...`, `Log₁₀ GDP/cap\n(+1 SD)`) so the plot panel isn't squeezed `< 50%` width; verify colorbars hug their image/heatmap (`gap <= 8%` parent width); confirm aligned risk/coefficient tables sit strictly under/beside their exact tick coordinates, panel letters match title baselines without clipping `editorial_header`, and dead container voids `> 30%` are tightened.
3. **Headline, Unit & Arithmetic Truth:** Verify literally against plotted data that no quantifier exaggerates (`"Majorities"`, `"all"`, `"immediately"`), units stay 100% consistent across tables/cards/axes (e.g., `kg` vs `g`), displayed `A − B == Net` arithmetic reconciles explicitly in footnotes, flow denominators match honestly across steps, and zero internal dev jargon (`ASCII leaks`, `synthetic jitter`) appears in publication figures.
4. **Cross-Panel & Encoding Parity:** Hue, marker shape (`●`/`■`/`▲`), bold emphasis, and focal/context weight must agree 100% across panels, direct callouts, risk tables, and heatmaps; colorblind & grayscale views (`contact_sheet`) must remain unambiguous via lightness + redundant shape/dash cues.

## Verdict & Six Graded Axes (1–5; any < 4 or Gate failure -> `fix`)

Start reply with `Verdict: rebuild` | `fix` | `ship`:
1. **Claim Impact & Editorial Restraint** (instant focal contrast via `spotlight` / `regime_band`, copy accuracy)
2. **Zero Collision, Stacking & Spine Geometry** (no overlapping/stabbing/clipped elements or `0%` empty panels)
3. **Typography, Alignment & Tables** (Unicode/mathtext `$-\mathrm{log}_{10}$`, aligned `panel_label`s & `aligned_table`, zero code leaks)
4. **Domain & Statistical Completeness** (exact `n`, uncertainty, log-rank *P*/censoring/risk table, cohort heatmap link, `"Simulated"`)
5. **CVD & Grayscale Resilience** (verified on 3-view `contact_sheet` across all encoded categories)
6. **Composition Balance & Grid Discipline** (tight gutters, matching colorbar/panel heights, purposeful negative space)

List concrete defects (`panel/location -> [TAG] defect -> exact fix`). Fix every flagged defect in one batch and re-verify before shipping.
