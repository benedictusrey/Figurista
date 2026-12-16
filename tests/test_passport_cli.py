import subprocess
import sys

from figurista.passport import write_passport
from figurista.preflight import match
from figurista.profiles import load_profile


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
