---
name: figure-check
description: Measure any exported PDF, SVG, PNG, JPG, or TIFF figure against verified journal rules.
disable-model-invocation: true
---

# Figure Check

Run `python -m figurista check <file> --journal <name> --width <single|onehalf|double>` using `${CLAUDE_SKILL_DIR}/../figurista/core/`.

- Pass `--colors "#hex1,#hex2,..."` whenever a multi-series palette is used so `colour.cvd` and `colour.grayscale` are measured.
- Report every `fail`, `warn`, `ok`, and `no-rule` finding verbatim — never convert `no-rule` into a pass or invent unverified journal limits.
- Any `fail` finding must be fixed in the drawing script and re-checked until the report passes.
