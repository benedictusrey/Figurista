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
    assert ag.get("version") == "0.0.2"
    assert isinstance(ag.get("suggestedPrompts"), list) and 1 <= len(ag["suggestedPrompts"]) <= 3
    logo_rel = ag.get("logo", "")
    assert logo_rel and (ROOT / logo_rel).is_file(), f"Missing logo file: {logo_rel}"

    cc = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert cc.get("version") == "0.0.2"
    mp = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    assert mp["plugins"][0]["version"] == "0.0.2"
    assert 'version = "0.0.2"' in (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert 'version: "0.0.2"' in (ROOT / "CITATION.cff").read_text(encoding="utf-8")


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


def test_community_health_gitignore_and_no_secret_leaks():
    import subprocess

    required_files = [
        "CONTRIBUTING.md",
        "SECURITY.md",
        "CODE_OF_CONDUCT.md",
        ".github/PULL_REQUEST_TEMPLATE.md",
        ".github/ISSUE_TEMPLATE/config.yml",
        ".github/ISSUE_TEMPLATE/bug_report.yml",
        ".github/ISSUE_TEMPLATE/journal_profile.yml",
    ]
    for rel in required_files:
        p = ROOT / rel
        assert p.is_file(), f"Missing community/release file: {rel}"
        if rel.endswith(".yml"):
            parsed = yaml.safe_load(p.read_text(encoding="utf-8"))
            assert isinstance(parsed, dict) and parsed, f"Invalid YAML template: {rel}"

    assert not (ROOT / ".github" / "workflows").exists()

    gi = (ROOT / ".gitignore").read_text(encoding="utf-8")
    for pat in (".env", "*.pem", "*.key", ".claude/settings.local.json"):
        assert pat in gi, f"Missing .gitignore rule: {pat}"

    secret_re = re.compile(
        r"ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{20,}|"
        r"AIza[0-9A-Za-z\-_]{35}|AKIA[0-9A-Z]{16}|BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY"
    )
    tracked = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True).splitlines()
    for rel in tracked:
        if rel.endswith((".png", ".jpg", ".jpeg", ".pdf", ".tiff", ".svg", ".whl", ".pyc")):
            continue
        p = ROOT / rel
        if not p.is_file():
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        # Exclude this test file's own regex literal
        if rel == "tests/test_skill_files.py":
            continue
        assert not secret_re.search(txt), f"Potential secret literal detected in {rel}"
