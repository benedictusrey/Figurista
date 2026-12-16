---
name: figurista
description: Use when turning scientific or social-science data into publication figures, graphical abstracts, or methodological diagrams, or when auditing or polishing an existing figure for journal compliance.
---

# Figurista

Design and verify publication-grade scientific and social-science figures with zero chartjunk, zero collisions, and deterministic Python code.

## Modes, Journals, and Actions

- **Journals** (in `core/figurista/profiles/`): `nature`, `nature-extended`, `nathumbehav`, `science`, `pnas`, `elsevier`, `plos`, `apsr`, `neutral`. Never guess unverified journals (`load_profile` refuses cleanly).
- **Visual Modes**: `journal` (Nature/Science/eLife precision), `editorial` (Economist/OWID/Pudding declarative header + regime bands + direct callouts), `spotlight` (focal series in primary ink, context in stepped slate), `monochrome` (high-contrast grayscale).
- **Actions**: `draft` (default: full build + preflight + visual critic), `critique` / `polish` (visual defect repair), `bolder` (upgrade weak visual hierarchy via focal spotlight or raincloud/triptych framing), `abstract` (graphical abstract / PRISMA / CONSORT diagram), `check` / `match` (CLI preflight via [scripts/figurista_cli.py](./scripts/figurista_cli.py)).

## Workflow (Follow Every Step in Order)

1. **Inspect data read-only.** Check sample sizes (`n`), missing counts, repeated observations per participant, and PII before plotting. If unit of `n` is ambiguous or data contradicts the claim, stop and ask one focused question.
2. **State the claim & pick the playbook.** Write `figure-brief.yaml` (claim, comparison, unit of `n`, uncertainty type, missingness, journal, width slot). Load the matching playbook:
   - Distributions, time series, clinical survival -> [scientific-distributions-trends.md](./recipes/scientific-distributions-trends.md)
   - Omics, heatmaps, microscopy, multi-view triptychs -> [scientific-omics-imaging.md](./recipes/scientific-omics-imaging.md)
   - Coefficients, DiD event studies, Likert, maps, surveys -> [social-inference-surveys.md](./recipes/social-inference-surveys.md)
   - PRISMA/CONSORT flowcharts & graphical abstracts -> [diagrams-abstracts.md](./recipes/diagrams-abstracts.md)
3. **Read the non-negotiables.** Apply [craft-floor.md](./references/craft-floor.md), [visual-modes.md](./references/visual-modes.md), and [integrity.md](./references/integrity.md). Never generate AI images, never use `bbox_inches="tight"`, and obey journal overrides (`nature` forbids gridlines and colored text; `apsr` requires grayscale and `<stem>.alt-text.md`).
4. **Build in deterministic code.** Use `figurista.style.figure`, `figurista.palette.pick`, `figurista.craft` (`raincloud`, `direct_labels`, `callout_label`, `regime_band`, `sig_bracket`, `flow_box`, `flow_arrow`, `typo`, `range_frame`, `inline_top_unit`, `editorial_header`, `source_footer`), and `figurista.export.export`.
5. **Run mechanical preflight.** Call `figurista.preflight.check_figure(fig, profile)` before closing the figure (catches text/tick overlaps and ASCII leaks like `um2` or `-log10`), export, write `<stem>.alt-text.md` if required, then run:
   ```bash
   python ./scripts/figurista_cli.py check <file> --journal <name> --width <slot>
   ```
   Resolve every `FAIL` before visual review.
6. **Run fresh-context visual critic.** Build the 3-view proof (`Original | Grayscale | Deuteranopia`) via `figurista.craft.contact_sheet(png_path, out_path)` (takes a rendered `.png`, not `.pdf`) and inspect using [review-figure.md](./references/review-figure.md) (dispatch a fresh read-only subagent on harnesses that support it, see [harnesses.md](./references/harnesses.md)). Fix every real defect in one pass and re-verify.
7. **Deliver the reproducible bundle.** Ship exported vector/raster files, standalone `.py` script, `figure-brief.yaml`, `<stem>.passport.md` (`write_passport(stem, brief, profile, data, script, ai_tool=...)`), legend/alt-text draft, and passing preflight report.
