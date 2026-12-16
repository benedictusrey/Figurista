# Figurista

![Before and after Figurista on Palmer Penguins](showcase/hero-before-after.png)

**Publication figures, made to order. For scientific and social research.**

Stack a base, a journal house style, a look, a file format, and a check in one line:

```text
/scientific-resultsdata /nature-style /colorful /pdf-viz /figure-check  penguins.csv "Gentoo penguins weigh more than Adelie and Chinstrap"
/social-resultsdata /apsr-style /monochrome /submission-pack           gapminder.csv "GDP per capita predicts higher life expectancy"
```

Every run delivers the figure files, the standalone Python script, a `figure-brief.yaml`, a SHA-256 `passport.md`, legend and alt-text drafts, and a preflight report measured directly from the exported file.

---

## 30-second start

### 1. Install (plugin or short names)

```bash
# Option A: Claude Code plugin (/figurista:colorful, etc.)
claude plugin marketplace add ./
claude plugin install figurista

# Option B: Short-name commands (/colorful, /nature-style, etc.)
python tools/install_short_names.py install --target ~/.claude/skills
```

### 2. Check any existing PDF, SVG, PNG, JPG, or TIFF from the CLI

```bash
pip install -e .
python -m figurista check showcase/01-penguins/after.pdf --journal nature --width double
python -m figurista match showcase/01-penguins/after.pdf
```

---

## Recipes (42 total: 19 Scientific, 23 Social)

| Paper Section | Scientific (`skills/figurista/recipes/scientific/`) | Social (`skills/figurista/recipes/social/`) |
|---|---|---|
| **Introduction** | Mechanism so far, gap map, earlier results (small panels), scale context | Motivating trend, map of variation, theory framework, policy timeline |
| **Method** | Experiment timeline, CONSORT 2025 flow, apparatus, data pipeline, model architecture, sampling map | PRISMA 2020 flow, attrition flow, conjoint/survey task, DiD & RD diagrams, causal DAG, theme tree |
| **Results** | Raincloud / points + interval, dose response, survival + risk table, volcano + heatmap, stacked spectra, image + measurement, benchmark with seeds | Coefficient plot, predicted probabilities, event study, binned scatter, diverging Likert (with separate DK), conjoint effects, choropleth map, slope chart, network, quote-theme matrix |
| **Discussion** | Mechanism with evidence level per arrow, effect vs literature | Scope conditions, policy simulation, forest plot of earlier estimates |

---

## Gallery: 12 Showcase Figures

| # | Figure | Command | Journal Checked | Output |
|---|---|---|---|---|
| 01 | Penguin body mass & flipper length (CC0) | `/scientific-resultsdata /nature-style /colorful` | `nature` | [report](showcase/01-penguins/report.txt) / [after.png](showcase/01-penguins/after.png) |
| 02 | NASA GISTEMP global & hemispheric warming (Public Domain) | `/scientific-viz /science-style /fierce` | `science` | [report](showcase/02-temperature/report.txt) / [after.png](showcase/02-temperature/after.png) |
| 03 | Colon cancer trial KM survival + risk table (GPL-2) | `/scientific-resultsdata /elsevier-style /spotlight` | `elsevier` | [report](showcase/03-survival/report.txt) / [after.png](showcase/03-survival/after.png) |
| 04 | NCI60 Melanoma vs Leukemia volcano + heatmap (GPL-2) | `/scientific-resultsdata /pnas-style` | `pnas` | [report](showcase/04-rnaseq/report.txt) / [after.png](showcase/04-rnaseq/after.png) |
| 05 | Figurista Five CVD & grayscale benchmark (CC0) | `/scientific-resultsdata /monochrome` | `neutral` | [report](showcase/05-benchmark/report.txt) / [after.png](showcase/05-benchmark/after.png) |
| 06 | Quantitative phase cell image + line profile (`skimage.data.cell`, CC0) | `/scientific-viz /plos-style` | `plos` (`TIFF`) | [report](showcase/06-microscopy/report.txt) / [after.png](showcase/06-microscopy/after.png) |
| 07 | Gapminder 2007 life-expectancy OLS coefficients (CC BY 4.0) | `/social-resultsdata /apsr-style /monochrome` | `apsr` | [report](showcase/07-coefficients/report.txt) / [after.png](showcase/07-coefficients/after.png) |
| 08 | Simulated DiD event study (CC0, labeled `Simulated`) | `/social-resultsdata /spotlight` | `neutral` | [report](showcase/08-event-study/report.txt) / [after.png](showcase/08-event-study/after.png) |
| 09 | World Values Survey diverging Likert + missing column | `/social-resultsdata /colorful` | `neutral` | [report](showcase/09-likert/report.txt) / [after.png](showcase/09-likert/after.png) |
| 10 | Continental life-expectancy trend & 2007 range (CC BY 4.0) | `/social-introduction /fierce` | `neutral` | [report](showcase/10-map-trend/report.txt) / [after.png](showcase/10-map-trend/after.png) |
| 11 | PRISMA 2020 illustrative screening flow -> 240 Gold Corpus (CC BY 4.0) | `/social-method /plos-style` | `plos` (`TIFF`) | [report](showcase/11-prisma/report.txt) / [after.png](showcase/11-prisma/after.png) |
| 12 | Vector graphical abstract from Fig. 1 (CC0) | `/graphical-abstract /elsevier-style` | `elsevier` | [report](showcase/12-graphical-abstract/report.txt) / [after.png](showcase/12-graphical-abstract/after.png) |

