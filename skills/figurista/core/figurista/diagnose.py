"""Surgical defect diagnostics, AST/provenance line pinpointing, and cropped ROI tiles for token-saving revisions."""
from __future__ import annotations

import ast
import re
import runpy
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from matplotlib.figure import Figure
from PIL import Image

from figurista import export as _export_mod
from figurista.critic import CriticScore, _locate_text_bbox_frac, score_figure
from figurista.profiles import Profile, load_profile
from figurista.spatial import find_free_pocket
from figurista.typography import measure_text_px, smart_typo

_CALL_HINTS: dict[str, tuple[str, ...]] = {
    "layout.occlusion": ("text", "annotate", "callout_label", "halo_text", "place_callouts"),
    "layout.collision": ("text", "annotate", "sig_bracket", "editorial_header", "direct_labels", "set_yticklabels"),
    "text.ascii_leak": ("set_xlabel", "set_ylabel", "set_title", "text", "annotate", "editorial_header", "source_footer"),
    "layout.label_bloat": ("set_yticklabels", "set_yticks"),
    "layout.gutter_balance": ("colorbar", "add_axes"),
    "layout.axis_integrity": ("range_frame", "set_xticks", "set_yticks"),
    "layout.box_pad": ("flow_box", "FancyBboxPatch"),
    "figure.forbids": ("editorial_header", "grid", "suptitle"),
    "figure.text_min": ("text", "annotate", "set_xlabel", "set_ylabel", "tick_params"),
}


@dataclass(frozen=True)
class SurgicalDefect:
    id: str
    severity: str
    axis: str
    message: str
    line: int | None
    code_window: list[str]
    suggested_fix: str
    crop_path: str | None = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "severity": self.severity,
            "axis": self.axis,
            "message": self.message,
            "line": self.line,
            "code_window": list(self.code_window),
            "suggested_fix": self.suggested_fix,
            "crop_path": self.crop_path,
        }


@dataclass(frozen=True)
class DiagnosisPacket:
    script: str
    journal: str
    score: float
    verdict: str
    defects: list[SurgicalDefect]
    token_estimate: int
    critic_score: CriticScore | None = field(default=None, repr=False)

    def to_dict(self) -> dict:
        return {
            "script": self.script,
            "journal": self.journal,
            "score": self.score,
            "verdict": self.verdict,
            "token_estimate": self.token_estimate,
            "defects": [d.to_dict() for d in self.defects],
        }

    def to_compact_text(self) -> str:
        if not self.defects:
            return f"Figurista diagnose: {self.score:.2f}/10 ({self.verdict}) | 0 defects in {Path(self.script).name} — ship cleanly."
        lines = [f"Figurista diagnose: {self.score:.2f}/10 ({self.verdict}) | {len(self.defects)} surgical fix(es) in {Path(self.script).name}"]
        for idx, d in enumerate(self.defects, 1):
            loc = f":{d.line}" if d.line is not None else ""
            lines.append(f"{idx}. [{d.severity.upper()}] {d.id} ({Path(self.script).name}{loc}) — {d.message}")
            for cw in d.code_window:
                lines.append(f"     {cw}")
            lines.append(f"   FIX: {d.suggested_fix}")
            if d.crop_path:
                lines.append(f"   CROP: {d.crop_path}")
        return "\n".join(lines)


def locate_artist_source(
    script_path: Path | None,
    defect_id: str,
    snippet: str = "",
    tagged_src: list | tuple | None = None,
) -> tuple[int | None, list[str]]:
    """Locate exact source line and <= 5-line code window via provenance tag or Python AST."""
    if script_path is None or not script_path.is_file():
        return (None, [])
    src_text = script_path.read_text(encoding="utf-8", errors="ignore")
    src_lines = src_text.splitlines()
    if not src_lines:
        return (None, [])

    def _window(lineno: int) -> tuple[int, list[str]]:
        lo = max(1, lineno - 1)
        hi = min(len(src_lines), lineno + 2)
        return (lineno, [f"L{n}: {src_lines[n - 1]}" for n in range(lo, hi + 1)])

    # 1. Exact runtime provenance tag if it came from this script
    if tagged_src and len(tagged_src) == 2:
        try:
            t_path, t_line = Path(str(tagged_src[0])).resolve(), int(tagged_src[1])
            if t_path == script_path.resolve() and 1 <= t_line <= len(src_lines):
                return _window(t_line)
        except Exception:
            pass

    # 2. AST search matching literal snippet first, then hint call names
    needle = snippet.strip()
    hints = _CALL_HINTS.get(defect_id, ())
    try:
        tree = ast.parse(src_text)
    except SyntaxError:
        tree = None

    if tree is not None:
        if needle:
            # First pass: exact literal match inside string constants / f-strings
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, str) and needle in node.value:
                    if hasattr(node, "lineno"):
                        return _window(int(node.lineno))
            # Second pass: token match on plain source lines
            token = needle.split()[0] if needle.split() else needle
            if len(token) >= 3:
                for i, ln in enumerate(src_lines, 1):
                    if needle in ln:
                        return _window(i)
        if hints:
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    fn_name = ""
                    if isinstance(node.func, ast.Attribute):
                        fn_name = node.func.attr
                    elif isinstance(node.func, ast.Name):
                        fn_name = node.func.id
                    if fn_name in hints and hasattr(node, "lineno"):
                        return _window(int(node.lineno))

    # 3. Last-resort direct substring scan
    if needle:
        for i, ln in enumerate(src_lines, 1):
            if needle in ln:
                return _window(i)
    return (None, [])


