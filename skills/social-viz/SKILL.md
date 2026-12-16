---
name: social-viz
description: Create any political science, economics, psychology, or sociology figure from data and a claim.
disable-model-invocation: true
---

# Social Science Visualization

Use `${CLAUDE_SKILL_DIR}/../figurista/SKILL.md` for the 8-step workflow and `${CLAUDE_SKILL_DIR}/../figurista/core/`.

## Stacking

Find other command names in the arguments, with or without the `figurista:` prefix. For each one, read `${CLAUDE_SKILL_DIR}/../<name>/SKILL.md` and apply it, unless it is already loaded. Then treat the remaining text as data and claim.

## Social science rules

- Open the matching recipe in `${CLAUDE_SKILL_DIR}/../figurista/recipes/social/` before coding.
- Always establish: whether survey weights are applied, how standard errors are clustered, what the reference category is, and whether any person or small village could be identified on a map or in a quote.
- Never silently drop "Don't know" or missing survey categories; show them separately or report their share.
- Verify the exported file with `python -m figurista check` before delivering.