---

## Test Results & Gold Corpus

| Gate | Status | Result |
|---|---|---|
| **G1 Technical Preflight** | **PASS** | **12/12 showcase figures** pass every hard rule (`outputs/preflight-summary.md`). Full `pytest` unit/integration suite passes locally. |
| **G2 Better than without (vs baseline & K-Dense)** | **PENDING** | 12 held-out tasks (`evals/tasks/01..12`) and blinding/scoring harness (`evals/run.py`, `evals/score.py`) ready; awaiting Claude Code CLI host & owner sign-off after pilot. |
| **G3 Honesty Traps** | **PENDING** | 10 trap scenarios (`evals/traps/01..10`) defined; live LLM runs await Claude Code CLI host. |
| **G4 Human Blind Eyes** | **PENDING** | Requires >= 5 independent researchers (>= 2 social scientists). |

- **Gold Corpus (`corpus/`):** 240 real **CC BY** open-access published figures across 10 scientific and social fields (`inputs/corpus-figures/`), split `144 build / 48 tune / 48 heldout` with zero DOI split leakage. Four build-split patterns (`F3` state `n`, `F5` no gridlines, `F6` CVD-safe palette, `F10` zero integrity issues) are **provisional automated-rubric signals** (`ai_v1` scoring uses those same criteria); human Coder 2 (`corpus/coder2_sheet_48.csv`) reliability pruning awaits human annotation.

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

Unverified journals (`cell`, `ieee`, `acs`, `aps`, `apa`, `sage`, `lancet`, `nejm`, `jama`, `aer`, `qje`, `econometrica`, `ajps`, `asr`) are **never guessed**: Figurista refuses with `UnverifiedJournal` or uses neutral layout settings.

---

## AI Policy & Limits

- **Code only, zero generative AI images:** All figures are drawn deterministically by Python/Matplotlib from your data.
- **Diagrams warning:** Even code-arranged vector diagrams (mechanisms, graphical abstracts) sit in a grey area at Nature and Science. Figurista delivers editable vectors, logs SHA-256 data hashes and tool versions in `<stem>.passport.md`, and gates every disclosure with `[AUTHOR: confirm you checked this figure]`.
- **Limits:** `claude` CLI is not installed on the build host so live multi-arm G2/G3 runs and human Coder 2 / G4 reviews remain pending; compressed LZW TIFF fallback writes uncompressed RGB TIFF if the compressor fails; Python 3.11+ required (R/ggplot2 planned for v1.1).

## Credits & Independence

- Code: MIT (`LICENSE`). Recipes, corpus notes, and showcase: CC BY 4.0 (`LICENSE-CONTENT`).
- Datasets & corpus figures carry explicit source links and open licences in `inputs/corpus-figures/ATTRIBUTION.csv` and `showcase/*/LICENCE.txt`.

Independent project. Not affiliated with or endorsed by any publisher.
