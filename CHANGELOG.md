# Changelog

All notable changes to Figurista are documented in this file.

## [2.0.0] - 2026-12-16
### Added
- Unified cross-platform Approach A skill architecture (`skills/figurista/SKILL.md`), 4 code-backed craft playbooks, `craft-floor.md`, `visual-modes.md`, `review-figure.md`, and `harnesses.md` (zero `${CLAUDE_SKILL_DIR}`, works natively on Claude Code, Codex, and Antigravity).
- Antigravity native `plugin.json` + `assets/logo.svg`, `[project.scripts] figurista`, zero-install `scripts/figurista_cli.py`, and cross-platform `tools/install.py`.
- `figurista.craft` visual-engineering module (`raincloud`, `direct_labels`, `callout_label`, `regime_band`, `sig_bracket`, `editorial_header`, `source_footer`, `flow_box`, `flow_arrow`, `range_frame`, `inline_top_unit`, `typo`, `contact_sheet`).
- `figurista.preflight.check_figure(fig)` mechanical verification for rendered text collisions/clips (`layout.collision`) and ASCII typography leaks (`text.ascii_leak`).
- Rebuilt all 12 showcase figures (`showcase/01..12/`) and `tools/build_hero.py` (`hero-before-after.png`) using `figurista.craft` and visual-journal standards (Distill, Nature, eLife, NEJM Visual Abstracts, The Pudding, OWID, FT Visual Vocabulary, IIB/Zoonotic Web).

### Fixed
- Wheel packaging of `profiles/*.json` via `importlib.resources`, lean runtime dependencies (`pandas`/`PyYAML` moved to `[dev]`).
- SVG preflight `viewBox` user-unit scaling, `<g>` inherited fonts, unstroked paths, `TimesNewRomanPS` PDF font normalization, Linux `Liberation Sans`/`DejaVu Sans` fallbacks, `alt_text_required`, `mixed`/`line` DPI, `0 w` PDF hairlines, `.tif`/`.jpeg` aliases, cyclic Form XObjects, CLI `--width graphical_abstract`, strict passport file checks, single-parse `match()`, eval RGBA compositing, and corpus regex word boundaries.
- Factual benchmark and alt-text fixes in `02-temperature`, `05-benchmark`, and `07-coefficients`.

### Removed
- 33 redundant slash-command wrapper folders, 42 stub recipes, `build_house_skills.py`, `install_short_names.py`, duplicated `inputs/datasets/`, unused `evals/scenarios/`, and scratch `outputs/behavior-checks/`; gitignored re-fetchable `inputs/corpus-figures/` binaries.

## [0.9.0] - 2026-12-16
### Added
- Initial measuring core, 34 commands, 42 recipes, 240-figure CC BY Gold Corpus, eval harness, and 12 G1 showcase figures.
