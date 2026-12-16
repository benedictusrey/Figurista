---
name: scientific-discussion
description: Draw Discussion figures showing proposed mechanisms with evidence levels or literature comparisons.
disable-model-invocation: true
---

# Scientific Discussion Figure

Use `${CLAUDE_SKILL_DIR}/../figurista/SKILL.md` for the 8-step workflow and `${CLAUDE_SKILL_DIR}/../figurista/core/`.

## Stacking

Find other command names in the arguments, with or without the `figurista:` prefix. For each one, read `${CLAUDE_SKILL_DIR}/../<name>/SKILL.md` and apply it, unless it is already loaded. Then treat the remaining text as data and claim.

## Discussion rules

- Pick a recipe from `${CLAUDE_SKILL_DIR}/../figurista/recipes/scientific/` (`mechanism-evidence-arrows`, `effect-vs-literature`).
- Encode evidence strength explicitly on every arrow (solid = directly observed here, dashed = literature, dotted = hypothesized) and clearly separate new data from prior estimates.
- Verify the exported file with `python -m figurista check` before delivering.
