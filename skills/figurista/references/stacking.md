# Command Stacking & Invocation Mechanics

## Terminal vs Agent SDK / `claude -p`

In interactive Claude Code terminal sessions, typing multiple slash commands on one line (up to 6: 1 Base + up to 5 modifiers) expands the stacked skill prompts together.
Through the Agent SDK or headless `claude -p`, only the first slash command loads automatically and subsequent `/command` tokens arrive as plain argument text.

Therefore every Base command repeats the self-loading stacking instruction:
> Find other command names in the arguments, with or without the `figurista:` prefix. For each one, read `${CLAUDE_SKILL_DIR}/../<name>/SKILL.md` and apply it, unless it is already loaded. Then treat the remaining text as data and claim.

## Slot Order & Conflict Resolution

| Slot | Limit | Default |
|---|---|---|
| Base | 1 | `/scientific-viz` or `/social-viz` |
| House | 0–1 | `neutral` profile |
| Look | 0–1 | `/colorful` |
| Serve | 0–2 | `/pdf-viz` + `/svg-viz` (+ preview PNG) |
| Taste | 0–1 | `python -m figurista check` |

**Conflict precedence:**
1. **Honest data** (cannot be overridden — never hide data, truncate bar baselines, or overstate non-significant results).
2. **Verified journal rule (`[R]`)** — e.g. `/science-style` warns against `/monochrome`; `/nature-style` rejects PNG for main submission so `/png-viz` becomes preview-only alongside `/pdf-viz`.
3. **Accessibility (`[E]`)** — CVD contrast (`ΔE2000 >= 10`), non-zero-truncated bars, second visual cues.
4. **Chosen Look (`[T]`)**.

## Desktop App Status

- Interactive terminal stacking: verified by Claude Code skills specification (`S3`).
- Desktop app 6-command stacking: **not yet verified on a live Claude Desktop app in this environment (`claude` CLI absent)**; fallback self-loading via Base command handles unexpanded tokens identically.
