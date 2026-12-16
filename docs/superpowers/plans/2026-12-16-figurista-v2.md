# Figurista v2.0 Implementation Plan (Approach A: Unified Craft Engine + Cross-Platform Claude Code / Codex / Antigravity)

> **For agentic workers:** Execute task-by-task inline using `/executing-plans` + `/ponytail` + TDD (`superpowers:test-driven-development`). Track progress in `.superpowers/sdd/2026-12-16-figurista-v2/progress.md`. Never edit on `main`; create branch `feat/figurista-v2` from `feat/figurista-v1` (`5fc27ca`).

**Goal:** Transform Figurista from a fragmented 34-skill compliance wrapper into a lean, rock-solid, publication-grade research figure engine (Approach A: 1 unified skill + 4 code-backed playbooks + `figurista.craft` primitives + automated collision/ASCII-leak preflight + fresh-context visual critic + native Claude Code / Codex / Antigravity adapters + rebuilt 12 showcase figures and hero banner).

**Spec:** `docs/superpowers/specs/2026-12-16-figurista-v2-design.md`

**Global Constraints:**
- Windows PowerShell 5.1 (`;` not `&&`/`||`); always run `./.venv/Scripts/python.exe` and `./.venv/Scripts/pytest.exe`.
- No generative AI images anywhere; zero network calls in `figurista` core; journal numbers only in `profiles/*.json`; never use `bbox_inches="tight"`; never commit personal paths/names, `.github/workflows/`, or push/publish without owner consent; never inspect all 13 showcase PNGs directly in main context (delegate bulk pixel review to subagent).

## Tasks
1. **Task 1:** Branch setup, spec/plan docs, wheel-safe `importlib.resources` profile packaging, `scripts/figurista_cli.py`, `pyproject.toml` lean deps + script entry, repo lean-down (`inputs/corpus-figures` binary gitignore, remove `outputs/behavior-checks/`, `inputs/datasets/`, `evals/scenarios/`).
2. **Task 2:** Fix all core audit bugs (`preflight.py` SVG 25% bug & `<g>` inheritance & unstroked paths, `TimesNewRomanPS`, `alt_text_required`, `mixed`/`line` DPI, `0 w` hairlines, `.tif`/`.jpeg`, cyclic Form XObjects, `match()` single-parse speedup, `check_figure()` `layout.collision` & `text.ascii_leak`, `format_report()`; `palette.py` `EDITORIAL` + `Ink.stroke` + strict hex validation + distinct `spotlight`; `style.py` non-intrusive backend + `Liberation Sans`/`DejaVu Sans` fallback + calibrated ink tokens + physical `panel_label`; `export.py` clean sidecar `[]`; `passport.py` strict file check + `figurista` version; `__main__.py` `graphical_abstract` + `--colors` validation).
3. **Task 3:** Build `skills/figurista/core/figurista/craft.py` (`typo`, `range_frame`, `inline_top_unit`, `raincloud`, `direct_labels`, `callout_label`, `regime_band`, `sig_bracket`, `editorial_header`, `source_footer`, `flow_box`, `flow_arrow`, `contact_sheet`) with full TDD tests in `tests/test_craft.py`.
4. **Task 4:** Fix `evals/run.py` + `evals/score.py` (RGBA white-composite, multi-arm combinations, winner validation, unblinding), fix `corpus/analysis.py` + `tools/code_corpus.py` + `corpus/codebook.md` + `corpus/findings.md`, and replace `05-benchmark` fake jitter data with deterministic `audit()` measurements.
5. **Task 5:** Consolidate Approach A cross-platform skill (`skills/figurista/SKILL.md`, 4 code-backed playbooks, 5 concise references + updated `sources.yaml`), Antigravity `plugin.json` + `assets/logo.svg`, `.claude-plugin/`, and `tools/install.py` supporting `claude`, `codex`, and `antigravity`. Delete 33 redundant skills, 42 stub recipes, `build_house_skills.py`, and `install_short_names.py`.
6. **Task 6:** Rebuild all 12 showcase figures (`01`..`12`) + `tools/build_hero.py` (`hero-before-after.png`), regenerate `outputs/preflight-summary.md`, update `README.md`, `CHANGELOG.md`, `CITATION.cff`, and `tests/test_showcase.py`.
7. **Task 7:** Fresh-context Visual Craft Critic v2 across all 13 PNGs (+ polish pass if needed), skill RED/GREEN pressure verification via subagents, offline wheel + cross-platform installer verification, privacy scan, full `pytest` run, and fresh-context Whole-Branch Code Review v2.
