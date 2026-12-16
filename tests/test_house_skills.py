from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))


def test_build_house_skills_for_verified_profiles(tmp_path):
    from build_house_skills import build

    out_dir = tmp_path / "skills"
    generated = build(out_dir)
    assert generated == ["apsr-style", "elsevier-style", "nature-style", "plos-style", "pnas-style", "science-style"]

    before = {p.name: p.read_text(encoding="utf-8") for p in out_dir.glob("*-style/SKILL.md")}
    generated_again = build(out_dir)
    assert generated_again == generated
    after = {p.name: p.read_text(encoding="utf-8") for p in out_dir.glob("*-style/SKILL.md")}
    assert before == after


def test_extract_profile_is_skipped(tmp_path):
    from build_house_skills import build

    pdir = tmp_path / "profiles"
    pdir.mkdir()
    sample = {
        "name": "cell",
        "status": "extract",
        "widths_mm": {"single": 85.0},
        "max_height_mm": None,
        "fonts": ["Arial"],
        "text_pt": [6.0, 8.0],
        "panel_label": None,
        "min_line_pt": None,
        "formats": ["pdf"],
        "rejected_formats": [],
        "raster_dpi": {"mixed": 300},
        "max_mb": None,
        "grayscale_required": False,
        "alt_text_required": False,
        "command": True,
        "forbids": [],
        "sources": [{"url": "https://www.cell.com/figureguidelines", "read_on": "2026-12-16", "status": "extract"}],
    }
    (pdir / "cell.json").write_text(json.dumps(sample), encoding="utf-8")
    out_dir = tmp_path / "skills"
    assert build(out_dir, profiles_dir=pdir) == []
