---
name: nature-style
description: Apply verified Nature figure dimensions, fonts, formats, and rules from the dated profile.
disable-model-invocation: true
---

# Nature House Style

Load profile `nature` via `figurista.profiles.load_profile("nature")` in `${CLAUDE_SKILL_DIR}/../figurista/core/`.

Also load `nature-extended` or `nathumbehav` when the user specifies Extended Data or Nature Human Behaviour.

## Rules in `forbids`

- background gridlines
- drop shadows
- 3D effects
- patterns or textures
- coloured text
- Type 3 fonts
- rasterized text
- PNG, JPG or TIFF for main figures
- generative AI images

## Verified sources

- https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/ (read `2026-12-16`)
- https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/ (read `2026-12-16`)
- https://www.nature.com/nature/for-authors/final-submission (read `2026-12-16`)

## Delivery gate

Run the checker before you deliver: `python -m figurista check <file> --journal nature --width <slot>`.
