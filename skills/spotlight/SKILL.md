---
name: spotlight
description: Mute all comparison series to neutral gray and highlight one focal finding in plum.
disable-model-invocation: true
---

# Spotlight Look

Use `figurista.palette.pick(n, "spotlight")` from `${CLAUDE_SKILL_DIR}/../figurista/core/`.

- Assigns focal plum to the primary claim series and muted gray with darker edges to all background comparators.
- Has no upper limit on `n` because comparators share neutral gray while the focal series stands out cleanly.
- Label the focal curve or bar directly so readers immediately see what is highlighted.
