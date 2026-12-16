---
name: apsr-style
description: Apply verified APSR (Cambridge) figure dimensions, fonts, formats, and rules from the dated profile.
disable-model-invocation: true
---

# APSR (Cambridge) House Style

Load profile `apsr` via `figurista.profiles.load_profile("apsr")` in `${CLAUDE_SKILL_DIR}/../figurista/core/`.

## Rules in `forbids`

- figures unreadable in grayscale
- tints outside 15% to 85% or steps under 15%
- missing alt text
- undisclosed AI use in caption

## Verified sources

- https://www.cambridge.org/core/journals/american-political-science-review/information/author-instructions/preparing-your-materials (read `2026-12-16`)
- https://www.cambridge.org/core/services/authors/journals-artwork-guide (read `2026-12-16`)

## Delivery gate

Run the checker before you deliver: `python -m figurista check <file> --journal apsr --width <slot>`.
