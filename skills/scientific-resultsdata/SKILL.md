---
name: scientific-resultsdata
description: Draw scientific Results figures showing raw data, effect sizes, uncertainty, and sample sizes.
disable-model-invocation: true
---

# Scientific Results Figure

Use `${CLAUDE_SKILL_DIR}/../figurista/SKILL.md` for the 8-step workflow and `${CLAUDE_SKILL_DIR}/../figurista/core/`.

## Stacking

Find other command names in the arguments, with or without the `figurista:` prefix. For each one, read `${CLAUDE_SKILL_DIR}/../<name>/SKILL.md` and apply it, unless it is already loaded. Then treat the remaining text as data and claim.

## Results rules

- Pick a recipe from `${CLAUDE_SKILL_DIR}/../figurista/recipes/scientific/` (`raincloud-points-interval`, `dose-response`, `survival-risk-table`, `volcano-heatmap`, `stacked-spectra`, `image-measurement`, `benchmark-seeds`).
- Never summarize small continuous groups (`n <= 30`) with bar-and-whisker plots alone; display individual observations and label `n` under every group.
- Name the centre metric, uncertainty metric, exact statistical test, and missing count. Keep time-series gaps visibly broken.
- Verify the exported file with `python -m figurista check` before delivering.
