---
name: elsevier-style
description: Apply verified Elsevier figure dimensions, fonts, formats, and rules from the dated profile.
disable-model-invocation: true
---

# Elsevier House Style

Load profile `elsevier` via `figurista.profiles.load_profile("elsevier")` in `${CLAUDE_SKILL_DIR}/../figurista/core/`.

## Rules in `forbids`

- general-purpose AI image tools for graphical abstracts

## Verified sources

- https://www.elsevier.com/about/policies-and-standards/author/artwork-and-media-instructions/artwork-sizing (read `2026-12-16`)
- https://www.elsevier.com/researcher/author/tools-and-resources/graphical-abstract (read `2026-12-16`)

## Delivery gate

Run the checker before you deliver: `python -m figurista check <file> --journal elsevier --width <slot>`.
