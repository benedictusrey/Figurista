---
name: social-discussion
description: "Draw social Discussion figures: scope conditions, policy simulations, or prior estimate forest plots."
disable-model-invocation: true
---

# Social Discussion Figure

Use `${CLAUDE_SKILL_DIR}/../figurista/SKILL.md` for the 8-step workflow and `${CLAUDE_SKILL_DIR}/../figurista/core/`.

## Stacking

Find other command names in the arguments, with or without the `figurista:` prefix. For each one, read `${CLAUDE_SKILL_DIR}/../<name>/SKILL.md` and apply it, unless it is already loaded. Then treat the remaining text as data and claim.

## Discussion rules

- Pick a recipe from `${CLAUDE_SKILL_DIR}/../figurista/recipes/social/` (`scope-conditions`, `policy-simulation`, `forest-plot-earlier-estimates`).
- Label simulated or counterfactual scenarios visibly inside the figure as `"Simulated"` and state baseline assumptions.
- State external validity limits, sample weights, and clustering differences when comparing with prior studies.
- Verify the exported file with `python -m figurista check` before delivering.
