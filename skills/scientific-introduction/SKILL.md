---
name: scientific-introduction
description: Draw Introduction figures showing knowledge gaps, context, scale, or prior findings.
disable-model-invocation: true
---

# Scientific Introduction Figure

Use `${CLAUDE_SKILL_DIR}/../figurista/SKILL.md` for the 8-step workflow and `${CLAUDE_SKILL_DIR}/../figurista/core/`.

## Stacking

Find other command names in the arguments, with or without the `figurista:` prefix. For each one, read `${CLAUDE_SKILL_DIR}/../<name>/SKILL.md` and apply it, unless it is already loaded. Then treat the remaining text as data and claim.

## Introduction rules

- Pick a recipe from `${CLAUDE_SKILL_DIR}/../figurista/recipes/scientific/` (`mechanism-so-far`, `gap-map`, `earlier-results-small-panels`, `scale-context`).
- Distinguish established evidence from the unresolved gap visually (solid vs dashed arrows or shaded uncertainty zone).
- Keep vector diagram parts editable and include the journal AI disclosure note when arranging schematic components.
- Verify the exported file with `python -m figurista check` before delivering.
