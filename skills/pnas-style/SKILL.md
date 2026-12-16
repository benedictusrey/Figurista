---
name: pnas-style
description: Apply verified PNAS figure dimensions, fonts, formats, and rules from the dated profile.
disable-model-invocation: true
---

# PNAS House Style

Load profile `pnas` via `figurista.profiles.load_profile("pnas")` in `${CLAUDE_SKILL_DIR}/../figurista/core/`.

## Rules in `forbids`

- unembedded fonts
- hairlines below profile minimum line width

## Verified sources

- https://www.pnas.org/pb-assets/authors/digitalart-1632338833767.pdf (read `2026-12-16`)

## Delivery gate

Run the checker before you deliver: `python -m figurista check <file> --journal pnas --width <slot>`.
