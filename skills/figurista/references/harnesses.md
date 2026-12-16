# Cross-Platform Execution Guide (Claude Code, Codex, Google Antigravity)

Figurista follows the open Agent Skills specification (`SKILL.md` with relative paths and zero `${CLAUDE_SKILL_DIR}` variables) and ships a zero-install CLI runner (`scripts/figurista_cli.py`).

## Platform Matrix

| Feature | Claude Code | Codex CLI / App | Google Antigravity |
|---|---|---|---|
| **Discovery Path** | `.claude-plugin/` marketplace or `~/.claude/skills/figurista` | `.agents/skills/figurista` or `~/.agents/skills/figurista` | `plugin.json` (`assets/Figurista.png`) or `~/.gemini/config/plugins/figurista` |
| **Installer Command** | `python tools/install.py install --target claude [--scope user\|project] [--path <dir>] [--force]` | `python tools/install.py install --target codex [--scope user\|project] [--path <dir>] [--force]` | `python tools/install.py install --target antigravity [--scope user\|project] [--path <dir>] [--force]` |
| **CLI Runner Calls** | `python ./skills/figurista/scripts/figurista_cli.py advise\|check\|match ...` | `python .agents/skills/figurista/scripts/figurista_cli.py advise\|check\|match ...` | `python <plugin>/skills/figurista/scripts/figurista_cli.py advise\|check\|match ...` |
| **Fresh Visual Critic** | Dispatch `research` / subagent with `references/review-figure.md` | Multi-agent `spawn_agent {fork_turns: "none"}` (or cold self-audit if single-agent) | Dispatch `research` subagent returning text-only critique (`Rule 3` image hygiene!) |

## Harness-Specific Operational Rules

- **Windows Python:** Avoid bare `python` if it hits the Microsoft Store alias; prefer the active workspace `.venv/Scripts/python.exe` or `py -3`.
- **Sandboxed Codex Environments:** `figurista` makes zero network calls; preflight, `craft`, `export`, and `contact_sheet` run completely offline. Ensure Matplotlib caches cleanly (set `MPLCONFIGDIR` inside a writable temp dir if `$HOME/.matplotlib` is read-only).
- **Antigravity Image Context Hygiene:** Never read many PNGs straight into a long coding session main context. Delegate multi-figure or contact-sheet pixel inspection to a fresh `research` subagent that returns **text-only** findings and verdicts.
- **Linux Containers without Proprietary Fonts:** `style.resolve_font` falls back safely in order `profile fonts -> Arimo -> Liberation Sans -> DejaVu Sans (neutral only)` with explicit warnings; note any fallback font in the delivery report.
