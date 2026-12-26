"""Calibrated offline 8-axis visual quality critic for Figurista figures (zero LLM tokens)."""
from __future__ import annotations

import colorsys
import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from matplotlib import colors as mcolors
from matplotlib.collections import PathCollection
from matplotlib.figure import Figure
from matplotlib.text import Text
from PIL import Image

from figurista.palette import _STROKE_FALLBACKS, audit
from figurista.preflight import Finding, check_figure
from figurista.profiles import Profile
from figurista.style import Z_DATA

_AXIS_WEIGHTS: dict[str, float] = {
    "collision_clearance": 0.20,
    "occlusion_integrity": 0.15,
    "typography_craft": 0.15,
    "spatial_balance": 0.15,
    "axis_integrity": 0.10,
    "color_accessibility": 0.10,
    "profile_compliance": 0.10,
    "composition_alignment": 0.05,
}
_QUOTED_RE = re.compile(r"'([^']{1,60})'")


@dataclass(frozen=True)
class AxisScore:
    name: str
    weight: float
    score: float
    notes: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class CriticScore:
    total: float
    verdict: str  # "ship" | "polish" | "revise"
    axes: dict[str, AxisScore]
    defects: list[dict]
    ink_ratio: float | None
    findings: list[Finding]

    def to_dict(self) -> dict:
        return {
            "total": self.total,
            "verdict": self.verdict,
            "ink_ratio": self.ink_ratio,
            "axes": {
                k: {"score": round(v.score, 2), "weight": v.weight, "notes": list(v.notes)}
                for k, v in self.axes.items()
            },
            "defects": list(self.defects),
        }


def _extract_fig_hex_colors(fig: Figure, *, include_grays: bool = False) -> list[str]:
    """Collect distinct data-series colors (including default ax.bar patches and optional grayscale tones)."""
    stroke_to_fill = {v.lower(): k.lower() for k, v in _STROKE_FALLBACKS.items()}
    seen: list[str] = []
    seen_hues: list[float] = []
    seen_gray_v: list[float] = []

    def _add(c) -> None:
        if c is None or isinstance(c, str) and c in {"none", "None", ""}:
            return
        try:
            rgba = mcolors.to_rgba(c)
        except ValueError:
            return
        if rgba[3] < 0.35:
            return
        r, g, b = rgba[:3]
        hx = mcolors.to_hex((r, g, b)).lower()
        if hx in stroke_to_fill:
            hx = stroke_to_fill[hx]
            r, g, b = mcolors.to_rgba(hx)[:3]
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        chroma = max(r, g, b) - min(r, g, b)
        if chroma < 0.10 or s < 0.18:
            if not include_grays or v < 0.12 or v > 0.92:
                return
            if any(abs(v - gv) < 0.015 for gv in seen_gray_v):
                return
            if hx not in seen:
                seen.append(hx)
                seen_gray_v.append(v)
            return
        if v < 0.18 or (v > 0.88 and s < 0.35):
            return
        # Collapse same-hue fill+stroke shades (within 14 deg) belonging to the same visual series
        for sh in seen_hues:
            dh = abs(h - sh)
            if min(dh, 1.0 - dh) < (14.0 / 360.0):
                return
        if hx not in seen:
            seen.append(hx)
            seen_hues.append(h)

    for ax in fig.get_axes():
        if not ax.axison:
            continue
        # Primary data fills first (scatter points & bars/patches including default zorder=1.0), then plotted curves
        for col in ax.collections:
            if isinstance(col, PathCollection) and col.get_visible():
                fcs = col.get_facecolors()
                if len(fcs) == 1:
                    _add(fcs[0])
        for patch in ax.patches:
            if patch.get_visible() and patch.get_clip_on() and float(patch.get_zorder()) > 0.6:
                _add(patch.get_facecolor())
        for ln in ax.lines:
            if ln.get_visible() and float(ln.get_zorder()) >= Z_DATA - 1.0:
                _add(ln.get_color())
        if len(seen) >= 6:
            break
    return seen[:6]


