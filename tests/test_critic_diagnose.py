from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from figurista.craft import range_frame
from figurista.export import export
from figurista.palette import FIVE, pick
from figurista.profiles import load_profile
from figurista.style import figure

ROOT = Path(__file__).resolve().parents[1]


def test_critic_score_separates_defective_from_high_craft_figures(tmp_path):
    from figurista.critic import format_critic_score, score_figure

    nat = load_profile("nature")
    # 1. Defective figure: colliding text, curve crossing, ASCII leak, bloated y-label, low-CVD red/green
    with figure(nat, "double", 75, look="journal") as fig_bad:
        fig_bad.set_layout_engine(None)
        ax = fig_bad.add_axes([0.36, 0.18, 0.36, 0.68])
        x = np.linspace(0, 10, 80)
        ax.plot(x, 2 * x, lw=1.8, color="#d62728")
        ax.text(5.0, 10.0, "Curve Hit -log10(p) um2", ha="center", va="center", fontsize=6.5)
        ax.text(5.0, 10.1, "Colliding Label", ha="center", va="center", fontsize=6.5)
        ax.set_yticks([0, 10])
        ax.set_yticklabels(["Very Long Unwrapped Category Label (n = 1,200)", "Short"], fontsize=6.5)
        ax.set_xticks([0, 4, 8, 9])
        [png_bad] = export(fig_bad, tmp_path / "bad", nat, ["png"])
        s_bad = score_figure(fig_bad, nat, png_path=png_bad, colors=["#d62728", "#2ca02c"])

    # 2. Clean high-craft figure using Figurista palette & clean layout
    inks = pick(2, "journal")
    with figure(nat, "double", 75, look="journal") as fig_good:
        ax = fig_good.add_subplot()
        x = np.linspace(0, 10, 60)
        ax.plot(x, 2 * x, lw=1.6, color=inks[0].fill)
        ax.plot(x, 1.2 * x + 2.0, lw=1.4, color=inks[1].fill)
        ax.set_xticks([0, 2, 4, 6, 8, 10])
        ax.set_yticks([0, 5, 10, 15, 20])
        ax.set_xlabel("Time (h)")
        ax.set_ylabel("Response (a.u.)")
        range_frame(ax, (0.0, 10.0), (0.0, 20.0))
        [png_good] = export(fig_good, tmp_path / "good", nat, ["png"])
        s_good = score_figure(fig_good, nat, png_path=png_good, colors=[i.fill for i in inks])

    assert s_bad.total < 7.5 and s_bad.verdict == "revise", s_bad
    assert s_good.total >= 9.0 and s_good.verdict == "ship", s_good
    assert s_good.total - s_bad.total >= 2.0
    txt = format_critic_score(s_good)
    assert "ship" in txt and len(txt.splitlines()) <= 6


def test_diagnose_script_pinpoints_exact_lines_crops_and_saves_tokens(tmp_path):
    from PIL import Image
    from figurista.diagnose import diagnose_script

    # Realistic 90+ line script with 2 specific planted bugs (curve crossing + ASCII leak)
    filler = "\n".join(f"# analysis context comment line {i}: cohort summary & model notes" for i in range(55))
    script = tmp_path / "buggy_fig.py"
    script.write_text(
        f"""from __future__ import annotations
from pathlib import Path
import numpy as np
from figurista.export import export
from figurista.palette import pick
from figurista.profiles import load_profile
from figurista.style import figure

{filler}

def main(out_dir: Path) -> None:
    prof = load_profile("nature")
    inks = pick(2, "journal")
    with figure(prof, "double", 75, look="journal") as fig:
        ax = fig.add_subplot()
        x = np.linspace(0, 10, 80)
        ax.plot(x, 2.0 * x, lw=1.8, color=inks[0].fill)
        ax.text(5.0, 10.0, "Planted Curve Overlap", ha="center", va="center", fontsize=6.5)
        ax.set_xlabel("Area (um2)")
        ax.set_ylabel("Signal")
        export(fig, out_dir / "after", prof, ["pdf", "png"])

if __name__ == "__main__":
    main(Path(__file__).resolve().parent)
""",
        encoding="utf-8",
    )

    crops = tmp_path / "crops"
    pkt = diagnose_script(script, journal="nature", width="double", crop_dir=crops)
    assert pkt.score < 9.0
    assert len(pkt.defects) >= 2

    # Pinpoints exact code line & narrow <= 5 line window for planted defects
    by_id = {d.id: d for d in pkt.defects}
    assert "layout.occlusion" in by_id and "text.ascii_leak" in by_id
    occ_d = by_id["layout.occlusion"]
    assert occ_d.line is not None and 70 <= occ_d.line <= 82
    assert 1 <= len(occ_d.code_window) <= 5
    assert "xytext=" in occ_d.suggested_fix or "find_free_pocket" in occ_d.suggested_fix or "(" in occ_d.suggested_fix

    # Defect crop PNG is much smaller (< 25% pixel area) than the full-page PNG AND workspace is NEVER mutated
    assert not (tmp_path / "after.png").exists(), "diagnose_script must never write into script directory"
    assert occ_d.crop_path is not None and Path(occ_d.crop_path).is_file()
    with Image.open(occ_d.crop_path) as crop_im:
        # Nature double-column 183x75 mm at 150 dpi is ~1080x443 px (~478k px)
        assert crop_im.width * crop_im.height < 0.25 * (1080 * 443), f"Expected tiny defect crop, got {crop_im.size}"

    # Token-saving proof: compact surgical packet is >= 70% smaller than full script + full image token baseline
    compact = pkt.to_compact_text()
    full_script_tokens = len(script.read_text(encoding="utf-8")) // 4
    full_png_tokens_est = 1600  # conservative 1024+ full-figure vision read cost
    baseline_tokens = full_script_tokens + full_png_tokens_est
    surgical_tokens = pkt.token_estimate + (250 if occ_d.crop_path else 0)
    assert surgical_tokens <= 0.30 * baseline_tokens, f"Expected >=70% savings: {surgical_tokens} vs {baseline_tokens}"
    assert "Planted Curve Overlap" in compact


