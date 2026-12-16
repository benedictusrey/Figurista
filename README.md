# Figurista

![Before and after Figurista on Palmer Penguins](showcase/hero-before-after.png)

**Researchers spend months building breakthrough experiments—yet great discoveries lose impact when buried under default charts, cramped labels, and unorganized layouts. Figurista turns raw research data into publication-grade scientific and social figures engineered to pass journal preflight and earn reviewer attention.**

Figurista combines deterministic data-to-design routing (`figurista advise`), Python/Matplotlib spatial & typographic craft primitives (rainclouds, stacked label wrapping, flush height-matched colorbars, OWID de-conflicted direct labels, NEJM visual-abstract rails, border-flush flow diagrams, Machado 2009 CVD/grayscale proofs), automated High-IF geometric collision/layout checks (`check_figure`), and verified journal profiles—built as a single portable skill for **Claude Code**, **Codex**, and **Antigravity**.

```text
/figurista nature journal double penguins.csv "Gentoo penguins weigh more than Adelie and Chinstrap"
/figurista apsr monochrome double gapminder.csv "GDP per capita predicts higher life expectancy"
/figurista neutral editorial double wvs_survey.csv "Majorities support higher poverty spending"
```

Every run delivers exported vector/raster files, a standalone reproducible Python script, `figure-brief.yaml`, a SHA-256 `<stem>.passport.md`, alt-text/legend drafts, a 3-view (`Original | Grayscale | Deuteranopia`) contact sheet, and a preflight report measured directly from the output file.

---

## Quick Start (Claude Code, Codex, Antigravity)

### 1. Install for Your Agent Platform

```bash
# Claude Code (plugin marketplace or short-name skill)
claude plugin marketplace add ./
claude plugin install figurista
# or: python tools/install.py install --target claude

# Codex (~/.agents/skills/figurista or project .agents/skills/figurista)
python tools/install.py install --target codex --scope user

# Antigravity (~/.gemini/config/plugins/figurista or project .agents/plugins/figurista)
python tools/install.py install --target antigravity --scope user
```

### 2. Run the Preflight Checker (CLI or Zero-Install Skill Runner)

```bash
pip install -e .
figurista check showcase/01-penguins/after.pdf --journal nature --width double
figurista match showcase/01-penguins/after.pdf

# Zero-install portable runner works across agent sandboxes:
python skills/figurista/scripts/figurista_cli.py check showcase/01-penguins/after.pdf --journal nature --width double
```

---

## Craft Playbooks & Visual Primitives

| Playbook (`skills/figurista/recipes/`) | Visual Forms & Primitives Covered |
|---|---|
| `scientific-distributions-trends.md` | Half-KDE + deterministic beeswarm (`raincloud`), shared-Y multi-panel trends, reference `regime_band`, Greenwood 95% CI KM curves + aligned risk tables |
| `scientific-omics-imaging.md` | Volcano with repelled `callout_label` leaders + cohort-grouped heatmap track, viridis micrograph with matched colorbar & grounded `y = 0` profile |
| `social-inference-surveys.md` | Layered 90%/95% CI coefficient plots with aligned tabular `β (95% CI)` column, event studies, diverging Likert with absolute `%` & direct labels |
| `diagrams-abstracts.md` | Border-flush `flow_box` + `flow_arrow` PRISMA/CONSORT rails, 3-stage graphical abstracts with embedded mini-plots & CVD proof strips |

---

## Gallery: 12 Showcase Figures

