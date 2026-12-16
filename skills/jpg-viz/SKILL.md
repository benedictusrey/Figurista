---
name: jpg-viz
description: Export high-quality JPEG for photographs or Nature Extended Data, warning on line-art blur.
disable-model-invocation: true
---

# JPG Export

Use `figurista.export.export(fig, stem, profile, ["jpg"])` from `${CLAUDE_SKILL_DIR}/../figurista/core/`.

- JPG uses lossy compression that blurs thin lines and sharp text edges.
- Use JPG only where appropriate: Nature Extended Data (its preferred format) or photographic panels without crisp vector line art.
- For line charts or vector diagrams in journals that reject JPG, deliver PDF or TIFF alongside and warn the author.