def _measure_ink_ratio(png_path: Path | None) -> float | None:
    if png_path is None or not png_path.is_file():
        return None
    try:
        with Image.open(png_path) as im:
            rgb = np.asarray(im.convert("RGB"), dtype=np.int16)
    except Exception:
        return None
    if rgb.size == 0:
        return None
    bg = np.median(np.vstack([rgb[0, :], rgb[-1, :], rgb[:, 0], rgb[:, -1]]), axis=0)
    dist = np.abs(rgb - bg[None, None, :]).max(axis=-1)
    return round(float((dist > 14).mean()), 4)


def _locate_text_bbox_frac(fig: Figure, snippet: str) -> tuple[list[float] | None, object | None, object | None]:
    """Locate a visible Text artist matching snippet and return (fig_bbox_frac, artist, parent_ax)."""
    if not snippet:
        return (None, None, None)
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    fig_w, fig_h = fig.canvas.get_width_height()
    if fig_w <= 0 or fig_h <= 0:
        return (None, None, None)

    needle = snippet.strip()
    candidates: list[tuple[object, object | None]] = [(tx, None) for tx in fig.texts]
    if fig._suptitle is not None:
        candidates.append((fig._suptitle, None))
    for ax in fig.get_axes():
        all_axes = [ax] + list(getattr(ax, "child_axes", []))
        for sub_ax in all_axes:
            leg = sub_ax.get_legend()
            leg_texts = list(leg.get_texts()) if leg is not None else []
            for tx in (
                list(sub_ax.texts)
                + list(sub_ax.get_xticklabels())
                + list(sub_ax.get_yticklabels())
                + leg_texts
                + [sub_ax.title, sub_ax.xaxis.label, sub_ax.yaxis.label]
            ):
                candidates.append((tx, sub_ax))

    for tx, parent_ax in candidates:
        if not tx.get_visible():
            continue
        raw = tx.get_text().strip()
        if not raw:
            continue
        if needle == raw or needle in raw or raw.startswith(needle):
            try:
                bb = Text.get_window_extent(tx, rend) if isinstance(tx, Text) else tx.get_window_extent(rend)
            except Exception:
                continue
            return (
                [
                    round(float(max(0.0, bb.x0 / fig_w)), 4),
                    round(float(max(0.0, bb.y0 / fig_h)), 4),
                    round(float(min(1.0, bb.x1 / fig_w)), 4),
                    round(float(min(1.0, bb.y1 / fig_h)), 4),
                ],
                tx,
                parent_ax,
            )
    return (None, None, None)


def _count_items(f: Finding) -> int:
    if isinstance(f.measured, list):
        return max(len(f.measured), 1)
    return 1