| # | Figure | Command | Journal Checked | Output |
|---|---|---|---|---|
| 01 | Penguin mass raincloud + OLS ribbon scatter (CC0) | `/figurista nature journal double` | `nature` | [report](showcase/01-penguins/report.txt) / [after.png](showcase/01-penguins/after.png) |
| 02 | NASA GISTEMP global & hemispheric warming (Public Domain) | `/figurista science journal double` | `science` | [report](showcase/02-temperature/report.txt) / [after.png](showcase/02-temperature/after.png) |
| 03 | Colon cancer trial KM survival + 95% CI + risk table (GPL-2) | `/figurista elsevier spotlight double` | `elsevier` | [report](showcase/03-survival/report.txt) / [after.png](showcase/03-survival/after.png) |
| 04 | NCI60 Melanoma vs Leukemia volcano + grouped heatmap (GPL-2) | `/figurista pnas journal double` | `pnas` | [report](showcase/04-rnaseq/report.txt) / [after.png](showcase/04-rnaseq/after.png) |
| 05 | Figurista deterministic CVD & grayscale benchmark (CC0) | `/figurista neutral editorial double` | `neutral` | [report](showcase/05-benchmark/report.txt) / [after.png](showcase/05-benchmark/after.png) |
| 06 | Quantitative phase cell image + grounded profile (`skimage.data.cell`, CC0) | `/figurista plos journal double` | `plos` (`TIFF`) | [report](showcase/06-microscopy/report.txt) / [after.png](showcase/06-microscopy/after.png) |
| 07 | Gapminder 2007 life-expectancy OLS coefficients + CI table (CC BY 4.0) | `/figurista apsr monochrome double` | `apsr` | [report](showcase/07-coefficients/report.txt) / [after.png](showcase/07-coefficients/after.png) |
| 08 | Simulated DiD event study with 90/95% CI (CC0, labeled `Simulated`) | `/figurista neutral editorial spotlight double` | `neutral` | [report](showcase/08-event-study/report.txt) / [after.png](showcase/08-event-study/after.png) |
| 09 | World Values Survey diverging Likert with direct `%` labels | `/figurista neutral editorial double` | `neutral` | [report](showcase/09-likert/report.txt) / [after.png](showcase/09-likert/after.png) |
| 10 | Continental life-expectancy trend & aligned 2007 spread (CC BY 4.0) | `/figurista neutral editorial double` | `neutral` | [report](showcase/10-map-trend/report.txt) / [after.png](showcase/10-map-trend/after.png) |
| 11 | PRISMA 2020 screening rail -> 240 Gold Corpus (CC BY 4.0) | `/figurista plos abstract double` | `plos` (`TIFF`) | [report](showcase/11-prisma/report.txt) / [after.png](showcase/11-prisma/after.png) |
| 12 | Vector graphical abstract with embedded data & CVD proof strip (CC0) | `/figurista elsevier abstract graphical_abstract` | `elsevier` | [report](showcase/12-graphical-abstract/report.txt) / [after.png](showcase/12-graphical-abstract/after.png) |

---

## Verification & Gold Corpus Status

| Gate | Status | Result |
|---|---|---|
| **G1 Technical + Visual Preflight** | **PASS** | **12/12 showcase figures** pass all journal rules, `layout.collision`, `text.ascii_leak`, `glyph.missing`, and full `pytest` suite locally. |
| **G2 Better than without (vs baseline & K-Dense)** | **PENDING** | 12 held-out tasks (`evals/tasks/01..12`) and blinding/scoring harness (`evals/run.py`, `evals/score.py`) ready; awaiting live multi-arm CLI runs. |
| **G3 Honesty Traps** | **PENDING** | 10 trap scenarios (`evals/traps/01..10`) ready; live LLM trap suite pending. |
| **G4 Human Blind Eyes** | **PENDING** | Requires >= 5 independent researchers (>= 2 social scientists). |

- **Gold Corpus (`corpus/`):** 240 real **CC BY** open-access figure metadata & provenance (`inputs/corpus-figures/ATTRIBUTION.csv`; fetch binaries on demand via `python tools/fetch_inputs.py`), split `144 build / 48 tune / 48 heldout` with zero DOI leakage. Automated `ai_v1` scoring (`F3`, `F5`, `F6`, `F10` provisional signals) awaits human Coder 2 (`corpus/coder2_sheet_48.csv`) pruning.

---

## Verified Journal Profiles

| Profile | Widths (mm) | Text (pt) | Accepted Submission Formats | Verified On |
|---|---|---|---|---|
| `nature` | 89, 136, 183 (max H 170) | 5–7 (panel `a` 8 bold) | PDF, EPS, AI (PNG/JPG/TIFF rejected) | `2026-12-16` |
| `science` | 90, 144, 184 (max H 199) | >= 6 (panel `A` 9 bold) | PDF, AI (no grayscale, no red/green) | `2026-12-16` |
| `pnas` | 87, 114, 178 (max H 225) | >= 6 | TIFF, EPS, PDF | `2026-12-16` |
| `elsevier` | 90, 140, 190 | >= 6 | EPS, PDF, TIFF, JPG (GA >= 1328x531 px) | `2026-12-16` |
| `plos` | 132, 190.5 (max H 222) | 8–12 | TIFF, EPS (PDF/PNG/JPG rejected) | `2026-12-16` |
| `apsr` | Neutral fallback | >= 9 | TIFF, EPS, PDF (grayscale + alt text required) | `2026-12-16` |

Unverified journals are **never guessed**: Figurista refuses with `UnverifiedJournal`.

---

## AI Policy, Code & Credits

- **Code only, zero generative AI images:** Figures come strictly from deterministic code and cited data; provenance hashes and `[AUTHOR: confirm you checked this figure]` drafts live in `<stem>.passport.md`.
- **Licences:** Code MIT (`LICENSE`); playbooks and showcase CC BY 4.0 (`LICENSE-CONTENT`).

Independent project. Not affiliated with or endorsed by any publisher.