def _compute_suggested_fix(fig: Figure, defect: dict) -> str:
    did = defect["id"]
    snippet = defect.get("snippet", "")
    if did == "layout.occlusion":
        _, tx, parent_ax = _locate_text_bbox_frac(fig, snippet)
        if tx is not None and parent_ax is not None:
            try:
                pos = tx.get_position()
                pt = float(tx.get_fontsize() or 6.5)
                w_px, h_px = measure_text_px(parent_ax, tx.get_text(), pt)
                nx, ny = find_free_pocket(parent_ax, w_px, h_px, anchor_data=(float(pos[0]), float(pos[1])))
                return f"Move label cleanly to xytext=({nx:.2f}, {ny:.2f}) or replace with figurista.spatial.smart_annotate(...)."
            except Exception:
                pass
        return "Move label off primary curve/scatter using figurista.spatial.smart_annotate(...) or find_free_pocket(...)."
    if did == "text.ascii_leak":
        fixed = smart_typo(snippet) if snippet else "smart_typo(...)"
        return f"Wrap label with figurista.typography.smart_typo(...) -> '{fixed}'."
    if did == "layout.label_bloat":
        return "Wrap long y-labels into 2 lines with figurista.craft.set_wrapped_yticks(ax, ys, labels, secondary_muted=True)."
    if did == "layout.gutter_balance":
        return "Attach flush height-matched colorbar via figurista.craft.attach_colorbar(ax, im)."
    if did == "layout.collision":
        return "Expand top clearance via figurista.spatial.auto_headroom(ax, brackets=1, top_note=True) or separate labels via find_free_pocket(...)."
    if did == "layout.axis_integrity":
        return "Use uniform numeric x-ticks and keep all plotted data strictly inside range_frame(...) bounds."
    if did == "layout.box_pad":
        return "Increase flow_box width/height or reduce inner text size so padding stays >= 1.5 pt."
    if did == "colour.cvd":
        return "Switch palette to figurista.palette.pick(k, 'journal') (CVD ΔE2000 >= 20.6)."
    if did == "figure.forbids":
        return "Remove journal-forbidden element (e.g., gridlines on nature, editorial_header on science)."
    return f"Resolve {did}: {defect.get('message', '')}"


