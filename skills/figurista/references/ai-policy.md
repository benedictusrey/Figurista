# Publisher AI Policies & Disclosure

All charts in Figurista are generated deterministically from user data via Python/Matplotlib code — never via generative image models.

| Publisher | Policy Summary | Figurista Behaviour | Source |
|---|---|---|---|
| **Elsevier** | Data figures allowed if produced directly from data by a reproducible method; cite tool, version, maker in Methods. Explanatory AI diagrams allowed with caption disclosure. Do NOT use general-purpose AI image tools for graphical abstracts. | Writes SHA-256 data hashes, script path, versions, and Methods/Caption drafts gated by `[AUTHOR: confirm you checked this figure]`. | `J12` |
| **Science family** | No AI-generated artwork (`SciAdv` 2026 guide). | Code-drawn data charts only; `/graphical-abstract` and mechanism diagrams warn authors to redraw/verify vector parts and consult the editor. | `J5` |
| **Springer Nature** | Disclosure and human accountability required; generative AI images prohibited for scientific diagrams. | Generates disclosure draft; diagrams carry explicit author-approval gate. | `J13` |
| **Cambridge / APSR** | All AI use in creating figures must be disclosed in the figure caption. | Adds caption disclosure draft in `<stem>.passport.md`. | `J10` |

## Important Diagram Warning

Even plain vector diagrams arranged with AI assistance occupy a grey area under Nature and Science policies. Diagram commands deliver editable vector shapes plus a component inventory and instruct the author to review/redraw parts and confirm with the journal editor.
