---
name: pdf-viz
description: Export vector PDF with embedded TrueType fonts and exact journal column dimensions.
disable-model-invocation: true
---

# PDF Export

Use `figurista.export.export(fig, stem, profile, ["pdf"])` from `${CLAUDE_SKILL_DIR}/../figurista/core/`.

- Enforces TrueType font embedding (`pdf.fonttype=42`, never Type 3) and exact column dimensions without `bbox_inches="tight"`.
- If the target journal refuses PDF for main submission (such as PLOS ONE), also export TIFF or EPS and warn the author.
- Verify with `python -m figurista check <stem>.pdf --journal <name>`.
