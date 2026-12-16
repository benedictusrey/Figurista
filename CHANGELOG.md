# Changelog

All notable changes to Figurista are documented in this file.

## [0.0.1] - 2026-12-16
### Added
- Unified cross-platform skill architecture (`skills/figurista/SKILL.md`), 4 code-backed craft playbooks, `craft-floor.md`, `visual-modes.md`, `review-figure.md`, and `harnesses.md` (portable across Claude Code, Codex, and Antigravity).
- Antigravity native `plugin.json` + `assets/logo.svg`, `[project.scripts] figurista`, zero-install `scripts/figurista_cli.py`, and cross-platform `tools/install.py` (`--force`, junction/symlink/traversal guards).
- `figurista.advise` read-only data profiler & chart-grammar router (`figurista advise <data> --journal <j>`) grounded in From Data to Viz, Claus Wilke, Datawrapper, and Rougier.
- `figurista.craft` spatial & visual-engineering engine (`raincloud`, `direct_labels`, `place_callouts`, `align_panel_labels`, `aligned_table`, `ref_line`, `halo_text`, `callout_label`, `regime_band`, `sig_bracket`, `editorial_header`, `source_footer`, `flow_box`, `flow_arrow`, `range_frame`, `inline_top_unit`, `typo`, `contact_sheet`).
- `figurista.preflight.check_figure(fig, profile)` live visual coherence gate enforcing profile typography/forbids, tick bounds, data/box occlusion, row alignment, dead-space axes, and ASCII leak detection.
- `figurista.palette` CVD simulation (`simulate_rgb`, `simulate_hex`, `per_cvd_delta_e`) alongside `FIVE` and `EDITORIAL` palettes.
- Verified journal profile suite (`nature`, `nature-extended`, `nathumbehav`, `science`, `pnas`, `elsevier`, `plos`, `apsr`, `neutral`), 240-figure CC BY Gold Corpus metadata, eval harness, and 12 art-directed showcase figures + `showcase/hero-before-after.png`.
