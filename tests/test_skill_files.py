from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = ROOT / "skills"
SKILL_MD = SKILLS_DIR / "figurista" / "SKILL.md"


def test_only_one_unified_portable_skill_exists():
    found = sorted(p.parent.name for p in SKILLS_DIR.glob("*/SKILL.md"))
    assert found == ["figurista"], f"Expected unified single skill ['figurista'], got {found}"


def test_unified_skill_frontmatter_portability_and_links():
    raw = SKILL_MD.read_text(encoding="utf-8")
    lines = raw.splitlines()
    assert len(lines) <= 120, f"SKILL.md too long: {len(lines)} lines"

    parts = raw.split("---", 2)
    assert len(parts) >= 3
    meta = yaml.safe_load(parts[1]) or {}
    body = parts[2]

    assert meta.get("name") == "figurista"
    desc = str(meta.get("description", ""))
    assert desc.startswith("Use when "), f"Description must start with 'Use when ': {desc!r}"
    assert len(desc) <= 350, f"Description too long: {len(desc)}"
    assert "disable-model-invocation" not in meta
    assert "${CLAUDE_SKILL_DIR}" not in raw
    assert not re.search(r"\b\d+(\.\d+)?\s?(mm|pt|dpi)\b", body)

    # Every relative link in SKILL.md resolves to an existing file
    for rel in re.findall(r"\((\./[^)#\s]+)\)", body):
        target = SKILL_MD.parent / rel
        assert target.exists(), f"Broken relative link in SKILL.md: {rel}"


def test_claude_and_antigravity_manifests_valid():
    ag_path = ROOT / "plugin.json"
    assert ag_path.exists()
    ag = json.loads(ag_path.read_text(encoding="utf-8"))
    allowed_keys = {
        "name",
        "displayName",
        "version",
        "description",
        "logo",
        "suggestedPrompts",
        "author",
        "homepage",
        "repository",
        "disabled",
    }
    unknown = set(ag.keys()) - allowed_keys
    assert not unknown, f"Invalid Antigravity plugin.json fields: {unknown}"
    assert ag.get("name") == "figurista"
    assert ag.get("version") == "0.0.1"
    assert isinstance(ag.get("suggestedPrompts"), list) and 1 <= len(ag["suggestedPrompts"]) <= 3
    logo_rel = ag.get("logo", "")
    assert logo_rel and (ROOT / logo_rel).is_file(), f"Missing logo file: {logo_rel}"

    cc = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert cc.get("version") == "0.0.1"
    mp = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    assert mp["plugins"][0]["version"] == "0.0.1"
    assert 'version = "0.0.1"' in (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert 'version: "0.0.1"' in (ROOT / "CITATION.cff").read_text(encoding="utf-8")


def test_brand_icon_and_sorted_banners_referenced_in_readme():
    ag = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    assert ag.get("logo") == "assets/Figurista.png"
    assert (ROOT / "assets" / "Figurista.png").is_file()

    ordered = [
        "assets/Figurista.png",
        "assets/banner/01-hero.jpeg",
        "assets/banner/02-features.jpeg",
        "assets/banner/03-highlights.jpeg",
        "assets/banner/04-engines.jpeg",
    ]
    for rel in ordered:
        assert (ROOT / rel).is_file(), f"Missing asset: {rel}"

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    positions = [readme.find(rel) for rel in ordered]
    assert all(pos >= 0 for pos in positions), f"Missing asset reference in README.md: {dict(zip(ordered, positions))}"
    assert positions == sorted(positions) and len(set(positions)) == len(positions), f"Assets out of order in README.md: {positions}"
    assert "Independent project. Not affiliated with or endorsed by any publisher." in readme
