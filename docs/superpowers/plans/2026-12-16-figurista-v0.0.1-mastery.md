# Figurista v0.0.1 Mastery Implementation Plan

## Objective
Fix all 20 `/ponytail-audit` + `/systematic-debugging` bugs/fallbacks/stalls, upgrade Figurista's design intelligence (`advise.py`), spatial layout engine (`craft.py`), and High-IF geometric preflight gate (`preflight.py`), update skill docs + `README.md` with the researcher communication punchline, re-art-direct all 12 showcase figures + `hero-before-after.png` to Nature/Science/Lancet/APSR/Economist `>= 9.0/10` craft verified by a hypercritical High-IF visual reviewer agent, and pass full whole-branch code review + packaging/CLI/privacy verification on branch `feat/figurista-v0.0.1`.

## Global Constraints
- Branch: `feat/figurista-v0.0.1` (do not push, tag, or publish).
- Never modify `Figurista_development plan.md` or historical `docs/superpowers/*v2*`.
- Preserve `README.md` line: `"Independent project. Not affiliated with or endorsed by any publisher."`
- Follow `/ponytail` minimal-diff discipline and RED->GREEN TDD per task.

## Tasks
1. **Task 1 — Systematic Debugging & Core Reliability Fixes:** Harden `__main__.py` (directories & corrupt files return exit 2 cleanly), atomic unique-temp `export.write_tiff` + single RGB flatten, `style.panel_label -> Text`, atomic `tools/fetch_inputs.py` fallback URL recording & swap, remove dead `tune_notes` & empty-split guard in `corpus/analysis.py`, wire `has_red_green` + remove unused imports in `tools/`, normalize paired raster formats in `evals/run.py`.
2. **Task 2 — Design Intelligence (`advise.py`):** Reject binaries cleanly, safe single-pass streaming CSV with ragged-row hazard, exclude unique unit-ID columns from `cat_cols`, add label-bloat detection, route wide matrices -> heatmap and `n<=2` summaries -> dot/lollipop, clamp `width_slot` to `prof.widths_mm` (`nathumbehav`), strip `"editorial_header"` when `"title inside"` forbidden (`science`).
3. **Task 3 — Spatial & Typographic Craft (`craft.py`):** Add `_rc_font_pt`, `wrap_axis_labels`, `set_wrapped_yticks`, `attach_colorbar`; make all helper font defaults profile-aware; make `aligned_table` safe on shared axes + data-locked coords + auto row scaling; exact pixel-space `direct_labels(auto_xlim=True)` + marker padding; tight-gutter clamp in `align_panel_labels`; shared-axis-safe `range_frame`; fix chained `typo("10 x 20 x 30")`; validate `raincloud` options; drop `0.08` data-unit cap in `flow_box`; single-draw multiline `place_callouts`; `_to_rgb` white composite in `contact_sheet`.
4. **Task 4 — High-IF Preflight Gate (`preflight.py`):** Fix SVG comment/PI crash, inherited Form XObject `Do` line widths, directory/unsupported `fail`, `apsr` omitted-colors `warn`, separate `"elsevier (GA)"` in `match()`, `constrained_layout` collapse check, `_figurista_header` check, plus `layout.geometry`, `layout.label_bloat`, `layout.gutter_balance`, `layout.occlusion` (curve intersections), `layout.axis_integrity` (overhang + non-uniform ticks), and `layout.box_pad`.
5. **Task 5 — Skill Docs, Recipes & `README.md` Punchline.**
6. **Task 6 — 100x High-IF Art Direction of All 12 Showcases + Hero Banner (0 FAIL, 0 WARN).**
7. **Task 7 — Hypercritical High-IF Visual Reviewer Loop (`13/13 >= 9.0/10` `ship`).**
8. **Task 8 — Whole-Branch Code Review & Final Comprehensive Verification (`pytest`, zipped-wheel import, installer + standalone CLI, privacy/policy scan, clean git tree).**
