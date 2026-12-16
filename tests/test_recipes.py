from __future__ import annotations

import re
from pathlib import Path

import yaml

RECIPES_DIR = Path(__file__).resolve().parents[1] / "skills" / "figurista" / "recipes"
SOURCES_PATH = Path(__file__).resolve().parents[1] / "skills" / "figurista" / "references" / "sources.yaml"

REQUIRED_HEADINGS = ("## When", "## Not When", "## Data Shape", "## Must Annotate", "## Mistakes", "## Evidence")


def _parse_sections(text: str) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for line in text.splitlines():
        if line.startswith("## "):
            current = line.strip()
            sections[current] = []
        elif current is not None:
            sections[current].append(line)
    return sections


def _check_recipe_folder(folder: Path, expected_count: int) -> None:
    files = sorted(folder.glob("*.md"))
    assert len(files) == expected_count, f"{folder}: expected {expected_count} recipes, got {len(files)}"
    valid_sources = set(yaml.safe_load(SOURCES_PATH.read_text(encoding="utf-8")).keys())

    for path in files:
        text = path.read_text(encoding="utf-8")
        sections = _parse_sections(text)
        for heading in REQUIRED_HEADINGS:
            assert heading in sections, f"{path.name}: missing {heading}"
            body = [ln for ln in sections[heading] if ln.strip()]
            assert body, f"{path.name}: empty {heading}"

        mistakes = [ln for ln in sections["## Mistakes"] if re.match(r"^\s*[-*]\s+", ln)]
        assert len(mistakes) == 3, f"{path.name}: expected 3 mistakes, got {len(mistakes)}"

        evidence_lines = [ln for ln in sections["## Evidence"] if ln.strip()]
        for ln in evidence_lines:
            m = re.match(r"^\s*[-*]\s+\[(R|E|T)\b([^]]*)\]", ln)
            assert m, f"{path.name}: bad evidence line '{ln}'"
            label, tail = m.group(1), m.group(2)
            if label in {"R", "E"}:
                ids = re.findall(r"[JS]\d+", tail)
                assert ids, f"{path.name}: [{label}] must cite a source id in '{ln}'"
                for sid in ids:
                    assert sid in valid_sources, f"{path.name}: unknown source id {sid}"


def test_scientific_recipes():
    _check_recipe_folder(RECIPES_DIR / "scientific", 19)


def test_social_recipes():
    folder = RECIPES_DIR / "social"
    _check_recipe_folder(folder, 23)
    combined = "\n".join(p.read_text(encoding="utf-8").lower() for p in folder.glob("*.md"))
    for term in ("weight", "cluster", "reference", "identif"):
        assert term in combined, f"social recipes missing guidance on '{term}'"
