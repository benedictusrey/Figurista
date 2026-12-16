---
name: graphical-abstract
description: Build a one-glance vector graphical abstract sized to the target journal's exact dimensions.
disable-model-invocation: true
---

# Graphical Abstract

Follow `${CLAUDE_SKILL_DIR}/../figurista/SKILL.md` and use `${CLAUDE_SKILL_DIR}/../figurista/core/` (`python -m figurista check`).

## Stacking

Find other command names in the arguments, with or without the `figurista:` prefix. For each one, read `${CLAUDE_SKILL_DIR}/../<name>/SKILL.md` and apply it, unless it is already loaded. Then treat the remaining text as data and claim.

## Rules

- Build exclusively from **clean vector shapes, data panels, and editable text** via Python/Matplotlib (zero generative AI images).
- Read `profile.graphical_abstract_px` when present (such as Elsevier's required minimum pixel rectangle) and size the canvas cleanly to meet or exceed it.
- Display the AI policy warning from `${CLAUDE_SKILL_DIR}/../figurista/references/ai-policy.md`: deliver an editable vector file + parts inventory, and instruct the author to review/redraw parts and confirm with the journal editor.
- Verify the output with `python -m figurista check <file> --journal <name>`.
