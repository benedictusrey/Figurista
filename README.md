<p align="center">
  <img src="assets/Figurista.png" alt="Figurista emblem" width="96" />
</p>

<h1 align="center">Figurista</h1>

<p align="center">
  <a href="https://github.com/benedictusrey/Figurista/stargazers"><img src="https://img.shields.io/github/stars/benedictusrey/Figurista?style=flat-square&label=Stars&color=2b3140" alt="GitHub stars" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/benedictusrey/Figurista?style=flat-square&label=License&color=2b3140" alt="License" /></a>
  <a href="https://buymeacoffee.com/benedictusrey"><img src="https://img.shields.io/badge/Sponsor-Buy%20Me%20a%20Coffee-2b3140?style=flat-square&logo=githubsponsors&logoColor=ea4aaa" alt="Sponsor on Buy Me a Coffee" /></a>
</p>

<p align="center">
  <strong>Publication-grade scientific and social-science figures rendered in deterministic Python, engineered to survive journal preflight and 400% peer-review zoom.</strong>
</p>

<p align="center">
  <a href="#quick-start">Quick Start</a> ·
  <a href="#playbooks">Playbooks</a> ·
  <a href="#gallery">12-Figure Showcase</a> ·
  <a href="#journal-profiles">Journal Profiles</a> ·
  <a href="#engines">Engines & API</a> ·
  <a href="#verification">Verification</a>
</p>

<p align="center">
  <img src="assets/banner/01-hero.jpeg" alt="Figurista: Publication-grade figures for scientific and social research" width="100%" />
</p>

**Researchers spend months building breakthrough experiments, yet key findings lose impact when buried under default charts, cramped labels, and unorganized layouts.** Figurista turns raw datasets into cohesive, high-impact figures for **Claude Code**, **Codex**, and **Google Antigravity**.

```text
/figurista nature journal double penguins.csv "Gentoo penguins weigh more than Adelie and Chinstrap"
/figurista apsr monochrome double gapminder.csv "GDP per capita predicts higher life expectancy"
/figurista neutral editorial double wvs_survey.csv "Majorities support higher poverty spending"
```

Every run outputs vector/raster deliverables (`PDF`, `SVG`, `EPS`, `TIFF`), the standalone `.py` build script, `figure-brief.yaml`, a SHA-256 [`passport`](skills/figurista/core/figurista/passport.py) (`<stem>.passport.md`), alt-text/legend drafts, a 3-view (`Original | Grayscale | Deuteranopia`) contact sheet, and a file-measured preflight report.

---

<a id="quick-start"></a>
## Quick Start

### 1. Install for Claude Code, Codex, or Google Antigravity

```bash
# Claude Code (plugin marketplace or portable installer)
claude plugin marketplace add ./
claude plugin install figurista
# or: python tools/install.py install --target claude --scope user

# Codex (~/.agents/skills/figurista or project .agents/skills/figurista)
python tools/install.py install --target codex --scope user

# Google Antigravity (~/.gemini/config/plugins/figurista or project .agents/plugins/figurista)
python tools/install.py install --target antigravity --scope user
```

### 2. Inspect Data, Run Preflight & Surgical Revision Loop

```bash
pip install -e .
figurista advise showcase/01-penguins/data/penguins.csv --journal nature --claim "Gentoo weigh more than Adelie"
figurista check showcase/01-penguins/after.pdf --journal nature --width double
figurista score showcase/01-penguins/figure.py --journal nature --width double
figurista diagnose showcase/01-penguins/figure.py --journal nature --crops ./crops
figurista match showcase/01-penguins/after.pdf

# Zero-install portable CLI (works directly inside sandboxed agents):
python skills/figurista/scripts/figurista_cli.py advise showcase/01-penguins/data/penguins.csv --journal nature
python skills/figurista/scripts/figurista_cli.py score showcase/01-penguins/figure.py --journal nature
python skills/figurista/scripts/figurista_cli.py diagnose showcase/01-penguins/figure.py --journal nature --crops ./crops
```

---

<a id="playbooks"></a>
## Natural & Social Science Playbooks

<p align="center">
  <img src="assets/banner/02-features.jpeg" alt="Figurista: One skill across natural and social science" width="100%" />
</p>

