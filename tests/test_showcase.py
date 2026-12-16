from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from PIL import Image
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
SHOWCASE_DIR = ROOT / "showcase"

EXPECTED_FOLDERS = [
    "01-penguins",
    "02-temperature",
    "03-survival",
    "04-rnaseq",
    "05-benchmark",
    "06-microscopy",
    "07-coefficients",
    "08-event-study",
    "09-likert",
    "10-map-trend",
    "11-prisma",
    "12-graphical-abstract",
]


def test_all_12_showcase_folders_are_complete_and_passing(tmp_path):
    for name in EXPECTED_FOLDERS:
        folder = SHOWCASE_DIR / name
        assert folder.is_dir(), f"Missing showcase folder {name}"
        for req in ("command.txt", "figure.py", "before.png", "after.png", "after.pdf", "report.txt", "LICENCE.txt"):
            assert (folder / req).exists(), f"{name}: missing {req}"
        data_files = list((folder / "data").glob("*"))
        assert data_files, f"{name}: empty data/"
        lic = (folder / "LICENCE.txt").read_text(encoding="utf-8")
        assert "https://" in lic, f"{name}: LICENCE.txt missing URL"

        rep_txt = (folder / "report.txt").read_text(encoding="utf-8")
        assert "Figurista preflight: PASS" in rep_txt, f"{name}: report.txt did not PASS"
        assert "[OK     ] layout.collision" in rep_txt, f"{name}: missing layout.collision OK"
        assert "[OK     ] text.ascii_leak" in rep_txt, f"{name}: missing text.ascii_leak OK"
        assert "C:\\Users" not in rep_txt and "C:/Users" not in rep_txt, f"{name}: personal path leaked in report.txt"

        # Re-run figure.py in isolated temp dir and verify same preflight PASS
        out_tmp = tmp_path / name
        proc = subprocess.run(
            [sys.executable, str(folder / "figure.py"), "--out", str(out_tmp)],
            cwd=str(folder),
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 0, f"{name} rerun failed: {proc.stderr}"
        assert (out_tmp / "report.txt").exists()
        rerun_rep = (out_tmp / "report.txt").read_text(encoding="utf-8")
        assert "Figurista preflight: PASS" in rerun_rep
        assert "[OK     ] layout.collision" in rerun_rep
        assert "[OK     ] text.ascii_leak" in rerun_rep


def test_simulated_and_graphical_abstract_constraints():
    # Simulated figure 08 must display 'Simulated' inside the figure PDF text
    pdf_08 = SHOWCASE_DIR / "08-event-study" / "after.pdf"
    txt_08 = "\n".join((page.extract_text() or "") for page in PdfReader(str(pdf_08)).pages)
    assert "simulated" in txt_08.lower()

    # Graphical abstract 12 must satisfy Elsevier >= 1328 x 531 px
    with Image.open(SHOWCASE_DIR / "12-graphical-abstract" / "after.png") as im:
        assert im.width >= 1328 and im.height >= 531


def test_showcase_06_and_11_honest_data_attribution():
    lic06 = (SHOWCASE_DIR / "06-microscopy" / "LICENCE.txt").read_text(encoding="utf-8")
    assert "skimage.data.cell" in lic06 and "10.1364/OE.26.010729" in lic06
    assert (SHOWCASE_DIR / "06-microscopy" / "data" / "cell_qpi.npy").exists()

    pdf_11 = SHOWCASE_DIR / "11-prisma" / "after.pdf"
    txt_11 = "\n".join((page.extract_text() or "") for page in PdfReader(str(pdf_11)).pages)
    assert "illustrative" in txt_11.lower()


def test_v2_hero_real_benchmark_and_accurate_alt_text():
    import pandas as pd
    from figurista.palette import FIVE, audit

    bench = pd.read_csv(SHOWCASE_DIR / "05-benchmark" / "data" / "palette_benchmark.csv")
    row_five = bench.loc[bench["palette"] == "Figurista Five"].iloc[0]
    assert abs(float(row_five["min_delta_e_cvd"]) - audit(FIVE).min_delta_e) < 0.1

    alt07 = (SHOWCASE_DIR / "07-coefficients" / "after.alt-text.md").read_text(encoding="utf-8")
    assert "+4 years" not in alt07
    assert "6.28" in alt07 or "6.3" in alt07

    hero = SHOWCASE_DIR / "hero-before-after.png"
    assert hero.is_file()
    with Image.open(hero) as im:
        assert im.width >= 2000
        assert im.info.get("dpi", (0, 0))[0] >= 250
