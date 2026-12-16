---
name: social-resultsdata
description: "Draw social Results figures: coefficients, predicted probabilities, event studies, Likert, maps, or themes."
disable-model-invocation: true
---

# Social Results Figure

Use `${CLAUDE_SKILL_DIR}/../figurista/SKILL.md` for the 8-step workflow and `${CLAUDE_SKILL_DIR}/../figurista/core/`.

## Stacking

Find other command names in the arguments, with or without the `figurista:` prefix. For each one, read `${CLAUDE_SKILL_DIR}/../<name>/SKILL.md` and apply it, unless it is already loaded. Then treat the remaining text as data and claim.

## Results rules

- Pick a recipe from `${CLAUDE_SKILL_DIR}/../figurista/recipes/social/` (`coefficient-plot`, `predicted-probabilities`, `event-study`, `binned-scatter`, `diverging-likert`, `conjoint-effects`, `choropleth-map`, `slope-chart`, `network`, `quote-theme-matrix`).
- State survey weighting, standard-error clustering level, confidence interval width, and reference category.
- Display "Don't know" / refusal shares separately on Likert and survey charts instead of dropping them.
- Verify the exported file with `python -m figurista check` before delivering.
