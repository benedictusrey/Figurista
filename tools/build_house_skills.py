from __future__ import annotations

from pathlib import Path

from figurista.profiles import list_profiles, load_profile

TEMPLATE = """---
name: {cmd}
description: Apply verified {title} figure dimensions, fonts, formats, and rules from the dated profile.
disable-model-invocation: true
---

# {title} House Style

Load profile `{name}` via `figurista.profiles.load_profile("{name}")` in `${{CLAUDE_SKILL_DIR}}/../figurista/core/`.

{extra_note}## Rules in `forbids`

{forbids_block}

## Verified sources

{sources_block}

## Delivery gate

Run the checker before you deliver: `python -m figurista check <file> --journal {name} --width <slot>`.
"""

_TITLES = {
    "apsr": "APSR (Cambridge)",
    "elsevier": "Elsevier",
    "nature": "Nature",
    "plos": "PLOS ONE",
    "pnas": "PNAS",
    "science": "Science Family",
}


def build(out: Path, profiles_dir: Path | None = None) -> list[str]:
    """Generate `<name>-style/SKILL.md` for verified (`read`) profiles with `command: true`."""
    out = Path(out)
    generated: list[str] = []
    for name in list_profiles(status="read", profiles_dir=profiles_dir):
        prof = load_profile(name, profiles_dir=profiles_dir)
        if not prof.command:
            continue
        cmd = f"{name}-style"
        target_dir = out / cmd
        target_dir.mkdir(parents=True, exist_ok=True)
        forbids_block = "\n".join(f"- {item}" for item in prof.forbids) or "- Follow profile constraints."
        sources_block = "\n".join(f"- {s.url} (read `{s.read_on}`)" for s in prof.sources)
        extra_note = (
            "Also load `nature-extended` or `nathumbehav` when the user specifies Extended Data or Nature Human Behaviour.\n\n"
            if name == "nature"
            else ""
        )
        content = TEMPLATE.format(
            cmd=cmd,
            title=_TITLES.get(name, name.upper()),
            name=name,
            extra_note=extra_note,
            forbids_block=forbids_block,
            sources_block=sources_block,
        )
        skill_path = target_dir / "SKILL.md"
        if not skill_path.exists() or skill_path.read_text(encoding="utf-8") != content:
            skill_path.write_text(content, encoding="utf-8")
        generated.append(cmd)
    return sorted(generated)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    cmds = build(root / "skills")
    print("Generated house skills:", cmds)