| Playbook (`skills/figurista/recipes/`) | Visual Forms & Spatial Primitives |
|---|---|
| [scientific-distributions-trends.md](skills/figurista/recipes/scientific-distributions-trends.md) | Clipped half-KDE + deterministic beeswarm (`raincloud`), shared-Y bivariate scatter, reference `regime_band`, Greenwood 95% CI survival + `aligned_table` risk rows |
| [scientific-omics-imaging.md](skills/figurista/recipes/scientific-omics-imaging.md) | Volcano plots with repelled `callout_label`/`place_callouts` leaders + cohort-split heatmaps, viridis micrographs with flush `attach_colorbar` & `y = 0` profiles |
| [social-inference-surveys.md](skills/figurista/recipes/social-inference-surveys.md) | `set_wrapped_yticks` layered 90%/95% CI forest plots + tabular `β (95% CI)` columns, DiD event studies, diverging Likert with direct `%` & `Net gap` (`align_panel_labels`) |
| [diagrams-abstracts.md](skills/figurista/recipes/diagrams-abstracts.md) | Border-flush `flow_box` + `flow_arrow` PRISMA/CONSORT rails and 3-stage graphical abstracts combining live mini-plots, effect brackets & CVD proof strips |

---

<a id="gallery"></a>
## Showcase Gallery (12 Publication Figures · 0 FAIL / 0 WARN)

<details>
<summary>View lossless <code>before.png</code> → <code>after.png</code> Palmer Penguins preflight benchmark rendered by code</summary>
<p align="center">
  <img src="showcase/hero-before-after.png" alt="Deterministic before-and-after benchmark on Palmer Penguins" width="100%" />
</p>
</details>

| # | Showcase & Data Attribution | Journal / Mode | Width & Format | Inspect |
|---|---|---|---|---|
| 01 | Penguin mass raincloud + OLS scatter (CC0) | `nature` / `journal` | `double` (`PDF`) | [code](showcase/01-penguins/figure.py) · [report](showcase/01-penguins/report.txt) · [image](showcase/01-penguins/after.png) |
| 02 | NASA GISTEMP global & hemispheric warming (Public Domain) | `science` / `journal` | `double` (`PDF`) | [code](showcase/02-temperature/figure.py) · [report](showcase/02-temperature/report.txt) · [image](showcase/02-temperature/after.png) |
| 03 | Colon cancer KM survival + 95% CI + risk table (GPL-2) | `elsevier` / `spotlight` | `double` (`PDF`) | [code](showcase/03-survival/figure.py) · [report](showcase/03-survival/report.txt) · [image](showcase/03-survival/after.png) |
| 04 | NCI-60 Melanoma vs Leukemia volcano + grouped heatmap (GPL-2) | `pnas` / `journal` | `double` (`PDF`) | [code](showcase/04-rnaseq/figure.py) · [report](showcase/04-rnaseq/report.txt) · [image](showcase/04-rnaseq/after.png) |
| 05 | Figurista deterministic CVD & grayscale benchmark (CC0) | `neutral` / `editorial` | `double` (`PDF`) | [code](showcase/05-benchmark/figure.py) · [report](showcase/05-benchmark/report.txt) · [image](showcase/05-benchmark/after.png) |
| 06 | Quantitative phase cell image + grounded profile (`skimage`, CC0) | `plos` / `journal` | `double` (`TIFF LZW`) | [code](showcase/06-microscopy/figure.py) · [report](showcase/06-microscopy/report.txt) · [image](showcase/06-microscopy/after.png) |
| 07 | Gapminder 2007 life-expectancy OLS coefficients + CI table (CC BY 4.0) | `apsr` / `monochrome` | `double` (`PDF + alt text`) | [code](showcase/07-coefficients/figure.py) · [report](showcase/07-coefficients/report.txt) · [image](showcase/07-coefficients/after.png) |
| 08 | DiD event study with 90/95% CI (`Simulated` disclosed, CC0) | `neutral` / `spotlight` | `double` (`PDF`) | [code](showcase/08-event-study/figure.py) · [report](showcase/08-event-study/report.txt) · [image](showcase/08-event-study/after.png) |
| 09 | World Values Survey diverging Likert + direct `%` labels | `neutral` / `editorial` | `double` (`PDF`) | [code](showcase/09-likert/figure.py) · [report](showcase/09-likert/report.txt) · [image](showcase/09-likert/after.png) |
| 10 | Continental life-expectancy trend & 2007 IQR spread (CC BY 4.0) | `neutral` / `editorial` | `double` (`PDF`) | [code](showcase/10-map-trend/figure.py) · [report](showcase/10-map-trend/report.txt) · [image](showcase/10-map-trend/after.png) |
| 11 | PRISMA 2020 screening rail -> 240 Gold Corpus (CC BY 4.0) | `plos` / `abstract` | `double` (`TIFF LZW`) | [code](showcase/11-prisma/figure.py) · [report](showcase/11-prisma/report.txt) · [image](showcase/11-prisma/after.png) |
| 12 | Graphical abstract with embedded raincloud & CVD proof strip (CC0) | `elsevier` / `abstract` | `double PDF + GA JPG` | [code](showcase/12-graphical-abstract/figure.py) · [report](showcase/12-graphical-abstract/report.txt) · [image](showcase/12-graphical-abstract/after.png) |

