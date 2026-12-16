---
name: science-style
description: Apply verified Science Family figure dimensions, fonts, formats, and rules from the dated profile.
disable-model-invocation: true
---

# Science Family House Style

Load profile `science` via `figurista.profiles.load_profile("science")` in `${CLAUDE_SKILL_DIR}/../figurista/core/`.

## Rules in `forbids`

- grayscale
- title inside the figure
- red with green
- dark blue with yellow
- rasterized text
- AI-generated artwork

## Verified sources

- https://www.science.org/cms/asset/76887697-528f-4a22-afea-cee904504e76/sciadv_guide_to_preparing_figures_2026.pdf (read `2026-12-16`)

## Delivery gate

Run the checker before you deliver: `python -m figurista check <file> --journal science --width <slot>`.
