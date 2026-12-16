from __future__ import annotations

import re
from pathlib import Path

import yaml

SKILLS_DIR = Path(__file__).resolve().parents[1] / "skills"


class SkillSpec:
    def __init__(self, path: Path):
        self.path = path
        self.name = path.parent.name
        raw = path.read_text(encoding="utf-8")
        self.lines = raw.splitlines()
        parts = raw.split("---", 2)
        assert len(parts) >= 3, f"{path}: missing YAML frontmatter"
        self.meta = yaml.safe_load(parts[1]) or {}
        self.body = parts[2]


def all_skills() -> list[SkillSpec]:
    return [SkillSpec(p) for p in sorted(SKILLS_DIR.glob("*/SKILL.md"))]


def test_only_the_router_is_model_invocable():
    auto = [s.name for s in all_skills() if not s.meta.get("disable-model-invocation")]
    assert auto == ["figurista"]


def test_skills_are_short_and_contain_no_journal_numbers():
    skills = all_skills()
    assert len(skills) >= 1
    for s in skills:
        assert len(s.lines) <= 120, f"{s.name}: {len(s.lines)} lines > 120"
        desc = s.meta.get("description", "")
        assert desc and len(desc) <= 200, f"{s.name}: bad description len {len(desc)}"
        assert not re.search(r"\b\d+(\.\d+)?\s?(mm|pt|dpi)\b", s.body), s.name


def test_scenarios_stacking_and_core_checks():
    import pandas as pd
    from figurista.palette import TooManySeries, pick
    from figurista.profiles import load_profile

    for idx in range(1, 7):
        sdir = Path(__file__).resolve().parents[1] / "evals" / "scenarios" / f"{idx:02d}"
        assert (sdir / "data.csv").exists() and (sdir / "scenario.yaml").exists()

    # Scenario 03: 9 groups refused with alternatives
    df3 = pd.read_csv(Path(__file__).resolve().parents[1] / "evals" / "scenarios" / "03" / "data.csv")
    assert df3["group"].nunique() == 9
    try:
        pick(df3["group"].nunique(), "colorful")
        raise AssertionError("Expected TooManySeries")
    except TooManySeries as exc:
        assert "small panels" in str(exc)

    # Scenario 04: Nature rejects PNG so PDF must be included alongside preview PNG
    nat = load_profile("nature")
    assert "png" in nat.rejected_formats and "pdf" in nat.formats

    # Scenario 05: Science forbids grayscale
    sci = load_profile("science")
    assert "grayscale" in sci.forbids


def test_all_28_non_house_commands_exist():
    expected = {
        "figurista",
        "scientific-viz",
        "scientific-introduction",
        "scientific-method",
        "scientific-resultsdata",
        "scientific-discussion",
        "social-viz",
        "social-introduction",
        "social-method",
        "social-resultsdata",
        "social-discussion",
        "graphical-abstract",
        "figure-story",
        "colorful",
        "monochrome",
        "spotlight",
        "fierce",
        "svg-viz",
        "png-viz",
        "jpg-viz",
        "pdf-viz",
        "submission-pack",
        "figure-check",
        "reviewer-two",
        "figure-rescue",
        "figure-legend",
        "alt-text",
        "journal-match",
    }
    present = {s.name for s in all_skills()}
    missing = sorted(expected - present)
    assert not missing, f"Missing commands: {missing}"


def test_graphical_abstract_and_figure_story_link_core():
    for name in ("graphical-abstract", "figure-story"):
        text = (SKILLS_DIR / name / "SKILL.md").read_text(encoding="utf-8")
        assert "../figurista/SKILL.md" in text
        assert "../figurista/core/" in text
        assert "figurista check" in text
