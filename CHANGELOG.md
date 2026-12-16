# Changelog

All notable changes to Figurista are documented in this file.

## [0.9.0] - 2026-12-16
### Added
- Measuring Python core (`figurista.profiles`, `palette`, `style`, `export`, `preflight`, `passport`, CLI `python -m figurista check|match`).
- Verified dated journal profiles (`nature`, `nature-extended`, `nathumbehav`, `science`, `pnas`, `elsevier`, `plos`, `apsr`) plus `neutral` fallback.
- Figurista Five (`min ΔE2000 >= 20`, `min ΔL* >= 15.5`) and Figurista Gray palettes verified against Machado 2009 CVD and grayscale checks.
- Safe TIFF export with subprocess LZW compressor and automatic uncompressed RGB fallback.
- 34 stackable command skills (1 router, 12 base/abstract/story, 4 look, 5 serve, 6 taste, 6 generated house styles) + 42 scientific and social recipes.
- 240-figure CC BY Gold Corpus (`inputs/corpus-figures/`, `corpus/`) with automated build/tune coding and `corpus/findings.md`.
- 12 held-out evaluation tasks, 10 honesty traps, blinding/Wilson CI harness (`evals/`), and 12 verified G1 showcase figures (`showcase/01..12/`).
- Plugin manifests (`.claude-plugin/`) and non-destructive short-name installer (`tools/install_short_names.py`).

### Pending before 1.0.0
- Live `claude -p` G2/G3 pilot & full comparison, Claude Desktop stacking test, human Coder 2 overlap (`corpus/coder2_sheet_48.csv`), and G4 5-researcher blind judging.