def score_figure(
    fig: Figure,
    profile: Profile,
    *,
    png_path: Path | None = None,
    colors: list[str] | None = None,
    findings: list[Finding] | None = None,
    width: str | None = None,
) -> CriticScore:
    """Compute a calibrated 0.0-10.0 offline High-IF visual quality score across 8 axes."""
    f_list = list(findings) if findings is not None else check_figure(fig, profile)
    fmap = {f.id: f for f in f_list}
    ink_ratio = _measure_ink_ratio(png_path)

    scores: dict[str, float] = {k: 10.0 for k in _AXIS_WEIGHTS}
    notes: dict[str, list[str]] = {k: [] for k in _AXIS_WEIGHTS}

    def _deduct(axis: str, amount: float, note: str) -> None:
        scores[axis] = max(0.0, scores[axis] - amount)
        notes[axis].append(note)

    # 1. Collision clearance
    fc = fmap.get("layout.collision")
    if fc and fc.level in {"fail", "warn"}:
        _deduct("collision_clearance", 4.0 * _count_items(fc), fc.message)
    fbp = fmap.get("layout.box_pad")
    if fbp and fbp.level in {"fail", "warn"}:
        _deduct("collision_clearance", 2.0 * _count_items(fbp), fbp.message)

    # 2. Occlusion integrity
    fo = fmap.get("layout.occlusion")
    if fo and fo.level in {"fail", "warn"}:
        _deduct("occlusion_integrity", 4.5 * _count_items(fo), fo.message)

    # 3. Typography craft
    fa = fmap.get("text.ascii_leak")
    if fa and fa.level in {"fail", "warn"}:
        _deduct("typography_craft", 3.5 * _count_items(fa), fa.message)
    for tid in ("figure.text_min", "figure.text_max"):
        ft = fmap.get(tid)
        if ft and ft.level in {"fail", "warn"}:
            _deduct("typography_craft", 4.0 if ft.level == "fail" else 2.0, ft.message)
    flb = fmap.get("layout.label_bloat")
    if flb and flb.level in {"fail", "warn"}:
        _deduct("typography_craft", 3.0 * _count_items(flb), flb.message)

    # 4. Spatial balance
    fg = fmap.get("layout.geometry")
    if fg and fg.level in {"fail", "warn"}:
        _deduct("spatial_balance", 5.0 if fg.level == "fail" else 2.5, fg.message)
    fgb = fmap.get("layout.gutter_balance")
    if fgb and fgb.level in {"fail", "warn"}:
        _deduct("spatial_balance", 3.0 * _count_items(fgb), fgb.message)
    fds = fmap.get("layout.dead_space")
    if fds and fds.level in {"fail", "warn"}:
        _deduct("spatial_balance", 4.0 if fds.level == "fail" else 2.5, fds.message)
    if ink_ratio is not None and (ink_ratio < 0.015 or ink_ratio > 0.88):
        _deduct("spatial_balance", 1.5, f"Extreme ink ratio ({ink_ratio:.2%})")

    # 5. Axis integrity
    fdt = fmap.get("layout.detached_ticks")
    if fdt and fdt.level in {"fail", "warn"}:
        _deduct("axis_integrity", 4.0 * _count_items(fdt), fdt.message)
    fai = fmap.get("layout.axis_integrity")
    if fai and fai.level in {"fail", "warn"}:
        _deduct("axis_integrity", 3.0 * _count_items(fai), fai.message)

    # 6. Color accessibility (Machado 2009 CVD + BT.709 grayscale)
    pal = list(colors) if colors else _extract_fig_hex_colors(fig, include_grays=profile.grayscale_required)
    cvd_fail_msg: str | None = None
    gray_fail_msg: str | None = None
    if len(pal) >= 2:
        pa = audit(pal)
        if not profile.grayscale_required:
            if pa.min_delta_e < 5.0:
                cvd_fail_msg = f"Severe CVD clash (min ΔE2000 = {pa.min_delta_e:.1f} < 10)"
                _deduct("color_accessibility", 7.0, cvd_fail_msg)
            elif pa.min_delta_e < 10.0:
                cvd_fail_msg = f"Below CVD floor (min ΔE2000 = {pa.min_delta_e:.1f} < 10)"
                _deduct("color_accessibility", 4.0, cvd_fail_msg)
            elif pa.min_delta_e < 14.0:
                _deduct("color_accessibility", 1.0, f"Moderate CVD separation (min ΔE2000 = {pa.min_delta_e:.1f})")
        if profile.grayscale_required and pa.min_delta_l < 15.0:
            gray_fail_msg = f"Below grayscale floor (min ΔL* = {pa.min_delta_l:.1f} < 15)"
            _deduct("color_accessibility", 5.0, gray_fail_msg)

    # 7. Profile compliance (forbids, layout engine, and physical slot width/height when requested)
    ff = fmap.get("figure.forbids")
    if ff and ff.level in {"fail", "warn"}:
        _deduct("profile_compliance", 5.0 * _count_items(ff), ff.message)
    fe = fmap.get("layout.engine")
    if fe and fe.level in {"fail", "warn"}:
        _deduct("profile_compliance", 5.0 if fe.level == "fail" else 2.0, fe.message)

    dim_defects: list[dict] = []
    fig_w_mm = float(fig.get_figwidth()) * 25.4
    fig_h_mm = float(fig.get_figheight()) * 25.4
    if width and width in profile.widths_mm:
        target_w = float(profile.widths_mm[width])
        if abs(fig_w_mm - target_w) > 3.0:
            msg = f"Figure width {fig_w_mm:.1f} mm does not match {profile.name} '{width}' ({target_w:.1f} mm)"
            _deduct("profile_compliance", 5.0, msg)
            dim_defects.append({"id": "figure.width", "severity": "fail", "axis": "profile_compliance", "message": msg, "snippet": "", "bbox_frac": None, "tagged_src": None})
    if profile.max_height_mm is not None and fig_h_mm > float(profile.max_height_mm) + 3.0:
        msg = f"Figure height {fig_h_mm:.1f} mm exceeds {profile.name} max {profile.max_height_mm:.1f} mm"
        _deduct("profile_compliance", 4.0, msg)
        dim_defects.append({"id": "figure.height", "severity": "fail", "axis": "profile_compliance", "message": msg, "snippet": "", "bbox_frac": None, "tagged_src": None})

    # 8. Composition alignment
    fal = fmap.get("layout.alignment")
    if fal and fal.level in {"fail", "warn"}:
        _deduct("composition_alignment", 4.0 if fal.level == "fail" else 2.5, fal.message)

    axes_out = {
        k: AxisScore(name=k, weight=w, score=round(scores[k], 2), notes=notes[k])
        for k, w in _AXIS_WEIGHTS.items()
    }
    raw_total = round(sum(a.weight * a.score for a in axes_out.values()), 2)

    # Collect actionable defects with normalized figure bboxes for surgical diagnosis
    defects: list[dict] = []
    axis_map = {
        "layout.collision": "collision_clearance",
        "layout.box_pad": "collision_clearance",
        "layout.occlusion": "occlusion_integrity",
        "text.ascii_leak": "typography_craft",
        "figure.text_min": "typography_craft",
        "figure.text_max": "typography_craft",
        "layout.label_bloat": "typography_craft",
        "layout.geometry": "spatial_balance",
        "layout.gutter_balance": "spatial_balance",
        "layout.dead_space": "spatial_balance",
        "layout.detached_ticks": "axis_integrity",
        "layout.axis_integrity": "axis_integrity",
        "figure.forbids": "profile_compliance",
        "layout.engine": "profile_compliance",
        "layout.alignment": "composition_alignment",
    }
    for f in f_list:
        if f.level not in {"fail", "warn"}:
            continue
        m_quoted = _QUOTED_RE.search(f.message)
        snippet = m_quoted.group(1) if m_quoted else ""
        bbox_frac, tx_art, _ = _locate_text_bbox_frac(fig, snippet)
        tagged_src = getattr(tx_art, "_figurista_src", None) if tx_art is not None else None
        defects.append(
            {
                "id": f.id,
                "severity": f.level,
                "axis": axis_map.get(f.id, "spatial_balance"),
                "message": f.message,
                "snippet": snippet,
                "bbox_frac": bbox_frac,
                "tagged_src": list(tagged_src) if tagged_src else None,
            }
        )

    if cvd_fail_msg is not None:
        defects.append(
            {
                "id": "colour.cvd",
                "severity": "fail",
                "axis": "color_accessibility",
                "message": cvd_fail_msg,
                "snippet": "",
                "bbox_frac": None,
                "tagged_src": None,
            }
        )
    if gray_fail_msg is not None:
        defects.append(
            {
                "id": "colour.grayscale",
                "severity": "fail",
                "axis": "color_accessibility",
                "message": gray_fail_msg,
                "snippet": "",
                "bbox_frac": None,
                "tagged_src": None,
            }
        )
    defects.extend(dim_defects)

    n_fails = sum(1 for d in defects if d["severity"] == "fail")
    has_fail = n_fails > 0
    if has_fail:
        total = min(raw_total, round(max(0.0, 7.35 - 0.55 * (n_fails - 1)), 2))
        verdict = "revise"
    elif defects:
        total = min(raw_total, 8.85)
        verdict = "polish"
    else:
        total = raw_total
        verdict = "ship" if total >= 9.0 else "polish"

    return CriticScore(
        total=total,
        verdict=verdict,
        axes=axes_out,
        defects=defects,
        ink_ratio=ink_ratio,
        findings=f_list,
    )


def format_critic_score(score: CriticScore) -> str:
    """Emit a compact, token-efficient summary (<= 3 lines for clean 'ship' figures)."""
    axis_str = " | ".join(f"{k.split('_')[0][:4]}={v.score:.1f}" for k, v in score.axes.items())
    lines = [
        f"Figurista critic: {score.total:.2f}/10 ({score.verdict}) | defects={len(score.defects)}",
        f"  Axes: {axis_str}",
    ]
    for d in score.defects[:6]:
        lines.append(f"  [{d['severity'].upper():4s}] {d['id']}: {d['message']}")
    return "\n".join(lines)
