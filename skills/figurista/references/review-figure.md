# Fresh-Context Visual Figure Review

Never trust the drafting context to spot its own overlaps or "default Matplotlib" blandness. After `figurista_cli.py check` passes, generate a 3-view proof (`Original | Grayscale | Deuteranopia`) via `figurista.craft.contact_sheet(png_path, sheet_path)` and pass BOTH the full-resolution PNG and contact sheet to a fresh read-only critic (without code/draft history) using this rubric:

## First Line Verdict (Required)

Start with ONE of:
- `rebuild`: fundamental form is wrong (dynamite bar hiding data, unclustered heatmap chaos, missing flow connectors, truncated misleading KM axis).
- `fix`: structure works, specific visual/craft defects listed below must be corrected.
- `ship`: publication art-desk ready; zero collisions, crisp hierarchy, unmistakable story.

## Six Graded Craft Axes (1–5; anything < 4 triggers fixes)

1. **Claim Impact & Editorial Restraint:** Does the focal finding pop in < 1 second via size, weight, `spotlight`, or `regime_band` while context recedes?
2. **Zero Collision & Clean Geometry:** Zero overlapping labels, colliding tick strings (`M9M10`), wall-piercing arrows, clipped margins, or `0%` empty panels?
3. **Typography & Micro-Craft:** Clean Unicode (`µm²`, `−log₁₀`, `×`, `→`, `−`), tabular numbers, aligned `panel_label`s, subtle `1 pt` rule hierarchy, no redundant prefixes (`(vs Africa)` repeated)?
4. **Domain & Statistical Completeness:** Exact `n`, uncertainty metric named, log-rank *P* / censoring / risk table on KM, group track on heatmaps, colorbar matching image intensity, `"Simulated"` label when synthetic?
5. **Colorblind & Grayscale Resilience:** On the 3-view contact sheet, can every series/class still be distinguished effortlessly in both Grayscale and Deuteranopia via lightness steps, hatches, markers, or direct labels?
6. **Composition Balance:** No >15% dead whitespace canyons, duplicate shared axes removed (`sharey`/`sharex`), balanced aspect ratio?

List concrete defects (maximum 8, `panel/location -> exact defect -> concrete fix`). Fix all flagged defects in one batch and re-inspect the updated renders once before shipping.
