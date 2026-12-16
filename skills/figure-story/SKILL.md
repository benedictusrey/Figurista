---
name: figure-story
description: Plan the full multi-figure arc of a paper with one claim each and consistent colours.
disable-model-invocation: true
---

# Figure Story

Follow `${CLAUDE_SKILL_DIR}/../figurista/SKILL.md` and use `${CLAUDE_SKILL_DIR}/../figurista/core/` (`python -m figurista check`).

## Stacking

Find other command names in the arguments, with or without the `figurista:` prefix. For each one, read `${CLAUDE_SKILL_DIR}/../<name>/SKILL.md` and apply it, unless it is already loaded. Then treat the remaining text as data and claim.

## Rules

- Plan every figure in the manuscript (`Fig 1` .. `Fig K` plus Supplement/Extended Data) as a table: Figure number, Paper section, One-sentence claim, Base/Recipe, Main text vs Supplement, and Shared colour map.
- Assign each experimental group or construct **one consistent colour and marker** from `figurista.palette.pick(...)` across the entire paper (`[T]`).
- Verify total figure count and Extended Data placement against the chosen journal profile and verify each deliverable with `python -m figurista check`.
