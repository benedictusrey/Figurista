---
name: figure-rescue
description: Diagnose flaws in an existing figure or script and rebuild it honestly without altering data.
disable-model-invocation: true
---

# Figure Rescue

Improve an existing chart or plotting script using `${CLAUDE_SKILL_DIR}/../figurista/core/` without altering underlying numbers:

1. **Preserve the original file untouched** (copy or write outputs to a new `<name>_rescued.*` path).
2. Extract or verify the exact underlying data table and verify every value before/after matches identically.
3. Diagnose flaws (e.g. 3D tilt, pie distortion, rainbow palette, hidden raw points, Type 3 fonts, grid clutter, truncated bar baseline).
4. Rebuild with `figurista.style.figure`, `figurista.palette.pick`, and `figurista.export.export`, verify with `python -m figurista check`, and **list every change made**.
