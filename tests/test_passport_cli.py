import subprocess
import sys

import pytest

from figurista.export import export
from figurista.passport import write_passport
from figurista.preflight import check, match
from figurista.profiles import load_profile
from figurista.style import figure


def test_passport_records_hashes_sources_and_ai_disclosure(tmp_path):
    data = tmp_path / "data.csv"
    data.write_text("x,y\n1,2\n", encoding="utf-8")
    script = tmp_path / "make_fig.py"
    script.write_text("print('fig')\n", encoding="utf-8")

    p = load_profile("apsr")
    brief = {"claim": "Trust drops among non-voters", "n": "1200 respondents"}
    out = write_passport(tmp_path / "fig1", brief, p, [data], script, ai_tool="Claude Code")
    text = out.read_text(encoding="utf-8")

    import hashlib
    expected_sha = hashlib.sha256(data.read_bytes()).hexdigest()
    assert expected_sha in text
    assert "make_fig.py" in text
    assert "matplotlib" in text
    assert p.sources[0].url in text
    assert p.sources[0].read_on in text
    assert "[AUTHOR: confirm you checked this figure]" in text
    assert "Methods:" in text and "Caption:" in text


def test_cli_check_fails_plain_mpl_and_unknown_journal(plain_mpl_pdf):
    proc = subprocess.run(
        [sys.executable, "-m", "figurista", "check", str(plain_mpl_pdf), "--journal", "nature", "--width", "single"],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 1
    assert "font.type3" in proc.stdout

    bad = subprocess.run(
        [sys.executable, "-m", "figurista", "check", str(plain_mpl_pdf), "--journal", "qje", "--width", "single"],
        capture_output=True,
        text=True,
    )
    assert bad.returncode == 2
    assert "nature" in (bad.stdout + bad.stderr)


def test_match_and_cli_match(nature_files):
    reports = match(nature_files[".pdf"])
    assert reports["nature"].passed
    assert not reports["plos"].passed

    proc = subprocess.run(
        [sys.executable, "-m", "figurista", "match", str(nature_files[".pdf"])],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0
    assert "nature" in proc.stdout and "PASS" in proc.stdout


def test_passport_raises_on_missing_data_and_logs_figurista_version(tmp_path):
    p = load_profile("neutral")
    script = tmp_path / "make_fig.py"
    script.write_text("print(1)\n", encoding="utf-8")
    with pytest.raises(FileNotFoundError):
        write_passport(tmp_path / "fig", {"claim": "c"}, p, [tmp_path / "missing.csv"], script)

    data = tmp_path / "ok.csv"
    data.write_text("x\n1\n", encoding="utf-8")
    out = write_passport(tmp_path / "fig", {"claim": "c"}, p, [data], script)
    assert "figurista:" in out.read_text(encoding="utf-8")


def test_cli_allows_graphical_abstract_and_rejects_bad_colors(tmp_path):
    from PIL import Image

    ga = tmp_path / "ga.jpg"
    Image.new("RGB", (1328, 531), (255, 255, 255)).save(ga, dpi=(500, 500))
    ok = subprocess.run(
        [sys.executable, "-m", "figurista", "check", str(ga), "--journal", "elsevier", "--width", "graphical_abstract"],
        capture_output=True,
        text=True,
    )
    assert ok.returncode == 0, ok.stdout + ok.stderr

    bad_col = subprocess.run(
        [sys.executable, "-m", "figurista", "check", str(ga), "--journal", "elsevier", "--width", "graphical_abstract", "--colors", "red,blue"],
        capture_output=True,
        text=True,
    )
    assert bad_col.returncode == 2


def test_clean_export_reports_glyph_missing_ok(tmp_path):
    p = load_profile("nature")
    with figure(p, "single", 60) as fig:
        fig.add_subplot().plot([0, 1], [0, 1])
        [pdf] = export(fig, tmp_path / "clean", p, ["pdf"])
    rep = check(pdf, p, "single")
    gm = {f.id: f for f in rep.findings}["glyph.missing"]
    assert gm.level == "ok"


def test_cli_rejects_directories_corrupt_pdfs_and_unknown_files(tmp_path):
    d = tmp_path / "subdir"
    d.mkdir()
    p_dir = subprocess.run(
        [sys.executable, "-m", "figurista", "check", str(d), "--journal", "nature", "--width", "single"],
        capture_output=True,
        text=True,
    )
    assert p_dir.returncode == 2

    bad_pdf = tmp_path / "corrupt.pdf"
    bad_pdf.write_bytes(b"NOT A REAL PDF")
    p_bad = subprocess.run(
        [sys.executable, "-m", "figurista", "check", str(bad_pdf), "--journal", "nature", "--width", "single"],
        capture_output=True,
        text=True,
    )
    assert p_bad.returncode == 2
    assert "Traceback" not in p_bad.stderr

    doc = tmp_path / "notes.docx"
    doc.write_bytes(b"PK\x03\x04dummy")
    rep = check(doc, load_profile("neutral"), "single")
    assert not rep.passed
    assert {f.id: f for f in rep.findings}["format.accepted"].level == "fail"
