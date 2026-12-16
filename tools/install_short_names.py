from __future__ import annotations

import argparse
import json
import shutil
from dataclasses import dataclass
from pathlib import Path

SKILLS_SOURCE = Path(__file__).resolve().parents[1] / "skills"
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


def install(target: Path, dry_run: bool = False) -> InstallResult:
    """Copy Figurista skill folders to target without overwriting pre-existing folders."""
    target = Path(target)
    manifest_path = target / MANIFEST_NAME
    previously_installed: set[str] = set()
    if manifest_path.exists():
        previously_installed = set(json.loads(manifest_path.read_text(encoding="utf-8")))

    installed: list[str] = []
    skipped: list[str] = []

    if not dry_run:
        target.mkdir(parents=True, exist_ok=True)

    for src in sorted(SKILLS_SOURCE.iterdir()):
        if not src.is_dir() or not (src / "SKILL.md").exists():
            continue
        dest = target / src.name
        if dest.exists() and src.name not in previously_installed:
            skipped.append(src.name)
            continue
        if not dry_run:
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(src, dest, ignore=_copy_ignore)
        installed.append(src.name)

    if not dry_run:
        manifest_path.write_text(json.dumps(sorted(previously_installed | set(installed)), indent=2), encoding="utf-8")

    return InstallResult(installed=sorted(installed), skipped=sorted(skipped))


def uninstall(target: Path) -> list[str]:
    """Remove only skill folders previously recorded in `.figurista-installed.json`."""
    target = Path(target)
    manifest_path = target / MANIFEST_NAME
    if not manifest_path.exists():
        return []
    recorded = json.loads(manifest_path.read_text(encoding="utf-8"))
    removed: list[str] = []
    for name in recorded:
        folder = target / name
        if folder.exists():
            shutil.rmtree(folder)
            removed.append(name)
    manifest_path.unlink()
    return sorted(removed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Install or uninstall Figurista short-name commands")
    parser.add_argument("action", choices=["install", "uninstall"])
    parser.add_argument("--target", type=Path, default=Path.home() / ".claude" / "skills")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if args.action == "install":
        res = install(args.target, dry_run=args.dry_run)
        print(f"Installed ({len(res.installed)}): {res.installed}")
        print(f"Skipped ({len(res.skipped)}): {res.skipped}")
    else:
        rem = uninstall(args.target)
        print(f"Removed ({len(rem)}): {rem}")
