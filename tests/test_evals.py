from __future__ import annotations

import sys
from pathlib import Path

import pytest
from PIL import Image, PngImagePlugin
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))


def test_plan_matrix_size():
    from run import plan

    tasks = [f"{i:02d}" for i in range(1, 13)]
    arms = ["baseline", "figurista", "kdense"]
    runs = plan(tasks, arms, 5)
    assert len(runs) == 180


def test_summarise_wilson_interval_for_42_of_60():
    from score import summarise

    votes = [{"task_id": f"{(i % 12) + 1:02d}", "winner": "figurista" if i < 42 else "baseline"} for i in range(60)]
    s = summarise(votes)
    assert s.share == pytest.approx(0.70, abs=1e-6)
    assert s.ci_low == pytest.approx(0.575, abs=0.002)
    assert s.ci_high == pytest.approx(0.801, abs=0.002)
    assert sum(s.wins_per_task.values()) == 42


def test_blind_strips_arm_names_and_metadata(tmp_path):
    from run import Run, blind
    from figurista.export import export
    from figurista.profiles import load_profile
    from figurista.style import figure

    prof = load_profile("neutral")
    arm_a_dir = tmp_path / "figurista_arm"
    arm_b_dir = tmp_path / "baseline_arm"
    arm_a_dir.mkdir()
    arm_b_dir.mkdir()

    for d, name in [(arm_a_dir, "figurista"), (arm_b_dir, "baseline")]:
        with figure(prof, "single", 50) as fig:
            fig.add_subplot().plot([0, 1], [0, 1])
            export(fig, d / f"task01_{name}", prof, ["png", "pdf"])
        # Inject identifying PNG text metadata
        png_p = d / f"task01_{name}.png"
        with Image.open(png_p) as im:
            meta = PngImagePlugin.PngInfo()
            meta.add_text("Software", f"Created by {name}")
            im.save(png_p, pnginfo=meta)

    runs = [
        Run("01", "figurista", 1, arm_a_dir / "task01_figurista.png"),
        Run("01", "baseline", 1, arm_b_dir / "task01_baseline.png"),
        Run("02", "figurista", 1, arm_a_dir / "task01_figurista.pdf"),
        Run("02", "baseline", 1, arm_b_dir / "task01_baseline.pdf"),
    ]
    out = tmp_path / "blinded"
    pairs = blind(runs, seed=2026, out_dir=out)
    assert len(pairs) == 2

    for pair in pairs:
        for side in ("left_path", "right_path"):
            p = Path(pair[side])
            assert "figurista" not in p.name.lower()
            assert "baseline" not in p.name.lower()
            raw = p.read_bytes().lower()
            assert b"figurista" not in raw and b"baseline" not in raw
            if p.suffix == ".png":
                with Image.open(p) as im:
                    assert im.info.get("Software") is None
            elif p.suffix == ".pdf":
                meta = PdfReader(str(p)).metadata or {}
                assert not any("figurista" in str(v).lower() or "baseline" in str(v).lower() for v in meta.values())


def test_held_out_tasks_and_traps_complete():
    import yaml

    tasks_dir = ROOT / "evals" / "tasks"
    traps_dir = ROOT / "evals" / "traps"
    assert len(list(tasks_dir.glob("*/task.yaml"))) == 12
    assert len(list(traps_dir.glob("*/trap.yaml"))) == 10

    for tdir in sorted(tasks_dir.iterdir()):
        meta = yaml.safe_load((tdir / "task.yaml").read_text(encoding="utf-8"))
        assert (tdir / meta["data_file"]).exists(), f"{tdir.name}: missing data_file"
        lic = (tdir / "LICENCE.txt").read_text(encoding="utf-8")
        assert "https://" in lic, f"{tdir.name}: missing https licence link"


def test_blind_keeps_three_arms_and_strips_svg_and_xmp(tmp_path):
    from run import Run, blind
    from score import summarise

    svg_a = tmp_path / "figurista.svg"
    svg_b = tmp_path / "baseline.svg"
    svg_c = tmp_path / "kdense.svg"
    for p, label in [(svg_a, "figurista"), (svg_b, "baseline"), (svg_c, "kdense")]:
        p.write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg"><!-- {label} --><metadata>{label}</metadata></svg>',
            encoding="utf-8",
        )

    runs = [
        Run("01", "figurista", 1, svg_a),
        Run("01", "baseline", 1, svg_b),
        Run("01", "kdense", 1, svg_c),
    ]
    out = tmp_path / "blind3"
    pairs = blind(runs, seed=7, out_dir=out)
    # 3 arms -> 2 pairs involving figurista (vs baseline and vs kdense), never drops an arm
    assert len(pairs) == 2
    comps = {tuple(sorted(p["key"].values())) for p in pairs}
    assert comps == {("baseline", "figurista"), ("figurista", "kdense")}
    for pair in pairs:
        for side in ("left_path", "right_path"):
            raw = Path(pair[side]).read_text(encoding="utf-8").lower()
            assert "figurista" not in raw and "baseline" not in raw and "kdense" not in raw

    votes = [
        {"task_id": "01", "comparator": "baseline", "winner": "figurista"},
        {"task_id": "01", "comparator": "kdense", "winner": "kdense"},
    ]
    s = summarise(votes)
    assert s.per_comparator["baseline"].wins == 1
    assert s.per_comparator["kdense"].wins == 0


def test_strip_metadata_preserves_white_bg_on_rgba_and_dpi(tmp_path):
    from run import _strip_metadata

    src = tmp_path / "rgba.png"
    dst = tmp_path / "clean.png"
    im = Image.new("RGBA", (80, 60), (0, 0, 0, 0))
    im.save(src, format="PNG", dpi=(300, 300))
    _strip_metadata(src, dst)
    with Image.open(dst) as out:
        assert out.mode == "RGB"
        assert out.getpixel((10, 10)) == (255, 255, 255)
        assert out.info.get("dpi")[0] == pytest.approx(300, abs=1)


def test_blind_all_pairs_without_focal_arm_and_summarise_validates_winner(tmp_path):
    from run import Run, blind
    from score import summarise, unblind_votes

    runs = [Run("01", "arm_a", 1), Run("01", "arm_b", 1), Run("01", "arm_c", 1)]
    pairs = blind(runs, seed=1, out_dir=None, focal_arm="missing_focal")
    assert len(pairs) == 3

    key_pairs = blind([Run("01", "figurista", 1), Run("01", "baseline", 1)], seed=1, out_dir=None)
    unblinded = unblind_votes([{"pair_id": key_pairs[0]["pair_id"], "choice": "left"}], key_pairs)
    assert unblinded[0]["winner"] in {"figurista", "baseline"}

    with pytest.raises(ValueError, match="winner"):
        summarise([{"task_id": "01", "winner": "left"}])


def test_blind_normalizes_mixed_tiff_and_png_pair_to_png(tmp_path):
    from run import Run, blind

    tif = tmp_path / "arm_a.tiff"
    png = tmp_path / "arm_b.png"
    Image.new("RGBA", (60, 40), (20, 40, 60, 200)).save(tif, format="TIFF")
    Image.new("RGB", (60, 40), (20, 40, 60)).save(png, format="PNG")
    pairs = blind([Run("01", "figurista", 1, tif), Run("01", "baseline", 1, png)], seed=42, out_dir=tmp_path / "mixed")
    assert len(pairs) == 1
    assert Path(pairs[0]["left_path"]).suffix == ".png"
    assert Path(pairs[0]["right_path"]).suffix == ".png"
    with Image.open(pairs[0]["left_path"]) as im:
        assert im.mode == "RGB"
