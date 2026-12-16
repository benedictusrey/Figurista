---
name: social-introduction
description: "Draw social science Introduction figures: motivating trends, maps, theory frameworks, or policy timelines."
disable-model-invocation: true
---

# Social Introduction Figure

Use `${CLAUDE_SKILL_DIR}/../figurista/SKILL.md` for the 8-step workflow and `${CLAUDE_SKILL_DIR}/../figurista/core/`.

## Stacking

Find other command names in the arguments, with or without the `figurista:` prefix. For each one, read `${CLAUDE_SKILL_DIR}/../<name>/SKILL.md` and apply it, unless it is already loaded. Then treat the remaining text as data and claim.

## Introduction rules

- Pick a recipe from `${CLAUDE_SKILL_DIR}/../figurista/recipes/social/` (`motivating-trend`, `map-of-variation`, `theory-framework`, `policy-timeline`).
- State survey weights, geographic level, and whether data are administrative or self-reported.
- Check small-area privacy (`n < 10` cells) before plotting any sub-national map.
- Verify the exported file with `python -m figurista check` before delivering.
