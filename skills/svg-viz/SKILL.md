---
name: svg-viz
description: Export editable vector SVG with text preserved as text elements, never outlines.
disable-model-invocation: true
---

# SVG Export

Use `figurista.export.export(fig, stem, profile, ["svg"])` from `${CLAUDE_SKILL_DIR}/../figurista/core/`.

- Keeps `svg.fonttype="none"` so every label stays editable in Illustrator or Inkscape.
- Never pass `bbox_inches="tight"`.
- Run `python -m figurista check <stem>.svg --journal <name>` after export.
