"""Cross-platform installer for Figurista (Claude Code, Codex, and Antigravity)."""
from __future__ import annotations

import argparse
import json
import os
import shutil
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_SOURCE = ROOT / "skills" / "figurista"
MANIFEST_NAME = ".figurista-installed.json"


@dataclass(frozen=True)
class InstallResult:
    installed: list[str]
    skipped: list[str]


def _copy_ignore(_dir: str, names: list[str]) -> set[str]:
    return {
        n
        for n in names
        if n in {"__pycache__", ".pytest_cache"} or n.endswith((".pyc", ".pyo", ".egg-info"))
    }


def _safe_child(root: Path, name: str) -> Path:
    if not name or "/" in name or "\\" in name or name in {".", ".."} or Path(name).name != name:
        raise ValueError(f"Unsafe manifest entry: {name!r}")
    root_res = root.resolve()
    cand = root / name
    if cand.is_symlink() or (hasattr(os.path, "isjunction") and os.path.isjunction(cand)):
        raise ValueError(f"Refusing to remove symlink target: {cand}")
    cand_res = cand.resolve()
    if not cand_res.is_relative_to(root_res) or cand_res == root_res:
        raise ValueError(f"Unsafe path traversal target: {cand}")
    return cand


def default_target(harness: str, scope: str = "user") -> Path:
    """Resolve standard install destination for Claude Code, Codex, or Antigravity."""
    if harness == "claude":
        return Path(".claude/skills") if scope == "project" else Path.home() / ".claude" / "skills"
    if harness == "codex":
        return Path(".agents/skills") if scope == "project" else Path.home() / ".agents" / "skills"
    if harness == "antigravity":
        return Path(".agents/plugins") if scope == "project" else Path.home() / ".gemini" / "config" / "plugins"
    raise ValueError(f"Unknown harness '{harness}'; expected claude, codex, or antigravity.")


def install(target: Path, *, harness: str = "claude", dry_run: bool = False, force: bool = False) -> InstallResult:
    """Install Figurista skill (Claude/Codex) or plugin bundle (Antigravity) into target."""
    if harness not in {"claude", "codex", "antigravity"}:
        raise ValueError(f"Unknown harness '{harness}'; expected claude, codex, or antigravity.")
    target = Path(target)
    manifest_path = target / MANIFEST_NAME
    previously_installed: set[str] = set()
    if manifest_path.exists():
        previously_installed = set(json.loads(manifest_path.read_text(encoding="utf-8")))

    dest = _safe_child(target, "figurista")
    if dest.exists() and "figurista" not in previously_installed and not force:
        return InstallResult(installed=[], skipped=["figurista"])

    if not dry_run:
        target.mkdir(parents=True, exist_ok=True)
        if dest.exists():
            shutil.rmtree(dest)
        if harness == "antigravity":
            dest.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / "plugin.json", dest / "plugin.json")
            plugin_meta = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
            logo_rel = Path(plugin_meta["logo"])
            (dest / logo_rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / logo_rel, dest / logo_rel)
            shutil.copytree(SKILL_SOURCE, dest / "skills" / "figurista", ignore=_copy_ignore)
        else:
            shutil.copytree(SKILL_SOURCE, dest, ignore=_copy_ignore)
        manifest_path.write_text(json.dumps(["figurista"], indent=2), encoding="utf-8")

    return InstallResult(installed=["figurista"], skipped=[])


def uninstall(target: Path) -> list[str]:
    """Remove only entries previously recorded in `.figurista-installed.json` after path checks."""
    target = Path(target)
    manifest_path = target / MANIFEST_NAME
    if not manifest_path.exists():
        return []
    recorded = json.loads(manifest_path.read_text(encoding="utf-8"))
    removed: list[str] = []
    for name in recorded:
        folder = _safe_child(target, str(name))
        if folder.exists():
            shutil.rmtree(folder)
            removed.append(str(name))
    manifest_path.unlink()
    return sorted(removed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Install or uninstall Figurista for Claude Code, Codex, or Antigravity")
    parser.add_argument("action", choices=["install", "uninstall"])
    parser.add_argument("--target", choices=["claude", "codex", "antigravity"], default="claude")
    parser.add_argument("--scope", choices=["user", "project"], default="user")
    parser.add_argument("--path", type=Path, default=None, help="Explicit directory override")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", action="store_true", help="Overwrite pre-existing unmanaged figurista folder")
    args = parser.parse_args()
    dest_dir = args.path if args.path is not None else default_target(args.target, args.scope)
    if args.action == "install":
        res = install(dest_dir, harness=args.target, dry_run=args.dry_run, force=args.force)
        print(f"Target ({args.target}): {dest_dir}")
        print(f"Installed ({len(res.installed)}): {res.installed}")
        print(f"Skipped ({len(res.skipped)}): {res.skipped}")
    else:
        rem = uninstall(dest_dir)
        print(f"Removed ({len(rem)}): {rem}")
