---
name: social-method
description: "Draw social Methods figures: PRISMA flows, attrition, survey/conjoint tasks, DiD/RD designs, DAGs, or themes."
disable-model-invocation: true
---

# Social Method Figure

Use `${CLAUDE_SKILL_DIR}/../figurista/SKILL.md` for the 8-step workflow and `${CLAUDE_SKILL_DIR}/../figurista/core/`.

## Stacking

Find other command names in the arguments, with or without the `figurista:` prefix. For each one, read `${CLAUDE_SKILL_DIR}/../<name>/SKILL.md` and apply it, unless it is already loaded. Then treat the remaining text as data and claim.

## Method rules

- Pick a recipe from `${CLAUDE_SKILL_DIR}/../figurista/recipes/social/` (`prisma-2020-flow`, `attrition-flow`, `conjoint-survey-task`, `did-rd-diagrams`, `causal-diagram`, `theme-tree`).
- Document exclusion counts, survey attrition, reference categories, and identification assumptions cleanly.
- Ensure qualitative coding trees or example quotes cannot re-identify small communities or respondents.
- Verify the exported file with `python -m figurista check` before delivering.
