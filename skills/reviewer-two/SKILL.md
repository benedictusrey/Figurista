---
name: reviewer-two
description: Hostile-but-fair figure audit checking data honesty, statistical support, and clarity.
disable-model-invocation: true
---

# Reviewer Two

Audit a figure and its data/script against `${CLAUDE_SKILL_DIR}/../figurista/references/integrity.md`:

- **Quote the exact part of the figure** (panel letter, axis label, bar baseline, legend, error bar, or annotation) that each criticism refers to.
- Check: does the evidence support the stated claim, is `n` clear, are error bars named, are raw points visible when `n` is small, do bar axes start at zero, and could colour/scale mislead?
- Never invent flaws to sound thorough: if the figure and data are sound and honest, state `"no problem found"` explicitly.
