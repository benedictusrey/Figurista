---
name: scientific-viz
description: Create any natural, medical, or engineering research figure from data and a claim.
disable-model-invocation: true
---

# Scientific Visualization

Use `${CLAUDE_SKILL_DIR}/../figurista/SKILL.md` for the 8-step workflow and `${CLAUDE_SKILL_DIR}/../figurista/core/`.

## Stacking

Find other command names in the arguments, with or without the `figurista:` prefix. For each one, read `${CLAUDE_SKILL_DIR}/../<name>/SKILL.md` and apply it, unless it is already loaded. Then treat the remaining text as data and claim.

## Scientific rules

- Open the matching recipe in `${CLAUDE_SKILL_DIR}/../figurista/recipes/scientific/` before coding.
- Show individual raw data points when `n <= 30` alongside summary centre and error bars; name the error bar (SD, SE, 95% CI, IQR) and exact `n` per group.
- Report missing values explicitly; break time-series lines across missing intervals instead of bridging them.
- Verify the exported file with `python -m figurista check` before delivering.
