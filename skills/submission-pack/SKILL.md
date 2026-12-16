---
name: submission-pack
description: Bundle every format, passport, legend, alt text, source data, and AI disclosure for submission.
disable-model-invocation: true
---

# Submission Pack

Generate a complete journal-ready bundle using `${CLAUDE_SKILL_DIR}/../figurista/core/`:

1. Export every format listed in `profile.formats` (converting `ai` requests to `pdf`+`svg`; using `write_tiff` safe fallback for `tiff`), plus a preview PNG.
2. Run `python -m figurista check` on every deliverable format (and pass `colors` to verify `colour.cvd` and `colour.grayscale`).
3. Write `<stem>.passport.md` via `figurista.passport.write_passport(...)` containing data SHA-256 hashes, script path, versions, profile sources, and author-gated AI disclosures.
4. Draft `<stem>.legend.md` and `<stem>.alt-text.md` (mandatory whenever `profile.alt_text_required` is true, such as APSR).
5. Copy source CSV/data and the standalone reproduction script alongside the bundle under consistent figure naming (`Fig1.*`).
