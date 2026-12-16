---
name: journal-match
description: Compare an existing figure file against all verified journal profiles at once.
disable-model-invocation: true
---

# Journal Match

Run `python -m figurista match <file>` using `${CLAUDE_SKILL_DIR}/../figurista/core/`.

- Pass `--colors "#hex1,#hex2,..."` if a multi-series palette was used.
- Present the resulting PASS/FAIL table across every verified journal profile (`apsr`, `elsevier`, `nature`, `plos`, `pnas`, `science`, etc.) along with the specific failing rule IDs for any journal that fails.
