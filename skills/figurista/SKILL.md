---
name: figurista
description: Turn research data and a one-sentence claim into publication-grade figures checked against dated journal rules.
---

# Figurista

Route any figure request to the right Base, House, Look, Serve, and Taste recipe, then run the 8-step workflow using `${CLAUDE_SKILL_DIR}/core/` (`python -m figurista`).

## Stacking

Find other command names in the arguments, with or without the `figurista:` prefix. For each one, read `${CLAUDE_SKILL_DIR}/../<name>/SKILL.md` and apply it, unless it is already loaded. Then treat the remaining text as data and claim.

## Defaults when a slot is empty

- Base: choose `/scientific-viz` or `/social-viz` from the data and question.
- House: `neutral` profile (`profiles/neutral.json`), never guess unverified journal rules.
- Look: `/colorful` (Figurista Five, CVD and grayscale safe).
- Serve: `/pdf-viz` and `/svg-viz` plus a preview PNG; if the journal rejects PNG for submission, still deliver the compliant vector/TIFF file and mark the PNG preview-only.
- Taste: always run `python -m figurista check` via `${CLAUDE_SKILL_DIR}/core/`.

## Eight-step workflow

1. **Look at the data (read-only).** Inspect columns, units, missing values, group sizes, and PII columns (names, addresses, coordinates). Never write code before reading the data.
2. **Write `figure-brief.yaml`.** Record claim, included/excluded data, primary comparison, unit of `n`, uncertainty type, paper section, and journal. If the claim or unit of `n` is ambiguous (e.g. repeated rows per participant), ask **one** clarifying question before drawing.
3. **Choose a recipe.** Open the matching page under `${CLAUDE_SKILL_DIR}/recipes/{scientific,social}/` and state why in one line.
4. **Draw with code only.** Import `figurista.profiles`, `figurista.palette`, `figurista.style` (`figure`, `panel_label`). Never use AI image generators. Never invent a sixth colour when groups exceed five: offer small panels, direct labels, or `/spotlight`.
5. **Export.** Use `figurista.export.export(...)`. Never pass `bbox_inches="tight"`.
6. **Measure.** Run `python -m figurista check FILE --journal <name> --width <slot>`. Any `fail` returns to step 4.
7. **Look visually.** Inspect rendered PNG at real print size, grayscale, and colour-blind simulation. Fix overlaps/hierarchy (at most 3 rounds).
8. **Deliver.** Output figure files, standalone script, `figure-brief.yaml`, `<stem>.passport.md` (`write_passport`), legend draft, alt text, and measured report.
