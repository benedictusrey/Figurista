from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))


def test_short_name_install_preserves_existing_and_resolves_core(tmp_path):
    from install_short_names import install, uninstall

    target = tmp_path / "claude_skills"
    existing = target / "colorful"
    existing.mkdir(parents=True)
    sentinel = existing / "SKILL.md"
    sentinel.write_bytes(b"custom-user-skill-do-not-touch\n")

    res = install(target)
    assert "colorful" in res.skipped
    assert "figurista" in res.installed
    assert "nature-style" in res.installed
    assert sentinel.read_bytes() == b"custom-user-skill-do-not-touch\n"

    for name in res.installed:
        core_rel = target / name / ".." / "figurista" / "core" / "figurista" / "__init__.py"
        assert core_rel.resolve().exists(), f"{name}: missing core link"

    removed = uninstall(target)
    assert "figurista" in removed
    assert "colorful" not in removed
    assert sentinel.read_bytes() == b"custom-user-skill-do-not-touch\n"


def test_plugin_manifests_are_valid_json():
    plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    assert plugin["name"] == "figurista"
    assert plugin["version"] == "0.9.0"
    assert market["plugins"][0]["name"] == "figurista"
