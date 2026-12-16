---
name: monochrome
description: Apply five balanced grayscale steps plus distinct line styles and markers.
disable-model-invocation: true
---

# Monochrome Look

Use `figurista.palette.pick(n, "monochrome")` from `${CLAUDE_SKILL_DIR}/../figurista/core/`.

- Uses Figurista Gray steps spaced cleanly across the print tint range, paired with distinct markers and line styles.
- Check `profile.forbids`: if the target journal advises against grayscale (such as Science), draw the figure if asked and warn the author clearly.
- If `n > 5`, stop (`TooManySeries`) and offer small panels, direct labels, or `/spotlight`.
