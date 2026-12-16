# Fresh-Context Visual Figure Review (4-Point Art-Director Gate)

Never trust the drafting context to spot its own overlaps, z-order punches, dead margins, or headline exaggerations. After `figurista_cli.py check` passes, build a 3-view proof (`Original | Grayscale | Deuteranopia`) via `figurista.craft.contact_sheet(png_path, sheet_path)` and pass BOTH the full-resolution PNG and contact sheet to a fresh read-only critic (without drafting history).

## Mandatory 4-Point Peer-Reviewer Gate (Every Item Must Pass for `ship`)

1. **Zero Overlaps, Stacking Flaws, or Box Clipping:** Scan every label, bracket, KDE tail, reference line, and zebra stripe at high zoom. Reject text over dots/lines (without background-matched halos), arrows crossing scatter clusters or curves, unclipped accent bars poking outside rounded boxes, detached ticks past `range_frame` spines, or `ref_line`s overshooting into right margins.
2. **Grid Alignment & Intentional Whitespace:** Confirm same-row panel letters align horizontally, `a`/`A` never juts left of `editorial_header`, companion colorbars/tables share exact row/column boundaries, short ticks stay at `0°`, tables use right/decimal-aligned numbers, and no dead blank canyon exceeds ~15% without purpose.
3. **Headline-vs-Numbers Truth & Copy Hygiene:** Verify literally against plotted data that no quantifier exaggerates (`"Majorities"` when one country is `<50%`, `"all"`, `"sub-Saharan"` on whole-continent data, `"immediately"` when `t=0` 95% CI crosses 0, `"zero overlaps"` above any collision). Anchor printed stats (`Mean post ATT`, floor thresholds, 5-yr differences) to plotted lines/brackets. Ban internal CLI/code strings (`(nature / journal)`, `palette.audit()`) from figure titles/footers.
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
