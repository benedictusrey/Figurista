---
name: colorful
description: Apply the Figurista Five palette, safe for colour blindness and grayscale print.
disable-model-invocation: true
---

# Colorful Look

Use `figurista.palette.pick(n, "colorful")` from `${CLAUDE_SKILL_DIR}/../figurista/core/`.

- Supports up to five groups using Figurista Five with a distinct marker and line style per group.
- Light inks automatically receive a dark edge outline for contrast on white.
- If `n > 5`, stop (`TooManySeries`) and offer small panels, direct labels, or `/spotlight` instead of inventing a sixth colour.
