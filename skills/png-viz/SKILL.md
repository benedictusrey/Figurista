---
name: png-viz
description: Export lossless RGB PNG at the journal profile's exact dimensions and resolution.
disable-model-invocation: true
---

# PNG Export

Use `figurista.export.export(fig, stem, profile, ["png"])` from `${CLAUDE_SKILL_DIR}/../figurista/core/`.

- Flattens transparency onto white RGB and embeds the profile's target pixel density.
- Check `profile.rejected_formats`: if the journal rejects PNG for main submission (such as Nature or PLOS), also export a compliant submission format (PDF or TIFF) and mark the PNG preview-only.
