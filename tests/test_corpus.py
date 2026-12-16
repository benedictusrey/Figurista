from __future__ import annotations

from pathlib import Path

import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CORPUS_DIR = ROOT / "corpus"
CORPUS_IMAGES = ROOT / "inputs" / "corpus-figures"


def test_sources_structure_and_splits():
    sources = pd.read_csv(CORPUS_DIR / "sources.csv")
    assert len(sources) == 240
    assert sources["field"].value_counts().to_dict()
    assert len(sources["field"].unique()) == 10
    assert (sources["field"].value_counts() == 24).all()
    assert (sources["doi"].value_counts() <= 2).all()
    assert sources["split"].value_counts().to_dict() == {"build": 144, "tune": 48, "heldout": 48}

    # No DOI may appear in two splits
    doi_splits = sources.groupby("doi")["split"].nunique()
    assert (doi_splits == 1).all()

    # Every row has verified open licence and https link
    assert sources["licence"].notna().all()
    assert sources["licence_url"].str.startswith("https://").all()
    assert sources["licence"].str.contains("CC BY|CC0", case=False, na=False).all()


def test_every_repository_corpus_image_is_cc_by_or_cc0():
    sources = pd.read_csv(CORPUS_DIR / "sources.csv")
    assert (CORPUS_IMAGES / "ATTRIBUTION.csv").exists()
    by_id = sources.set_index("figure_id")
    imgs = [p for p in CORPUS_IMAGES.rglob("*") if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".webp"}]
    if not imgs:
        # Clean clones without fetched local corpus binaries still verify manifest licences above
        return
    assert len(imgs) == 240
    for img_path in imgs:
        fig_id = img_path.stem
        assert fig_id in by_id.index, f"Unregistered image: {img_path}"
        lic = str(by_id.loc[fig_id, "licence"])
        assert "CC BY" in lic.upper() or "CC0" in lic.upper()
        with Image.open(img_path) as im:
            assert im.width >= 100 and im.height >= 100


def test_annotations_code_build_and_tune_only():
    sources = pd.read_csv(CORPUS_DIR / "sources.csv")
    ann = pd.read_csv(CORPUS_DIR / "annotations.csv")
    expected_ids = set(sources.loc[sources["split"].isin(["build", "tune"]), "figure_id"])
    assert set(ann["figure_id"]) == expected_ids
    assert len(ann) == 192


def test_promote_rule_thresholds_and_krippendorff_alpha():
    import sys
    sys.path.insert(0, str(CORPUS_DIR))
    from analysis import krippendorff_alpha, promote

    df = pd.DataFrame({
        "quality_score": [4] * 20 + [3] * 20,
        # 12/20 = 60% vs 9/20 = 45% -> diff 15 pp -> promoted
        "pat_promote": [True] * 12 + [False] * 8 + [True] * 9 + [False] * 11,
        # 12/20 = 60% vs 10/20 = 50% -> diff 10 pp -> not promoted
        "pat_small_diff": [True] * 12 + [False] * 8 + [True] * 10 + [False] * 10,
        # 11/20 = 55% vs 4/20 = 20% -> < 60% -> not promoted
        "pat_low_good": [True] * 11 + [False] * 9 + [True] * 4 + [False] * 16,
    })
    res = promote(df).set_index("pattern")
    assert bool(res.loc["pat_promote", "promoted"]) is True
    assert bool(res.loc["pat_small_diff", "promoted"]) is False
    assert bool(res.loc["pat_low_good", "promoted"]) is False

    assert krippendorff_alpha(["a", "b", "c", "a"], ["a", "b", "c", "a"]) == 1.0
    assert krippendorff_alpha(["a", "b", "a", "b"], ["b", "a", "b", "a"]) < 0.67

    only_good = df[df["quality_score"] >= 4].copy()
    assert promote(only_good).empty


def test_analysis_tune_coverage_bar_logic_and_code_corpus_word_boundaries():
    import sys

    sys.path.insert(0, str(CORPUS_DIR))
    sys.path.insert(0, str(ROOT / "tools"))
    from analysis import _tune_covered
    from code_corpus import _analyze_caption

    assert _tune_covered("bar") is True
    assert _tune_covered("line") is True
    assert _tune_covered("pie") is False

    # False-positive traps: "heatmap" != map, "colorbar" != bar, "usd" != sd, "(a) ... a)" == 1 panel
    cap = _analyze_caption("Heatmap (a) with colorbar showing USD spending a) trend.", "sociology_demo")
    assert cap["chart_form"] == "heatmap_matrix"
    assert cap["uncertainty_named"] == "no"
    assert cap["num_panels"] == 1