def test_cli_score_and_diagnose_commands_on_real_showcase(tmp_path):
    cli = ROOT / "skills" / "figurista" / "scripts" / "figurista_cli.py"
    p_score = subprocess.run(
        [sys.executable, str(cli), "score", str(ROOT / "showcase" / "01-penguins" / "figure.py"), "--journal", "nature", "--width", "double", "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert p_score.returncode == 0, p_score.stderr
    data = json.loads(p_score.stdout)
    assert data["total"] >= 9.0 and data["verdict"] == "ship"

    p_diag = subprocess.run(
        [sys.executable, str(cli), "diagnose", str(ROOT / "showcase" / "01-penguins" / "figure.py"), "--journal", "nature", "--width", "double", "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert p_diag.returncode == 0, p_diag.stderr
    diag = json.loads(p_diag.stdout)
    assert diag["verdict"] == "ship" and diag["defects"] == []

    # Invalid file and invalid --width both return exit code 2 cleanly
    p_bad = subprocess.run(
        [sys.executable, str(cli), "score", str(tmp_path / "missing.py"), "--journal", "nature"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert p_bad.returncode == 2
    p_bad_w = subprocess.run(
        [sys.executable, str(cli), "score", str(ROOT / "showcase" / "01-penguins" / "figure.py"), "--journal", "nature", "--width", "bogus"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert p_bad_w.returncode == 2


def test_critic_blocks_warn_defects_bar_cvd_apsr_grays_and_diagnose_safety(tmp_path):
    import matplotlib.pyplot as plt
    from figurista.critic import score_figure
    from figurista.diagnose import diagnose_script

    nat = load_profile("nature")
    # 1. Single warn defect (curve occlusion) must NOT receive verdict='ship'
    with figure(nat, "double", 75, look="journal") as fig_occ:
        ax = fig_occ.add_subplot()
        x = np.linspace(0, 10, 60)
        ax.plot(x, 2 * x, lw=1.6, color="#5c0d43")
        ax.text(5.0, 10.0, "On curve", ha="center", va="center", fontsize=6.5)
        sc_occ = score_figure(fig_occ, nat)
        assert sc_occ.verdict != "ship" and sc_occ.total < 9.0, sc_occ

    # 2. Default ax.bar red vs green (zorder=1.0) must be caught as colour.cvd fail
    with figure(nat, "double", 75, look="journal") as fig_bar:
        ax = fig_bar.add_subplot()
        ax.bar([0, 1], [3.0, 5.0], color=["#d62728", "#2ca02c"])
        sc_bar = score_figure(fig_bar, nat)
        assert sc_bar.verdict == "revise" and any(d["id"] == "colour.cvd" for d in sc_bar.defects), sc_bar

    # 3. APSR near-identical grays must be caught as colour.grayscale (not colour.cvd)
    apsr = load_profile("apsr")
    with figure(apsr, "double", 75, look="monochrome") as fig_gr:
        ax = fig_gr.add_subplot()
        ax.bar([0, 1], [3.0, 5.0], color=["#707070", "#7a7a7a"])
        sc_gr = score_figure(fig_gr, apsr)
        assert sc_gr.verdict == "revise" and any(d["id"] == "colour.grayscale" for d in sc_gr.defects), sc_gr

    # 4. Script mentioning '--out' only in a comment must not crash argparse, nor leak plt figures on error
    sentinel = tmp_path / "keep.png"
    sentinel.write_bytes(b"SENTINEL")
    bad_script = tmp_path / "comment_out_crash.py"
    bad_script.write_text(
        "# Note: does not accept --out flag\nimport matplotlib.pyplot as plt\nplt.figure()\nraise ValueError('boom')\n",
        encoding="utf-8",
    )
    figs_before = set(plt.get_fignums())
    with pytest.raises(ValueError, match="boom"):
        diagnose_script(bad_script, journal="nature")
    assert set(plt.get_fignums()) == figs_before
    assert sentinel.read_bytes() == b"SENTINEL"