def _save_defect_crop(png_path: Path | None, bbox_frac: list[float] | None, out_path: Path) -> str | None:
    if png_path is None or not png_path.is_file() or not bbox_frac or len(bbox_frac) != 4:
        return None
    try:
        with Image.open(png_path) as im:
            W, H = im.size
            x0, y0, x1, y1 = bbox_frac
            # Matplotlib y0=bottom -> Pillow y0=top
            left = int(x0 * W)
            right = int(x1 * W)
            top = int((1.0 - y1) * H)
            bottom = int((1.0 - y0) * H)

            # Enforce crisp compact crop (< 22% full area, max 280x200 px) centered on defect
            cx, cy = (left + right) // 2, (top + bottom) // 2
            max_area = int(0.20 * W * H)
            cw = min(max(right - left + 72, 140), 280, W)
            ch = min(max(bottom - top + 64, 100), 200, H)
            if cw * ch > max_area and max_area > 400:
                scale = (max_area / float(cw * ch)) ** 0.5
                cw = max(64, int(cw * scale))
                ch = max(48, int(ch * scale))
            c_left = max(0, min(W - cw, cx - cw // 2))
            c_top = max(0, min(H - ch, cy - ch // 2))
            crop = im.crop((c_left, c_top, min(W, c_left + cw), min(H, c_top + ch)))
            out_path.parent.mkdir(parents=True, exist_ok=True)
            crop.save(out_path, format="PNG")
            return str(out_path)
    except Exception:
        return None


def diagnose_figure(
    fig: Figure,
    profile: Profile,
    *,
    script_path: Path | None = None,
    png_path: Path | None = None,
    crop_dir: Path | None = None,
    colors: list[str] | None = None,
    critic_score: CriticScore | None = None,
) -> DiagnosisPacket:
    """Produce a compact surgical defect packet with exact code windows, fixes, and optional defect crops."""
    cs = critic_score if critic_score is not None else score_figure(fig, profile, png_path=png_path, colors=colors)
    surgical: list[SurgicalDefect] = []

    for idx, d in enumerate(cs.defects, 1):
        lineno, win = locate_artist_source(script_path, d["id"], d.get("snippet", ""), d.get("tagged_src"))
        fix = _compute_suggested_fix(fig, d)
        crop_p = None
        if crop_dir is not None and d.get("bbox_frac") is not None and png_path is not None:
            safe_id = re.sub(r"[^a-zA-Z0-9_]+", "_", d["id"])
            crop_p = _save_defect_crop(png_path, d["bbox_frac"], Path(crop_dir) / f"defect_{idx:02d}_{safe_id}.png")
        surgical.append(
            SurgicalDefect(
                id=d["id"],
                severity=d["severity"],
                axis=d["axis"],
                message=d["message"],
                line=lineno,
                code_window=win,
                suggested_fix=fix,
                crop_path=crop_p,
            )
        )

    pkt = DiagnosisPacket(
        script=str(script_path) if script_path else "<in-memory>",
        journal=profile.name,
        score=cs.total,
        verdict=cs.verdict,
        defects=surgical,
        token_estimate=0,
    )
    tok = max(1, len(pkt.to_compact_text()) // 4)
    return DiagnosisPacket(
        script=pkt.script,
        journal=pkt.journal,
        score=pkt.score,
        verdict=pkt.verdict,
        defects=pkt.defects,
        token_estimate=tok,
        critic_score=cs,
    )


def diagnose_script(
    script_path: Path,
    *,
    journal: str = "neutral",
    width: str = "double",
    crop_dir: Path | None = None,
    colors: list[str] | None = None,
) -> DiagnosisPacket:
    """Execute a Figurista Python figure script cleanly into a temp dir, intercept live Figure, and return DiagnosisPacket."""
    script_path = Path(script_path).resolve()
    if not script_path.is_file():
        raise FileNotFoundError(f"Figure script not found: {script_path}")
    profile = load_profile(journal)

    captured: dict[str, object] = {}
    orig_export = _export_mod.export
    orig_argv = list(sys.argv)

    with tempfile.TemporaryDirectory(prefix="figurista_diag_") as tmp_s:
        tmp_dir = Path(tmp_s)

        def _intercept_export(fig, stem, prof, formats, *args, **kwargs):
            # Redirect output into tmp_dir ONLY if caller passed --out; otherwise still guarantee PNG for crops
            out_paths = orig_export(fig, stem, prof, formats, *args, **kwargs)
            png_hit = next((p for p in out_paths if p.suffix.lower() == ".png"), None)
            if png_hit is None:
                png_hit = tmp_dir / "diag_render.png"
                fig.savefig(png_hit, format="png", dpi=150, facecolor=fig.get_facecolor())
            cs = score_figure(fig, profile, png_path=png_hit, colors=colors)
            pkt = diagnose_figure(
                fig,
                profile,
                script_path=script_path,
                png_path=png_hit,
                crop_dir=crop_dir,
                colors=colors,
                critic_score=cs,
            )
            captured["score"] = cs
            captured["packet"] = pkt
            return out_paths

        _export_mod.export = _intercept_export
        # Respect scripts supporting `--out <dir>` so real showcase outputs are never overwritten
        src_txt = script_path.read_text(encoding="utf-8", errors="ignore")
        if "--out" in src_txt:
            sys.argv = [str(script_path), "--out", str(tmp_dir)]
        else:
            sys.argv = [str(script_path)]
        try:
            runpy.run_path(str(script_path), run_name="__main__")
        finally:
            _export_mod.export = orig_export
            sys.argv = orig_argv

    if "packet" not in captured:
        raise RuntimeError(f"Script '{script_path.name}' did not call figurista.export.export().")
    return captured["packet"]  # type: ignore[return-value]
