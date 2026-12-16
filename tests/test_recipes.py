from __future__ import annotations

import re
from pathlib import Path

import yaml

RECIPES_DIR = Path(__file__).resolve().parents[1] / "skills" / "figurista" / "recipes"
SOURCES_PATH = Path(__file__).resolve().parents[1] / "skills" / "figurista" / "references" / "sources.yaml"

EXPECTED_PLAYBOOKS = [
    "scientific-distributions-trends.md",
    "scientific-omics-imaging.md",
    "social-inference-surveys.md",
    "diagrams-abstracts.md",
]


def test_four_code_backed_craft_playbooks_exist():
    present = sorted(p.name for p in RECIPES_DIR.glob("*.md"))
    assert present == sorted(EXPECTED_PLAYBOOKS), f"Expected 4 playbooks, got {present}"
    assert not (RECIPES_DIR / "scientific").exists()
    assert not (RECIPES_DIR / "social").exists()


def test_playbooks_contain_python_code_and_valid_evidence():
    valid_sources = set(yaml.safe_load(SOURCES_PATH.read_text(encoding="utf-8")).keys())
    combined = []
    for name in EXPECTED_PLAYBOOKS:
        text = (RECIPES_DIR / name).read_text(encoding="utf-8")
        combined.append(text.lower())
        assert "```python" in text, f"{name}: missing runnable Python craft example"
        assert "figurista" in text, f"{name}: must reference figurista APIs"
        for m in re.finditer(r"\[(R|E)\b([^\]]*)\]", text):
            ids = re.findall(r"[JS]\d+", m.group(2))
            assert ids, f"{name}: missing source id in {m.group(0)}"
            for sid in ids:
                assert sid in valid_sources, f"{name}: unknown source id {sid}"

    full = "\n".join(combined)
    for term in ("weight", "cluster", "reference", "identif", "raincloud", "direct_labels", "check_figure"):
        assert term in full, f"Playbooks missing essential guidance term '{term}'"
