import importlib.resources
import os
import subprocess
import sys
from pathlib import Path

import pytest

from figurista.profiles import UnverifiedJournal, list_profiles, load_profile


def test_nature_matches_its_published_guide():
    p = load_profile("nature")
    assert p.widths_mm == {"single": 89.0, "onehalf": 136.0, "double": 183.0}
    assert p.max_height_mm == 170.0
    assert p.text_pt == (5.0, 7.0)
    assert (p.panel_label.case, p.panel_label.pt, p.panel_label.weight) == ("lower", 8.0, "bold")
    assert {"png", "jpg", "tiff"} <= set(p.rejected_formats)


def test_science_differs_from_nature():
    p = load_profile("science")
    assert p.widths_mm == {"single": 90.0, "onehalf": 144.0, "double": 184.0}
    assert (p.panel_label.case, p.panel_label.pt) == ("upper", 9.0)
    assert p.text_pt == (6.0, None)


def test_apsr_needs_grayscale_and_alt_text():
    p = load_profile("apsr")
    assert p.grayscale_required and p.alt_text_required


def test_unknown_journal_is_refused_not_guessed():
    with pytest.raises(UnverifiedJournal, match="no verified profile"):
        load_profile("qje")


@pytest.mark.parametrize("name", list_profiles())
def test_every_profile_has_a_dated_source(name):
    for s in load_profile(name).sources:
        assert s.url.startswith("https://") and s.read_on and s.status in {"read", "extract"}


def test_profiles_packaged_inside_figurista_module():
    pkg_profiles = importlib.resources.files("figurista") / "profiles"
    assert (pkg_profiles / "nature.json").is_file()
    assert (pkg_profiles / "schema.json").is_file()


def test_portable_cli_script_runs_without_installed_package(tmp_path):
    script = Path(__file__).resolve().parents[1] / "skills" / "figurista" / "scripts" / "figurista_cli.py"
    assert script.is_file()
    env = os.environ.copy()
    env["PYTHONPATH"] = str(tmp_path)  # isolate from cwd/editable expectations
    proc = subprocess.run(
        [sys.executable, str(script), "--help"],
        cwd=str(tmp_path),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0
    assert "Figurista" in proc.stdout


def test_prop_cycle_never_forces_dashed_helper_lines_and_panel_label_tagged():
    from figurista.style import figure, panel_label

    p = load_profile("apsr")
    for look in ("monochrome", "spotlight"):
        with figure(p, "single", 60, look=look) as fig:
            ax = fig.add_subplot()
            lines = [ax.plot([0, 1], [i, i])[0] for i in range(4)]
            assert all(ln.get_linestyle() == "-" for ln in lines)
            lbl = panel_label(ax, 0, p)
            assert getattr(lbl, "_figurista_panel_label", False) is True


def test_stale_profile_warns_past_365_days(tmp_path):
    import json
    import warnings
    from figurista.profiles import _profiles_root

    src_dir = _profiles_root()
    for item in src_dir.iterdir():
        if item.is_file() and item.name.endswith(".json"):
            data = json.loads(item.read_text(encoding="utf-8"))
            if item.name == "nature.json":
                data["sources"][0]["read_on"] = "2020-01-01"
            (tmp_path / item.name).write_text(json.dumps(data), encoding="utf-8")

    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        load_profile("nature", profiles_dir=tmp_path)
    assert any("365 days old" in str(x.message).lower() for x in w)
