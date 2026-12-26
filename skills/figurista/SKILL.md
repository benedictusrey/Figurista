---
name: figurista
description: Use when turning scientific or social-science data into publication figures, graphical abstracts, or methodological diagrams, or when auditing or polishing an existing figure for journal compliance.
---

# Figurista

Design and verify publication-grade scientific and social-science figures with zero chartjunk, zero collisions, zero false claims, and deterministic Python code.

## Modes, Journals, and Actions

- **Journals** (`core/figurista/profiles/`): `nature`, `nature-extended`, `nathumbehav`, `science`, `pnas`, `elsevier`, `plos`, `apsr`, `neutral`. Never guess unverified journals (`load_profile` refuses cleanly).
- **Visual Styles (`look` × `mode`):**
  - `look` selects palette/encoding: `journal` (`FIVE` max-5 CVD+gray), `editorial` (rich newsroom inks), `spotlight` (focal series + muted slate context), `monochrome` (high-contrast grayscale).
  - `mode` selects framing: `journal` (white ground, crisp minimal L-spines) vs. `editorial` (cream paper + faint y-gridlines where allowed, plus `editorial_header` / `source_footer`).
- **Actions**: `draft` (default full build + preflight + critic), `critique` / `polish` (surgical line-pinpointed repair of overlaps, stacking, alignment, dead space), `bolder` (focal spotlight + raincloud/triptych framing), `abstract` (PRISMA/CONSORT or graphical abstract), `advise` / `check` / `match` / `score` / `diagnose` ([scripts/figurista_cli.py](./scripts/figurista_cli.py)).

## Workflow (Follow Every Step in Order)

1. **Inspect data & get a blueprint first (read-only).** Run:
   ```bash
   python ./scripts/figurista_cli.py advise <data.csv> --journal <name> --claim "<finding>"
   ```
   Check per-group `n`, repeated unit IDs, skewness, missing counts, and PII before plotting. If unit of `n` is ambiguous or data contradicts the claim, stop and ask one focused question.
2. **Write `figure-brief.yaml` & load the playbook.** Record claim, comparison, unit of `n`, uncertainty metric, missingness, `journal`, `look`, `mode`, and `width`. Open the matching playbook:
   - Distributions, time series, clinical survival -> [scientific-distributions-trends.md](./recipes/scientific-distributions-trends.md)
   - Omics, heatmaps, microscopy, multi-view triptychs -> [scientific-omics-imaging.md](./recipes/scientific-omics-imaging.md)
   - Coefficients, DiD event studies, Likert, maps, surveys -> [social-inference-surveys.md](./recipes/social-inference-surveys.md)
   - PRISMA/CONSORT flowcharts & graphical abstracts -> [diagrams-abstracts.md](./recipes/diagrams-abstracts.md)
3. **Read the non-negotiables.** Apply [craft-floor.md](./references/craft-floor.md), [visual-modes.md](./references/visual-modes.md), and [integrity.md](./references/integrity.md). Never generate AI images, never use `bbox_inches="tight"`, and obey journal overrides (`nature` forbids gridlines and colored text; `apsr` requires grayscale + `<stem>.alt-text.md`).
4. **Build in deterministic code (prevent defects pre-draw).** Compose using `figurista.style` (`figure`, `Z_BAND`..`Z_INSET`), `figurista.palette` (`pick`, `simulate_hex`), `figurista.typography` (`smart_typo`, `balance_headline`, `ensure_mathtext_floor`, `auto_table_layout`), `figurista.spatial` (`pack_labels_1d`, `ObstacleGrid`, `find_free_pocket`, `smart_annotate`, `smart_note`, `auto_headroom`), `figurista.imaging` (`normalize_contrast`, `smart_crop_roi`, `smart_scale_bar`, `composite_fluorescence`, `add_zoom_inset`), `figurista.craft` (`raincloud`, `set_wrapped_yticks`, `wrap_axis_labels`, `attach_colorbar`, `direct_labels(..., auto_xlim=True)`, `place_callouts`, `align_panel_labels`, `aligned_table(..., auto_layout=True)`, `ref_line`, `halo_text`, `regime_band`, `sig_bracket`, `flow_box`, `flow_arrow`, `typo`, `range_frame`, `inline_top_unit`, `editorial_header`, `source_footer`), and `figurista.export.export`. Fonts default to the active journal profile; wrap long/parenthetical y-labels (`>18–22` chars), attach colorbars flush via `attach_colorbar`, keep every point/bar inside uniform axis bounds (`0` spine overhang), and never stamp text across primary curves.
5. **Run offline critic, preflight & surgical token-saving diagnose loop.** Call `figurista.preflight.check_figure(fig, profile)` before closing the figure, export, write `<stem>.alt-text.md` if required, then run:
   ```bash
   python ./scripts/figurista_cli.py check <file> --journal <name> --width <slot>
   python ./scripts/figurista_cli.py score <figure.py> --journal <name> --width <slot>
   ```
   If `check` fails or `score` falls below `9.0` (`revise`/`polish`), run the surgical diagnostician instead of re-reading the full script or full-page image:
   ```bash
   python ./scripts/figurista_cli.py diagnose <figure.py> --journal <name> --crops ./crops
   ```
   Edit ONLY the flagged line windows using the exact `FIX:` suggestions and tiny zoomed crop tiles (`<= 20%` image area), then re-run `score` until `ship` (`>= 9.0`, `0` defects).
6. **Run ONE final fresh-context 4-Point Peer-Reviewer Critique.** Only after `check` and `score` return `ship`, build the 3-view proof (`Original | Grayscale | Deuteranopia`) via `figurista.craft.contact_sheet(png_path, out_path)` (takes a rendered `.png`, not `.pdf`) and inspect once using [review-figure.md](./references/review-figure.md) (dispatch a fresh read-only critic on supported harnesses; see [harnesses.md](./references/harnesses.md)). Fix any remaining visual nuance surgically and re-verify.
7. **Deliver the reproducible bundle.** Ship exported vector/raster files, standalone `.py` script, `figure-brief.yaml`, `<stem>.passport.md` (`write_passport(stem, brief, profile, data, script, ai_tool=...)`), legend/alt-text draft, and passing preflight report.
