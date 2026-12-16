from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))


@pytest.mark.parametrize("harness", ["claude", "codex", "antigravity"])
def test_cross_platform_install_dry_run_and_uninstall(tmp_path, harness):
    from install import install, uninstall

    keep = tmp_path / ("my-existing-plugin" if harness == "antigravity" else "my-other-skill")
    keep.mkdir()
    (keep / "SKILL.md").write_text("keep me", encoding="utf-8")

    dry = install(tmp_path, harness=harness, dry_run=True)
    assert "figurista" in dry.installed
    assert not (tmp_path / "figurista").exists()

    res = install(tmp_path, harness=harness)
    assert "figurista" in res.installed
    assert (keep / "SKILL.md").exists()

    if harness == "antigravity":
        pdir = tmp_path / "figurista"
        assert (pdir / "plugin.json").is_file()
        assert (pdir / "assets" / "Figurista.png").is_file()
        skill_dir = pdir / "skills" / "figurista"
    else:
        skill_dir = tmp_path / "figurista"

    assert (skill_dir / "SKILL.md").is_file()
    cli = skill_dir / "scripts" / "figurista_cli.py"
    assert cli.is_file()
    proc = subprocess.run([sys.executable, str(cli), "--help"], cwd=str(tmp_path), capture_output=True, text=True, check=False)
    assert proc.returncode == 0
    assert "Figurista" in proc.stdout

    removed = uninstall(tmp_path)
    assert "figurista" in removed
    assert not (tmp_path / "figurista").exists()
    assert (keep / "SKILL.md").exists()


def test_uninstall_refuses_path_traversal_in_manifest(tmp_path):
    from install import MANIFEST_NAME, uninstall

    target = tmp_path / "skills"
    target.mkdir()
    outside = tmp_path / "outside_secret"
    outside.mkdir()
    (target / MANIFEST_NAME).write_text(json.dumps(["../outside_secret"]), encoding="utf-8")
    with pytest.raises(ValueError, match="Unsafe"):
        uninstall(target)
    assert outside.exists()


def test_install_skips_unmanaged_unless_force(tmp_path):
    from install import install

    unmanaged = tmp_path / "figurista"
    unmanaged.mkdir()
    (unmanaged / "custom.txt").write_text("user", encoding="utf-8")
    res_skip = install(tmp_path, harness="claude")
    assert res_skip.skipped == ["figurista"] and (unmanaged / "custom.txt").exists()
    res_force = install(tmp_path, harness="claude", force=True)
    assert res_force.installed == ["figurista"] and (tmp_path / "figurista" / "SKILL.md").is_file()
