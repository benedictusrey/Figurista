---
name: plos-style
description: Apply verified PLOS ONE figure dimensions, fonts, formats, and rules from the dated profile.
disable-model-invocation: true
---

# PLOS ONE House Style

Load profile `plos` via `figurista.profiles.load_profile("plos")` in `${CLAUDE_SKILL_DIR}/../figurista/core/`.

## Rules in `forbids`

- PNG, JPG or PDF files
- files over 10 MB
- widths below published minimum

## Verified sources

- https://journals.plos.org/plosone/s/figures (read `2026-12-16`)

## Delivery gate

Run the checker before you deliver: `python -m figurista check <file> --journal plos --width <slot>`.
