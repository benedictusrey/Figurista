from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHOWCASE = ROOT / "showcase"
CLI = ROOT / "skills" / "figurista" / "scripts" / "figurista_cli.py"


def test_advise_routes_scientific_and_social_datasets():
    from figurista.advise import advise_dataset

    pg = advise_dataset(SHOWCASE / "01-penguins" / "data" / "penguins.csv", journal="nature", claim="Gentoo heavier")
    assert "raincloud" in pg.primary_form.lower()
    assert pg.companion_panel and "scatter" in pg.companion_panel.lower()
    assert any("missing" in h.lower() for h in pg.hazards)
    assert any("gridline" in o.lower() for o in pg.journal_overrides)

    km = advise_dataset(SHOWCASE / "03-survival" / "data" / "colon.csv", journal="elsevier")
    assert "kaplan-meier" in km.primary_form.lower()
    assert "Number-at-risk" in (km.companion_panel or "")

    es = advise_dataset(SHOWCASE / "08-event-study" / "data" / "event_study_simulated.csv", journal="neutral")
    assert "event-study" in es.primary_form.lower()

    wvs = advise_dataset(SHOWCASE / "09-likert" / "data" / "wvs_survey.csv", journal="neutral")
    assert "likert" in wvs.primary_form.lower()

    de = advise_dataset(SHOWCASE / "04-rnaseq" / "data" / "nci60_de.csv", journal="pnas")
    assert "volcano" in de.primary_form.lower()

    cf = advise_dataset(SHOWCASE / "07-coefficients" / "data" / "gapminder_indicators.csv", journal="apsr")
    assert cf.look == "monochrome"
    assert any("alt-text" in o.lower() for o in cf.journal_overrides)


def test_advise_detects_pii_small_n_skew_and_high_cardinality(tmp_path):
    from figurista.advise import advise_dataset

    csv_p = tmp_path / "messy.csv"
    rows = ["patient_id,email,group,value"]
    for i in range(1, 9):
        for r in range(4):
            val = 1.0 + 0.15 * r if r < 3 else 120.0
            rows.append(f"p{i},p{i}@example.org,G{i},{val}")
    csv_p.write_text("\n".join(rows), encoding="utf-8")

    adv = advise_dataset(csv_p, journal="nature")
    joined = " | ".join(adv.hazards).lower()
    assert "pii-risk" in joined and "email" in joined
    assert "repeated" in joined
    assert "min n = 4" in joined
    assert "k = 8 > 5" in joined
    assert "skewed" in joined


def test_cli_advise_json_and_unverified_journal(tmp_path):
    proc = subprocess.run(
        [sys.executable, str(CLI), "advise", str(SHOWCASE / "01-penguins" / "data" / "penguins.csv"), "--journal", "nature", "--json"],
        cwd=str(tmp_path),
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)
    assert data["width_slot"] == "double" and "raincloud" in data["primary_form"].lower()

    bad = subprocess.run(
        [sys.executable, str(CLI), "advise", str(SHOWCASE / "01-penguins" / "data" / "penguins.csv"), "--journal", "lancet"],
        cwd=str(tmp_path),
        capture_output=True,
        text=True,
        check=False,
    )
    assert bad.returncode == 2 and "no verified profile" in bad.stderr


def test_advise_handles_bom_multiline_csv_secondary_cat_and_yaml_quotes(tmp_path):
    import yaml
    from figurista.advise import advise_dataset

    csv_p = tmp_path / "bom_multi.csv"
    lines = ["\ufeffregion,cohort,val"]
    for i in range(6):
        lines.append(f'"North\nBelt",C{i},{10 + i}')
    csv_p.write_text("\n".join(lines), encoding="utf-8")

    adv = advise_dataset(csv_p, journal="nature", claim='Adelie "control" > \'baseline\' by +10%')
    assert adv.n_rows == 6
    joined = " | ".join(adv.hazards).lower()
    assert "k = 6 > 5" in joined
    parsed_yaml = yaml.safe_load(adv.brief_yaml)
    assert parsed_yaml["claim"] == 'Adelie "control" > \'baseline\' by +10%'


def test_advise_handles_ragged_csv_binaries_nathumbehav_science_matrices_and_labels(tmp_path):
    import pytest
    from figurista.advise import advise_dataset
    from figurista.profiles import load_profile
    from figurista.style import figure

    npy = tmp_path / "img.npy"
    npy.write_bytes(b"\x93NUMPYdummy")
    with pytest.raises(ValueError, match="Unsupported binary"):
        advise_dataset(npy, journal="nature")

    ragged = tmp_path / "ragged.csv"
    ragged.write_text("group,val\nAlpha Group (very long label),10,extra\nBeta Group,20\nGamma Group,30\n", encoding="utf-8")
    adv_rag = advise_dataset(ragged, journal="nathumbehav")
    assert adv_rag.width_slot in load_profile("nathumbehav").widths_mm
    with figure(load_profile("nathumbehav"), adv_rag.width_slot, adv_rag.height_mm):
        pass
    h_join = " | ".join(adv_rag.hazards).lower()
    assert "malformed csv" in h_join
    assert "long category" in h_join
    assert "dot" in adv_rag.primary_form.lower() or "lollipop" in adv_rag.primary_form.lower()

    # Science forbids embedded interior title -> must NOT recommend editorial_header
    adv_sci = advise_dataset(SHOWCASE / "08-event-study" / "data" / "event_study_simulated.csv", journal="science")
    assert "editorial_header" not in adv_sci.primitives

    # Cross-sectional unique country IDs should not pollute cat_cols with k=142
    adv_gap = advise_dataset(SHOWCASE / "07-coefficients" / "data" / "gapminder_indicators.csv", journal="apsr")
    assert "k = 142" not in " | ".join(adv_gap.hazards)

    # Wide expression matrix should route to heatmap/matrix
    adv_hm = advise_dataset(SHOWCASE / "04-rnaseq" / "data" / "nci60_top_heatmap.csv", journal="pnas")
    assert "heatmap" in adv_hm.primary_form.lower()

    # 1-row summary table should NOT route to raincloud
    adv_pr = advise_dataset(SHOWCASE / "11-prisma" / "data" / "prisma_counts.csv", journal="plos")
    assert "raincloud" not in adv_pr.primary_form.lower()
