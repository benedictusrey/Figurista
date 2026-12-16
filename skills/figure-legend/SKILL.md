---
name: figure-legend
description: Draft a journal-compliant figure legend stating design, n, centre metric, error bars, and test.
disable-model-invocation: true
---

# Figure Legend

Draft a concise, publication-ready legend matching `${CLAUDE_SKILL_DIR}/../figurista/references/integrity.md` and the target journal profile:

- Opening sentence: concise claim/description matching the figure's panels (`a`, `b`, ... or `A`, `B`, ... per `profile.panel_label`).
- State what is shown, exact sample size `n` and what one `n` represents, centre metric (mean/median), uncertainty definition (SD, SE, 95% CI, IQR), statistical test and exact `P` value rules, missingness, and survey weights/clustering if social data.
- Never extrapolate beyond the figure; include the AI disclosure sentence if required by the journal.
