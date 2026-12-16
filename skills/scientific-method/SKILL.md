---
name: scientific-method
description: Draw Methods figures for timelines, CONSORT flows, pipelines, apparatus, or sampling maps.
disable-model-invocation: true
---

# Scientific Method Figure

Use `${CLAUDE_SKILL_DIR}/../figurista/SKILL.md` for the 8-step workflow and `${CLAUDE_SKILL_DIR}/../figurista/core/`.

## Stacking

Find other command names in the arguments, with or without the `figurista:` prefix. For each one, read `${CLAUDE_SKILL_DIR}/../<name>/SKILL.md` and apply it, unless it is already loaded. Then treat the remaining text as data and claim.

## Method rules

- Pick a recipe from `${CLAUDE_SKILL_DIR}/../figurista/recipes/scientific/` (`experiment-timeline`, `consort-2025-flow`, `apparatus`, `data-pipeline`, `model-architecture`, `sampling-map`).
- State exact counts (`n`), exclusions, timings, and units directly inside nodes and arrows.
- Draw diagrams exclusively with clean vector primitives (no AI-generated images); deliver an editable component list and warn authors to check journal diagram rules.
- Verify the exported file with `python -m figurista check` before delivering.