---

<a id="journal-profiles"></a>
## Referee Rigor & Verified Journal Profiles

<p align="center">
  <img src="assets/banner/03-highlights.jpeg" alt="Figurista: Built for 400% referee zoom, CVD and grayscale separation" width="100%" />
</p>

Journal rules come strictly from saved publisher HTML/PDF snapshots ([inputs/journals/manifest.csv](inputs/journals/manifest.csv)). Unverified journals are **never guessed**: `load_profile(...)` refuses cleanly with `UnverifiedJournal`.

| Profile (`profiles/*.json`) | Widths (mm) | Text (pt) | Accepted Formats & Hard Rules | Verified |
|---|---|---|---|---|
| `nature` | 89, 136, 183 (max H 170) | 5–7 (`a` 8 bold) | PDF, EPS, AI (PNG/JPG/TIFF rejected; no gridlines or colored text) | `2026-12-16` |
| `nature-extended` | Neutral fallback | 5–7 (`a` 8 bold) | JPG, TIFF, EPS (300 DPI, <= 10 MB) | `2026-12-16` |
| `nathumbehav` | 180 (double) | 5–7 (`a` 8 bold) | PDF, EPS, AI (300 DPI raster; stats & `n` required) | `2026-12-16` |
| `science` | 90, 144, 184 (max H 199) | >= 6 (`A` 9 bold) | PDF, AI (no grayscale, no red/green, no interior title) | `2026-12-16` |
| `pnas` | 87, 114, 178 (max H 225) | >= 6 | TIFF, EPS, PDF (600–1000 DPI raster) | `2026-12-16` |
| `elsevier` | 90, 140, 190 | >= 6 | EPS, PDF, TIFF, JPG (GA >= 1328x531 px at 500 DPI) | `2026-12-16` |
| `plos` | 132, 190.5 (max H 222) | 8–12 | TIFF, EPS (PDF/PNG/JPG rejected; <= 10 MB) | `2026-12-16` |
| `apsr` | Neutral fallback | >= 9 | TIFF, EPS, PDF (grayscale + `<stem>.alt-text.md` required) | `2026-12-16` |
| `neutral` | 89, 183 | 6–8 (`a` 8 bold) | PDF, SVG, PNG, JPG, TIFF, EPS | `Default` |

---

<a id="engines"></a>
## Deterministic Engines & Python API (`v0.0.2`)

<p align="center">
  <img src="assets/banner/04-engines.jpeg" alt="Figurista: Deterministic engines (Design Router, Spatial Craft Engine, High-IF Preflight Gate)" width="100%" />
</p>

| Module (`skills/figurista/core/figurista/`) | Entrypoints & Primitives | Responsibility |
|---|---|---|
| **Design Router** (`advise.py`) | `figurista advise <data.csv> --journal <name>` | Read-only CSV/TSV profiling (`n`, skewness, missingness, unique-ID filtering, ragged rows, label bloat), chart-family routing, width clamping (`nathumbehav`), header suppression (`science`). |
| **Typography Engine** (`typography.py`) | `smart_typo`, `balance_headline`, `measure_text_px`, `ensure_mathtext_floor`, `auto_table_layout` | Scientific Unicode/mathtext normalization, DP widow-free title wrapping, `TextPath` glyph sizing, profile-aware subscript floor lift, and glyph-measured flush-bottom table headers (`aligned_table(..., auto_layout=True)`). |
| **Spatial Solver** (`spatial.py`) | `pack_labels_1d`, `ObstacleGrid`, `find_free_pocket`, `smart_annotate`, `smart_note`, `auto_headroom` | Exact `O(n)` PAVA convex 1D label packing, `72x96` summed-area obstacle grid with vectorized leader-crossing rejection, quadrant-bounded non-crossing callouts, and automatic bracket headroom. |
| **Imaging Engine** (`imaging.py`) | `normalize_contrast`, `smart_crop_roi`, `smart_scale_bar`, `composite_fluorescence`, `add_zoom_inset` | Percentile/gamma contrast calibration, hot-pixel-safe tight ROI cropping, lowest-variance auto-contrast scale bars, CVD-safe Magenta/Cyan/Amber fluorescence compositing, and linked zoom insets. |
| **Craft & Palette** (`craft.py`, `style.py`, `palette.py`) | `figure`, `pick`, `raincloud`, `set_wrapped_yticks`, `attach_colorbar`, `direct_labels`, `aligned_table`, `align_panel_labels`, `range_frame`, `ref_line`, `regime_band`, `sig_bracket`, `flow_box`, `flow_arrow`, `contact_sheet` | Journal-bounded typography (`fig._figurista_min_pt`), zero-overhang trimmed spines, Machado (2009) CVD & BT.709 grayscale (`FIVE`, `EDITORIAL`). |
| **Preflight, Critic & Surgical Diagnose** (`preflight.py`, `critic.py`, `diagnose.py`, `export.py`, `passport.py`) | `check_figure`, `export`, `check`, `match`, `score_figure`, `diagnose_script`, `write_passport` | Calibrated offline 8-axis visual critic (`figurista score`, 0 LLM tokens), AST + runtime line-pinpointed surgical defect packets with zoomed crop tiles (`figurista diagnose`, `85.1%` mean revision token reduction), atomic exports, and SHA-256 provenance. |

