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
    by_id = sources.set_index("figure_id")
    imgs = [p for p in CORPUS_IMAGES.rglob("*") if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".webp"}]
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
