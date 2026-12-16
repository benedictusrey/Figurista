# Figurista v2.0 Design Specification (Approach A)

**Date:** 2026-12-16  
**Approach Selected:** Approach A — Unified Craft Engine (`skills/figurista/` single portable skill + lean `figurista.craft` engine + automated collision/ASCII-leak preflight + fresh-context visual critic + native Claude Code / Codex / Antigravity adapters + rebuilt 12-figure + hero showcase).

## 1. Visual-First Research & Design Paradigms

Figurista v2 preserves strict scientific/social data honesty and deterministic vector/raster rendering (zero generative AI images), while importing structural craft mechanisms from UI design-engineering (`/hallmark`, `/impeccable`, `/emil-design-eng`) and live inspection of 8 visual-first research publications:

| Publication / Guide | Visual Principles Distilled into Figurista v2 |
|---|---|
| **Distill** (`distill.pub`) | Calibrated neutral charcoal/slate inks, 2-hue semantic pairing, faint context + focal spotlight contrast (`zorder` + opacity separation), synchronized multi-view triptychs |
| **Nature** (`nature.com`) | Pure white ground, shared cross-panel semantic dictionary, crisp exact *P*-value brackets (`add_sig_bracket`), direct row labels on stacked distributions, strict compliance (`5–7 pt`, no gridlines, no colored text) |
| **eLife** (`elifesciences.org`) | Cohort-keyed single-hue sequential ramps (`Blues`, `Greens`), masked diagonals, Tufte `range_frame` axis bounds, external category brackets on clustered heatmaps |
| **NEJM Visual Abstracts** (`nejm.org`) | Structured 4-band visual-abstract narrative frame (masthead + deck, study-design bar, KPI block + comparative panels, conclusion strip), orthogonal color × hatch encoding, crisp signed bar labels |
| **The Pudding** (`pudding.cool`) | Warm newsprint ground (`#FAF7F2`) for editorial mode, dotted horizontal row rails, asymmetric half-canvas shading, bold focal vs muted context tick labels |
| **Our World in Data** (`ourworldindata.org`) | Declarative claim headline + explanatory subtitle, greedy push-apart 3-segment orthogonal elbow direct labels (zero detached legends), top-tick inline unit labeling, horizontal dashed gridlines only |
| **FT Visual Vocabulary** (`ft-interactive.github.io`) | Analytical-intent chart selection (deviation, ranking, distribution, change over time, correlation, part-to-whole, flow), crisp white-separated bars/bins, slope/dumbbell direct labeling |
| **Information is Beautiful / Zoonotic Web** (`informationisbeautifulawards.com`) | Inline color-keyed glyph/swatch chips in titles or y-labels, subtle curved connectors, visual proof strips embedded inside schematic figures |

## 2. Architecture & Component Contracts

1. **Wheel-Safe Self-Contained Core (`skills/figurista/core/figurista/`):**
   - `profiles/` moved inside `figurista/profiles/` and loaded via `importlib.resources.files("figurista") / "profiles"`.
   - Lean runtime dependencies (`matplotlib`, `numpy`, `Pillow`, `pypdf`, `lxml`, `jsonschema`); `pandas`, `PyYAML`, `scipy` in `[dev]`.
   - CLI entry point `[project.scripts] figurista = "figurista.__main__:main"` plus zero-install runner `skills/figurista/scripts/figurista_cli.py`.
2. **Core Bug Fixes & Visual Gate (`palette.py`, `style.py`, `preflight.py`, `export.py`, `passport.py`):**
   - Accurate SVG `viewBox` user-unit scaling + `<g>` attribute inheritance + unstroked path filtering.
   - Linux/macOS/Windows font resolution (`Arimo` -> `Liberation Sans` -> `DejaVu Sans` on `neutral`) and PDF `TimesNewRomanPS` normalization.
   - Enforced `alt_text_required`, `mixed`/`line` DPI, `0 w` PDF hairlines, `.tif`/`.jpeg` normalization, cyclic Form XObject guard, `--width graphical_abstract` CLI support, and strict missing-data `FileNotFoundError` in `passport.py`.
   - Calibrated slate-charcoal ink hierarchy (`#181c24`, `#4a5160`, `#3a414d`), `EDITORIAL` + `FIVE` + `GRAYS` palettes with contrast-safe `Ink.stroke` (`>= 3.0` on white), distinct `spotlight` vs `editorial` vs `journal` vs `monochrome` modes, physical-offset `panel_label`.
   - Mechanical `check_figure(fig, profile)` catching text/tick overlaps (`layout.collision`), canvas edge clips, and raw ASCII leaks (`text.ascii_leak` for `um`/`um2`, `-log10`, `->`, etc.).
3. **Craft Primitives (`figurista.craft`):**
   - `typo`, `range_frame`, `inline_top_unit`, `raincloud`, `direct_labels`, `callout_label`, `regime_band`, `sig_bracket`, `editorial_header`, `source_footer`, `flow_box`, `flow_arrow`, `contact_sheet`.
4. **Unified Cross-Platform Skill (Approach A):**
   - 1 portable `skills/figurista/SKILL.md` (zero `${CLAUDE_SKILL_DIR}`, relative links, standard YAML frontmatter), 4 code-backed playbooks, 5 concise references (`craft-floor.md`, `visual-modes.md`, `review-figure.md`, `harnesses.md`, `integrity.md` + `sources.yaml`).
   - Native distribution adapters for **Claude Code** (`.claude-plugin/`), **Codex** (`.agents/skills/figurista`), and **Antigravity** (root `plugin.json` + `assets/logo.svg` + `skills/`), installed safely via `tools/install.py`.
5. **Repo Hygiene:**
   - Binary corpus images (`inputs/corpus-figures/**/*.png|jpg`) gitignored (keeping `ATTRIBUTION.csv` and `tools/fetch_inputs.py`), duplicate `inputs/datasets/`, dead `evals/scenarios/`, and scratch `outputs/behavior-checks/` removed.