```python
from figurista.craft import align_panel_labels, raincloud, range_frame, sig_bracket
from figurista.export import export
from figurista.palette import pick
from figurista.preflight import check, check_figure
from figurista.profiles import load_profile
from figurista.style import figure

prof = load_profile("nature")
inks = pick(3, "journal")
with figure(prof, "double", 76, look="journal") as fig:
    ax = fig.add_subplot()
    _, y_hi = raincloud(ax, groups, [0, 1, 2], inks)
    sig_bracket(ax, 0, 2, y_hi + 120, "+1,375 g vs. Adelie")
    range_frame(ax, (0.0, 2.0), (2500.0, 6500.0))
    align_panel_labels(fig, [ax], prof)
    extra = check_figure(fig, prof)
    [pdf, png] = export(fig, out_dir / "figure1", prof, ["pdf", "png"])
report = check(pdf, prof, width="double", colors=[i.fill for i in inks], extra_findings=extra)
```

---

<a id="verification"></a>
## Verification, Gold Corpus & Governance

| Gate | Status | Result |
|---|---|---|
| **G1 Technical + Visual Preflight** | **PASS** | **12/12 showcase figures** pass with **0 FAIL / 0 WARN** ([outputs/preflight-summary.md](outputs/preflight-summary.md)), `124` passing `pytest` tests, **12/12 `ship`** on offline 8-axis critic (`9.99/10` mean vs `6.98/10` broken suite, `+3.01` pts separation), **9.62/10** mean on upgraded flagship visual audit (`5/5` at `9.6–9.7/10`; `9.40/10` `v0.0.1` baseline across all 13 PNGs), and **85.1%** mean revision token reduction (`77.4%–92.4%`) via `figurista diagnose`. |
| **G2 Better than without** | **PENDING** | 12 held-out tasks (`evals/tasks/01..12`) and blinding/scoring harness (`evals/run.py`, `evals/score.py`) ready; awaiting live multi-arm CLI runs. |
| **G3 Honesty Traps** | **PENDING** | 10 trap scenarios (`evals/traps/01..10`) ready; live LLM trap runs pending (programmatic traps verified in `pytest`). |
| **G4 Human Blind Eyes** | **PENDING** | Requires >= 5 independent researchers (>= 2 social scientists). |

- **Gold Corpus (`corpus/`):** 240 real **CC BY** open-access figure metadata & provenance ([inputs/corpus-figures/ATTRIBUTION.csv](inputs/corpus-figures/ATTRIBUTION.csv); fetch binaries on demand via `python tools/fetch_inputs.py`), split `144 build / 48 tune / 48 heldout` with zero DOI leakage. Provisional `ai_v1` signals (`F3`, `F5`, `F6`, `F10`) await human Coder 2 (`corpus/coder2_sheet_48.csv`) pruning.
- **Code-only provenance, zero generative AI chart pixels:** All figures run from deterministic code and cited data, paired with SHA-256 provenance and `[AUTHOR: confirm you checked this figure]` review prompts in `<stem>.passport.md`.
- **Contributing & Security:** Contributions, new journal profiles, and showcase submissions follow [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md); report security concerns privately via [SECURITY.md](SECURITY.md).
- **Citation & Licences:** Cite via [CITATION.cff](CITATION.cff). Code licensed under MIT ([LICENSE](LICENSE)); playbooks, profiles, and showcase media under CC BY 4.0 ([LICENSE-CONTENT](LICENSE-CONTENT)).

Independent project. Not affiliated with or endorsed by any publisher.
