from __future__ import annotations

import json
import math
import re
import warnings
from dataclasses import dataclass
from pathlib import Path

import lxml.etree
import numpy as np
from matplotlib import colors as mcolors
from matplotlib.collections import PathCollection
from matplotlib.figure import Figure
from matplotlib.patches import FancyBboxPatch
from matplotlib.text import Text
from PIL import Image
from pypdf import PdfReader
from pypdf.generic import ContentStream

from figurista.palette import audit
from figurista.profiles import Profile, list_profiles, load_profile

PT_TO_MM = 25.4 / 72.0
WIDTH_TOL_MM = 0.5
_NUM_RE = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
_SVG_UNITS_MM = {
    "mm": 1.0,
    "cm": 10.0,
    "in": 25.4,
    "pt": 25.4 / 72.0,
    "pc": 25.4 / 6.0,
    "px": 25.4 / 96.0,
    "": 25.4 / 96.0,
}
_EXT_ALIASES = {"tif": "tiff", "jpeg": "jpg"}
_ASCII_LEAK_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"(?:\b\d+(?:\.\d+)?\s*um2?\b|\(um2?\))"), "Use µm / µm² instead of ASCII um/um2"),
    (re.compile(r"(?:-log10\(|\blog10\b)", re.IGNORECASE), r"Use Matplotlib mathtext $-\mathrm{log}_{10}$ instead of ASCII log10"),
    (re.compile(r"->"), "Use Unicode arrow → instead of ->"),
    (re.compile(r"\b\d+\s+x\s+\d+\b"), "Use multiplication sign × instead of ASCII x"),
]


@dataclass(frozen=True)
class Finding:
    id: str
    level: str  # "fail" | "warn" | "ok" | "no-rule"
    measured: object
    required: object
    message: str


@dataclass(frozen=True)
class Report:
    findings: list[Finding]
    passed: bool


def format_report(report: Report, file_path: Path | str, journal: str, width: str) -> str:
    """Format a preflight Report into the standard human- and test-readable summary."""
    status = "PASS" if report.passed else "FAIL"
    lines = [f"Figurista preflight: {status} | file={file_path} | journal={journal} | width={width}"]
    for f in report.findings:
        lines.append(f"  [{f.level.upper():7s}] {f.id}: {f.message} (measured={f.measured}, required={f.required})")
    return "\n".join(lines)


def _normalize_font(name: str) -> str:
    first = name.lstrip("/").split(",")[0].strip().strip("'\"")
    clean = re.sub(r"^[A-Z]{6}\+", "", first)
    base = re.sub(r"\s+", "", clean.split("-")[0]).lower()
    aliases = {
        "arialmt": "arial",
        "arial": "arial",
        "helveticaneue": "helvetica",
        "helvetica": "helvetica",
        "timesnewromanpsmt": "times new roman",
        "timesnewromanps": "times new roman",
        "timesnewroman": "times new roman",
        "times": "times",
        "myriadpro": "myriad pro",
        "myriad": "myriad",
        "liberationsans": "liberation sans",
        "dejavusans": "dejavu sans",
        "symbol": "symbol",
        "arimo": "arimo",
    }
    return aliases.get(base, base)


def _font_allowed(font_name: str, allowed: list[str]) -> bool:
    norm = _normalize_font(font_name)
    allowed_norm = {_normalize_font(a) for a in allowed}
    return norm in allowed_norm or any(a in norm for a in allowed_norm)


def _is_panel_letter(text: str, size_pt: float, is_bold: bool, profile: Profile) -> bool:
    pl = profile.panel_label
    if pl is None:
        return False
    s = text.strip()
    if len(s) != 1 or not s.isalpha():
        return False
    if pl.case == "lower" and not s.islower():
        return False
    if pl.case == "upper" and not s.isupper():
        return False
    if pl.weight == "bold" and not is_bold:
        return False
    return abs(size_pt - pl.pt) <= 0.4


def _classify_text_runs(text_runs: list[tuple[str, float, bool]], profile: Profile) -> tuple[list[float], list[float]]:
    text_sizes: list[float] = []
    non_panel_sizes: list[float] = []
    for s, pt, is_bold in text_runs:
        text_sizes.append(pt)
        if not _is_panel_letter(s, pt, is_bold, profile):
            non_panel_sizes.append(pt)
    return text_sizes, non_panel_sizes


def _collect_pdf_fonts(resources, seen: set | None = None) -> list[tuple[str, str]]:
    if seen is None:
        seen = set()
    fonts: list[tuple[str, str]] = []
    if resources is None:
        return fonts
    ref = getattr(resources, "indirect_reference", None)
    res_id = (ref.idnum, ref.generation) if ref is not None else id(resources)
    if res_id in seen:
        return fonts
    seen.add(res_id)

    font_dict = resources.get("/Font")
    if font_dict:
        for obj in font_dict.values():
            f = obj.get_object()
            subtype = str(f.get("/Subtype", ""))
            basefont = str(f.get("/BaseFont", ""))
            fonts.append((subtype, basefont))

    xobjs = resources.get("/XObject")
    if xobjs:
        for obj in xobjs.values():
            x = obj.get_object()
            if str(x.get("/Subtype", "")) == "/Form" and "/Resources" in x:
                fonts.extend(_collect_pdf_fonts(x["/Resources"].get_object(), seen))
    return fonts


def _mat_mul(m1: tuple[float, ...], m2: tuple[float, ...]) -> tuple[float, ...]:
    a1, b1, c1, d1, e1, f1 = m1
    a2, b2, c2, d2, e2, f2 = m2
    return (
        a1 * a2 + b1 * c2,
        a1 * b2 + b1 * d2,
        c1 * a2 + d1 * c2,
        c1 * b2 + d1 * d2,
        e1 * a2 + f1 * c2 + e2,
        e1 * b2 + f1 * d2 + f2,
    )


def _measure_pdf_strokes(
    content_stream,
    reader: PdfReader,
    resources,
    init_ctm: tuple[float, ...] = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0),
    seen: set | None = None,
    init_lw: float = 1.0,
) -> list[float]:
    if seen is None:
        seen = set()
    strokes: list[float] = []
    ctm_stack: list[tuple[tuple[float, ...], float]] = []
    ctm = init_ctm
    lw = init_lw
    xobjs = resources.get("/XObject") if resources else None
    try:
        cs = ContentStream(content_stream, reader)
    except Exception as exc:
        warnings.warn(f"Could not parse PDF content stream for stroke inspection: {exc}", UserWarning, stacklevel=2)
        return strokes

    for operands, op_bytes in cs.operations:
        op = op_bytes.decode("latin1") if isinstance(op_bytes, bytes) else str(op_bytes)
        if op == "q":
            ctm_stack.append((ctm, lw))
        elif op == "Q" and ctm_stack:
            ctm, lw = ctm_stack.pop()
        elif op == "cm" and len(operands) == 6:
            m = tuple(float(x) for x in operands)
            ctm = _mat_mul(m, ctm)
        elif op == "w" and len(operands) == 1:
            lw = float(operands[0])
        elif op in {"S", "s", "B", "b", "B*", "b*"}:
            scale = 0.5 * (math.hypot(ctm[0], ctm[1]) + math.hypot(ctm[2], ctm[3]))
            strokes.append(abs(lw * scale))
        elif op == "Do" and operands and xobjs:
            name = str(operands[0])
            if name in xobjs:
                xo = xobjs[name].get_object()
                if str(xo.get("/Subtype", "")) == "/Form":
                    xo_id = getattr(xo, "indirect_reference", None)
                    key = ("ref", xo_id.idnum, xo_id.generation) if xo_id is not None else ("id", id(xo))
                    if key in seen:
                        continue
                    seen.add(key)
                    mat = tuple(float(v) for v in xo.get("/Matrix", [1, 0, 0, 1, 0, 0]))
                    sub_ctm = _mat_mul(mat, ctm)
                    sub_res = xo.get("/Resources", resources)
                    if hasattr(sub_res, "get_object"):
                        sub_res = sub_res.get_object()
                    strokes.extend(_measure_pdf_strokes(xo, reader, sub_res, sub_ctm, seen, init_lw=lw))
                    seen.discard(key)
    return strokes


def _inspect_pdf_raw(path: Path) -> dict:
    reader = PdfReader(str(path))
    if not reader.pages:
        return {
            "kind": "vector",
            "width_mm": None,
            "height_mm": None,
            "has_type3": False,
            "font_families": [],
            "editable_text": False,
            "text_runs": [],
            "min_line_pt": None,
            "dpi": None,
            "size_px": None,
        }
    page = reader.pages[0]
    box = page.cropbox or page.mediabox
    width_mm = float(box.width) * PT_TO_MM
    height_mm = float(box.height) * PT_TO_MM

    res = page.get("/Resources")
    fonts = _collect_pdf_fonts(res)
    has_type3 = any(sub == "/Type3" for sub, _ in fonts)
    font_families = [_normalize_font(bf) for _, bf in fonts if bf]

    contents = page.get_contents()
    strokes = _measure_pdf_strokes(contents, reader, res) if contents is not None else []

    text_runs: list[tuple[str, float, bool]] = []

    def visitor(text, cm, tm, font_dict, font_size):
        s = text.strip()
        if not s:
            return
        a1, b1, c1, d1 = float(cm[0]), float(cm[1]), float(cm[2]), float(cm[3])
        a2, b2, c2, d2 = float(tm[0]), float(tm[1]), float(tm[2]), float(tm[3])
        yx = c2 * a1 + d2 * c1
        yy = c2 * b1 + d2 * d1
        scale = math.hypot(yx, yy)
        pt = scale * abs(float(font_size)) if font_size else scale
        if pt <= 0:
            return
        basefont = str(font_dict.get("/BaseFont", "")) if font_dict else ""
        is_bold = "bold" in basefont.lower()
        text_runs.append((s, pt, is_bold))

    page.extract_text(visitor_text=visitor)
    return {
        "kind": "vector",
        "width_mm": width_mm,
        "height_mm": height_mm,
        "has_type3": has_type3,
        "font_families": font_families,
        "editable_text": bool(text_runs),
        "text_runs": text_runs,
        "min_line_pt": min(strokes) if strokes else None,
        "dpi": None,
        "size_px": None,
    }


def _parse_len_mm(raw: str | None) -> float | None:
    if not raw:
        return None
    m = re.match(rf"^\s*({_NUM_RE})\s*([a-zA-Z%]*)\s*$", raw)
    if not m:
        return None
    val = float(m.group(1))
    unit = m.group(2).lower()
    if unit not in _SVG_UNITS_MM:
        return None
    return val * _SVG_UNITS_MM[unit]


def _parse_len_pt(
    raw: str | None,
    user_scale: float = 1.0,
    has_viewbox: bool = False,
    local_scale: float = 1.0,
) -> float | None:
    if not raw:
        return None
    m = re.match(rf"^\s*({_NUM_RE})\s*([a-zA-Z]*)\s*$", raw)
    if not m:
        return None
    val = float(m.group(1))
    unit = m.group(2).lower()
    if unit == "pt":
        return val * local_scale
    if unit == "":
        return val * user_scale
    if unit == "px":
        return val * (user_scale if has_viewbox else 0.75 * local_scale)
    if unit in _SVG_UNITS_MM:
        return val * _SVG_UNITS_MM[unit] / PT_TO_MM * local_scale
    return None


def _svg_transform_scale(attr: str | None) -> float:
    if not attr:
        return 1.0
    scale = 1.0
    for m in re.finditer(r"(scale|matrix)\(([^)]+)\)", attr):
        kind = m.group(1)
        nums = [float(x) for x in re.split(r"[\s,]+", m.group(2).strip()) if x]
        if kind == "scale" and nums:
            sx = abs(nums[0])
            sy = abs(nums[1]) if len(nums) > 1 else sx
            scale *= 0.5 * (sx + sy)
        elif kind == "matrix" and len(nums) >= 4:
            scale *= 0.5 * (math.hypot(nums[0], nums[1]) + math.hypot(nums[2], nums[3]))
    return scale


def _parse_style_dict(style_str: str | None) -> dict[str, str]:
    out: dict[str, str] = {}
    if not style_str:
        return out
    for part in style_str.split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            out[k.strip().lower()] = v.strip()
    return out


def _inspect_svg_raw(path: Path) -> dict:
    root = lxml.etree.parse(str(path)).getroot()
    width_mm = _parse_len_mm(root.get("width"))
    height_mm = _parse_len_mm(root.get("height"))
    viewbox = root.get("viewBox")
    has_viewbox = False
    root_scale = 1.0
    if width_mm and viewbox:
        parts = [float(x) for x in re.split(r"[\s,]+", viewbox.strip()) if x]
        if len(parts) == 4 and parts[2] > 0:
            root_scale = (width_mm / PT_TO_MM) / parts[2]
            has_viewbox = True

    text_runs: list[tuple[str, float, bool]] = []
    line_widths: list[float] = []
    font_families: list[str] = []

    def walk(elem, cum_scale: float, local_scale: float, inherited: dict[str, str | None]):
        if not isinstance(elem.tag, str):
            return
        tag = lxml.etree.QName(elem).localname
        if tag == "defs":
            return
        tscale = _svg_transform_scale(elem.get("transform"))
        s_here = cum_scale * tscale
        l_here = local_scale * tscale
        style = _parse_style_dict(elem.get("style"))

        fsize = style.get("font-size") or elem.get("font-size")
        ffam = style.get("font-family") or elem.get("font-family")
        fweight = (style.get("font-weight") or elem.get("font-weight") or "").lower()
        stroke = style.get("stroke") or elem.get("stroke") or inherited.get("stroke")
        stroke_op = style.get("stroke-opacity") or elem.get("stroke-opacity") or inherited.get("stroke-opacity")

        if "font" in style:
            m_sz = re.search(rf"(?:^|\s)({_NUM_RE})\s*(pt|px|mm|cm|in)\b", style["font"], re.I)
            if m_sz and not fsize:
                fsize = m_sz.group(1) + m_sz.group(2)
            if not ffam and m_sz:
                tail = style["font"][m_sz.end() :].strip()
                if tail.startswith("/"):
                    tail = tail.split(None, 1)[-1] if " " in tail else ""
                if tail:
                    ffam = tail
            if "bold" in style["font"].lower() or re.search(r"\b[7-9]00\b", style["font"]):
                fweight = "bold"

        eff_fsize = fsize or inherited.get("font-size")
        eff_ffam = ffam or inherited.get("font-family")
        eff_fweight = fweight or inherited.get("font-weight") or ""

        op_zero = False
        if stroke_op is not None:
            try:
                op_zero = float(stroke_op) <= 0.0
            except ValueError:
                pass
        eff_sw = style.get("stroke-width") or elem.get("stroke-width") or inherited.get("stroke-width")
        if tag != "g" and eff_sw and stroke and stroke.lower() != "none" and not op_zero:
            lw = _parse_len_pt(eff_sw, s_here, has_viewbox=has_viewbox, local_scale=l_here)
            if lw is not None and lw >= 0:
                line_widths.append(lw)

        if tag in {"text", "tspan"}:
            txt_here = "".join(elem.itertext()).strip() if tag == "tspan" or not len(elem) else (elem.text or "").strip()
            if eff_ffam and txt_here:
                first_fam = eff_ffam.split(",")[0].strip().strip("'\"")
                if first_fam:
                    font_families.append(first_fam)
            pt = _parse_len_pt(eff_fsize, s_here, has_viewbox=has_viewbox, local_scale=l_here)
            if pt is not None and pt > 0 and txt_here:
                is_bold = eff_fweight in {"bold", "700", "800", "900"}
                text_runs.append((txt_here, pt, is_bold))

        next_inherited = {
            "font-size": eff_fsize,
            "font-family": eff_ffam,
            "font-weight": eff_fweight,
            "stroke": stroke,
            "stroke-opacity": stroke_op,
            "stroke-width": eff_sw,
        }
        for child in elem:
            walk(child, s_here, l_here, next_inherited)

    walk(root, root_scale, 1.0, {"font-size": None, "font-family": None, "font-weight": None, "stroke": None, "stroke-opacity": None, "stroke-width": None})
    return {
        "kind": "vector",
        "width_mm": width_mm,
        "height_mm": height_mm,
        "has_type3": False,
        "font_families": font_families,
        "editable_text": bool(text_runs),
        "text_runs": text_runs,
        "min_line_pt": min(line_widths) if line_widths else None,
        "dpi": None,
        "size_px": None,
    }


def _inspect_eps_raw(path: Path) -> dict:
    head = path.read_text(encoding="latin1", errors="ignore")[:8192]
    m = re.search(
        rf"%%(?:HiRes)?BoundingBox:\s*({_NUM_RE})\s+({_NUM_RE})\s+({_NUM_RE})\s+({_NUM_RE})",
        head,
    )
    w_mm = (float(m.group(3)) - float(m.group(1))) * PT_TO_MM if m else None
    h_mm = (float(m.group(4)) - float(m.group(2))) * PT_TO_MM if m else None
    return {
        "kind": "eps",
        "width_mm": w_mm,
        "height_mm": h_mm,
        "has_type3": False,
        "font_families": [],
        "editable_text": None,
        "text_runs": [],
        "min_line_pt": None,
        "dpi": None,
        "size_px": None,
    }


def _inspect_raster_raw(path: Path) -> dict:
    with Image.open(path) as im:
        dpi_info = im.info.get("dpi")
        dpi = float(dpi_info[0]) if dpi_info and dpi_info[0] else None
        if dpi is None and hasattr(im, "tag_v2"):
            xres = im.tag_v2.get(282)
            if xres:
                unit = im.tag_v2.get(296, 2)
                dpi = float(xres) * (2.54 if unit == 3 else 1.0)
        w_px, h_px = im.size
    width_mm = (w_px / dpi * 25.4) if dpi else None
    height_mm = (h_px / dpi * 25.4) if dpi else None
    return {
        "kind": "raster",
        "width_mm": width_mm,
        "height_mm": height_mm,
        "has_type3": False,
        "font_families": [],
        "editable_text": None,
        "text_runs": [],
        "min_line_pt": None,
        "dpi": dpi,
        "size_px": (w_px, h_px),
    }


def _inspect_raw(path: Path) -> dict:
    ext = path.suffix.lower().lstrip(".")
    if ext == "pdf":
        return _inspect_pdf_raw(path)
    if ext == "svg":
        return _inspect_svg_raw(path)
    if ext == "eps":
        return _inspect_eps_raw(path)
    if ext in {"png", "jpg", "jpeg", "tiff", "tif"}:
        return _inspect_raster_raw(path)
    return {
        "kind": "other",
        "width_mm": None,
        "height_mm": None,
        "has_type3": False,
        "font_families": [],
        "editable_text": None,
        "text_runs": [],
        "min_line_pt": None,
        "dpi": None,
        "size_px": None,
    }


def check_figure(fig: Figure, profile: Profile | None = None) -> list[Finding]:
    """Inspect a live Matplotlib Figure after draw() for layout, occlusion, tick bounds, profile rules, and ASCII leaks."""
    with warnings.catch_warnings(record=True) as draw_warns:
        warnings.simplefilter("always")
        fig.canvas.draw()
    engine_issues: list[str] = []
    for w in draw_warns:
        msg = str(w.message)
        low = msg.lower()
        if "constrained_layout" in low or "collapsed" in low:
            engine_issues.append(msg)
        else:
            warnings.warn_explicit(w.message, w.category, w.filename, w.lineno)

    renderer = fig.canvas.get_renderer()
    fig_w, fig_h = fig.canvas.get_width_height()
    dpi = max(float(fig.dpi), 72.0)
    px_per_mm = dpi / 25.4
    px_per_pt = max(dpi / 72.0, 1.0)
    pad = 0.75 * px_per_pt
    edge_tol = 1.5 * px_per_pt

    entries: list[tuple[str, tuple[float, float, float, float], float, object]] = []
    seen_ids: set[int] = set()

    def _text_bbox(tx):
        # Annotation.get_window_extent() includes leader arrows to xy; measure only glyph bounds.
        return Text.get_window_extent(tx, renderer) if isinstance(tx, Text) else tx.get_window_extent(renderer)

    def _collect(tx, clip_box=None, clip_axis: str = "both"):
        if id(tx) in seen_ids:
            return
        seen_ids.add(id(tx))
        if not tx.get_visible():
            return
        txt = tx.get_text().strip()
        if not txt:
            return
        try:
            bb = _text_bbox(tx)
        except Exception:
            return
        if bb.width <= 0.5 or bb.height <= 0.5:
            return
        if clip_box is not None:
            tol = 2.0 * px_per_pt
            if clip_axis in {"both", "x"} and (bb.x1 < clip_box.x0 - tol or bb.x0 > clip_box.x1 + tol):
                return
            if clip_axis in {"both", "y"} and (bb.y1 < clip_box.y0 - tol or bb.y0 > clip_box.y1 + tol):
                return
        rot = float(tx.get_rotation() or 0.0) % 90.0
        entries.append((txt, (float(bb.x0), float(bb.y0), float(bb.x1), float(bb.y1)), rot, tx))

    for tx in fig.texts:
        _collect(tx)
    if fig._suptitle is not None:
        _collect(fig._suptitle)
    for leg in fig.legends:
        if leg.get_visible():
            _collect(leg.get_title())
            for tx in leg.get_texts():
                _collect(tx)

    def _all_axes(axes_list):
        out = []
        for ax in axes_list:
            out.append(ax)
            children = getattr(ax, "child_axes", None) or []
            if children:
                out.extend(_all_axes(children))
        return out

    all_axes = _all_axes(fig.axes)
    detached_ticks: list[str] = []
    dead_axes: list[str] = []
    alignment_notes: list[str] = []
    occlusion_notes: list[str] = []
    geom_fails: list[str] = []
    geom_warns: list[str] = []
    bloat_notes: list[str] = []
    gutter_notes: list[str] = []
    axis_notes: list[str] = []
    box_pad_notes: list[str] = []
    has_visible_grid = False

    def _is_colorbar_ax(ax_obj) -> bool:
        return (
            getattr(ax_obj, "_figurista_colorbar_parent", None) is not None
            or hasattr(ax_obj, "_colorbar")
            or ax_obj.get_label() == "<colorbar>"
        )

    data_ax_bbs: list[tuple[object, object]] = []
    colorbar_axes: list[tuple[object, object]] = []

    for ax in all_axes:
        if not ax.get_visible():
            continue
        for tx in [ax.title, ax._left_title, ax._right_title, ax.xaxis.label, ax.yaxis.label, ax.xaxis.get_offset_text(), ax.yaxis.get_offset_text()]:
            _collect(tx)
        for tx in ax.texts:
            _collect(tx)
        ax_bb = ax.get_window_extent(renderer)
        if _is_colorbar_ax(ax):
            colorbar_axes.append((ax, ax_bb))
        elif ax.axison:
            data_ax_bbs.append((ax, ax_bb))
            w_mm = ax_bb.width / px_per_mm
            h_mm = ax_bb.height / px_per_mm
            lbl_ax = ax.get_title() or "panel"
            if w_mm < 6.0 or h_mm < 6.0:
                geom_fails.append(f"squished '{lbl_ax}' ({w_mm:.1f}x{h_mm:.1f} mm < 6 mm)")
            elif w_mm < 12.0 or h_mm < 12.0:
                geom_warns.append(f"narrow '{lbl_ax}' ({w_mm:.1f}x{h_mm:.1f} mm)")
        if ax.axison:
            if ax.xaxis.get_visible():
                x_num_locs: list[float] = []
                for tx in ax.get_xticklabels():
                    _collect(tx, clip_box=ax_bb, clip_axis="x")
                b_bounds = ax.spines["bottom"].get_bounds() if "bottom" in ax.spines else None
                if b_bounds is not None and ax.spines["bottom"].get_visible():
                    lo, hi = min(b_bounds), max(b_bounds)
                    x_tick_strs = [tk.label1.get_text().strip() for tk in ax.xaxis.get_major_ticks() if tk.label1.get_visible() and tk.label1.get_text().strip()]
                    x_is_numeric = bool(x_tick_strs) and all(re.match(r"^[\u2212\-+]?\d+(?:,\d{3})*(?:\.\d+)?(?:\s*\S+)?$", s) for s in x_tick_strs)
                    for tk in ax.xaxis.get_major_ticks():
                        if tk.label1.get_visible() and tk.label1.get_text().strip():
                            loc = float(tk.get_loc())
                            if loc < lo - 1e-6 or loc > hi + 1e-6:
                                detached_ticks.append(f"x={tk.label1.get_text().strip()}")
                    # Check data overhang past trimmed bottom spine (numeric axes only; exclude z <= 0.6 grid/dividers)
                    if x_is_numeric:
                        b_span = max(hi - lo, 1e-9)
                        x_min_d, x_max_d = float("inf"), float("-inf")
                        for col in ax.collections:
                            if isinstance(col, PathCollection) and col.get_visible():
                                offs = col.get_offsets()
                                if len(offs):
                                    xd_c = ax.transData.inverted().transform(col.get_offset_transform().transform(offs))[:, 0]
                                    x_min_d = min(x_min_d, float(np.nanmin(xd_c)))
                                    x_max_d = max(x_max_d, float(np.nanmax(xd_c)))
                        for ln in ax.lines:
                            if ln.get_visible() and ln.get_transform() == ax.transData and ln.get_linestyle() == "-" and float(ln.get_zorder()) > 0.6:
                                try:
                                    xy_l = np.asarray(ln.get_xydata(), dtype=float)
                                except (TypeError, ValueError):
                                    continue
                                if xy_l.ndim == 2 and len(xy_l):
                                    xd_l = xy_l[:, 0]
                                    xd_l = xd_l[np.isfinite(xd_l)]
                                    if len(xd_l):
                                        x_min_d = min(x_min_d, float(xd_l.min()))
                                        x_max_d = max(x_max_d, float(xd_l.max()))
                        for patch in ax.patches:
                            if patch.get_visible() and patch.get_transform() == ax.transData and hasattr(patch, "get_x") and hasattr(patch, "get_width"):
                                px0 = float(patch.get_x())
                                px1 = px0 + float(patch.get_width())
                                x_min_d = min(x_min_d, min(px0, px1))
                                x_max_d = max(x_max_d, max(px0, px1))
                        if x_min_d < lo - 0.02 * b_span or x_max_d > hi + 0.02 * b_span:
                            axis_notes.append(f"data ({x_min_d:.2g}..{x_max_d:.2g}) overhangs trimmed x spine ({lo:.2g}..{hi:.2g})")

                if ax.xaxis.get_scale() == "linear":
                    xlo_lim, xhi_lim = sorted(float(v) for v in ax.get_xlim())
                    num_lbls_seen: list[str] = []
                    for tk in ax.xaxis.get_major_ticks():
                        txt_t = tk.label1.get_text().strip()
                        if tk.label1.get_visible() and txt_t:
                            num_lbls_seen.append(txt_t)
                            loc = float(tk.get_loc())
                            if xlo_lim - 1e-6 <= loc <= xhi_lim + 1e-6:
                                x_num_locs.append(loc)
                    if len(x_num_locs) >= 4 and all(re.match(r"^[\u2212\-+]?\d+(?:,\d{3})*(?:\.\d+)?(?:\s*\S+)?$", s) for s in num_lbls_seen):
                        diffs = np.diff(sorted(x_num_locs))
                        diffs = diffs[diffs > 1e-9]
                        if len(diffs) >= 2 and diffs.max() / diffs.min() > 1.25:
                            axis_notes.append(f"non-uniform linear x-tick spacing ({[round(float(d), 2) for d in diffs[:4]]})")

                if any(gl.get_visible() for gl in ax.xaxis.get_gridlines()):
                    has_visible_grid = True
            if ax.yaxis.get_visible():
                max_yt_w = 0.0
                for tx in ax.get_yticklabels():
                    _collect(tx, clip_box=ax_bb, clip_axis="y")
                    if tx.get_visible():
                        raw_y_txt = tx.get_text().strip()
                        if raw_y_txt and "\n" not in raw_y_txt and ((len(raw_y_txt) > 22 and "(" in raw_y_txt) or len(raw_y_txt) > 28):
                            bloat_notes.append(f"long single-line y-tick '{raw_y_txt[:26]}'")
                        if raw_y_txt:
                            try:
                                max_yt_w = max(max_yt_w, float(tx.get_window_extent(renderer).width))
                            except Exception:
                                pass
                if max_yt_w > 0.24 * fig_w and ax_bb.width < 0.50 * fig_w:
                    bloat_notes.append(f"left margin ({max_yt_w / fig_w:.0%}) narrows data panel ({ax_bb.width / fig_w:.0%})")
                l_bounds = ax.spines["left"].get_bounds() if "left" in ax.spines else None
                if l_bounds is not None and ax.spines["left"].get_visible():
                    lo, hi = min(l_bounds), max(l_bounds)
                    for tk in ax.yaxis.get_major_ticks():
                        if tk.label1.get_visible() and tk.label1.get_text().strip():
                            loc = float(tk.get_loc())
                            if loc < lo - 1e-6 or loc > hi + 1e-6:
                                detached_ticks.append(f"y={tk.label1.get_text().strip()}")
                if any(gl.get_visible() for gl in ax.yaxis.get_gridlines()):
                    has_visible_grid = True
                # Orphan tick marks on hidden-label left axis (skip shared colorbars & plain spine)
                lbl_vis = [tk.label1.get_visible() and bool(tk.label1.get_text().strip()) for tk in ax.yaxis.get_major_ticks()]
                mark_vis = [tk.tick1line.get_visible() and float(tk.tick1line.get_markersize() or 0.0) > 0.0 for tk in ax.yaxis.get_major_ticks()]
                if any(mark_vis) and not any(lbl_vis) and not getattr(ax, "_figurista_custom_yticks", False) and "left" in ax.spines and ax.spines["left"].get_visible():
                    alignment_notes.append("orphan y-tick marks on unlabeled axis")
            if not (ax.lines or ax.collections or ax.patches or ax.images or ax.texts):
                dead_axes.append(ax.get_title() or "unnamed panel")

        leg = ax.get_legend()
        if leg is not None and leg.get_visible():
            _collect(leg.get_title())
            for tx in leg.get_texts():
                _collect(tx)

        # Interior text vs scatter AND solid primary Line2D curve occlusion checks
        pts_disp = []
        for col in ax.collections:
            if isinstance(col, PathCollection) and col.get_visible():
                offs = col.get_offsets()
                if len(offs):
                    pts_disp.append(col.get_offset_transform().transform(offs))
        curve_pts = []
        for ln in ax.lines:
            if ln.get_visible() and ln.get_transform() == ax.transData and float(ln.get_linewidth() or 0.0) >= 1.0 and ln.get_linestyle() == "-":
                try:
                    xy_c = np.asarray(ln.get_xydata(), dtype=float)
                except (TypeError, ValueError):
                    continue
                if xy_c.ndim == 2 and len(xy_c) >= 5 and np.all(np.isfinite(xy_c)):
                    curve_pts.append(ax.transData.transform(xy_c))
        all_pts = np.vstack(pts_disp) if pts_disp else np.empty((0, 2))
        all_curve_pts = np.vstack(curve_pts) if curve_pts else np.empty((0, 2))
        skip_texts = {id(ax.title), id(ax._left_title), id(ax._right_title), id(ax.xaxis.label), id(ax.yaxis.label)}
        if len(all_pts) or len(all_curve_pts):
            for tx in ax.texts:
                if id(tx) in skip_texts or not tx.get_visible() or not tx.get_text().strip():
                    continue
                if getattr(tx, "_figurista_panel_label", False) or tx.get_bbox_patch() is not None:
                    continue
                try:
                    tbb = _text_bbox(tx)
                except Exception:
                    continue
                has_halo = bool(tx.get_path_effects())
                if len(all_pts):
                    inside = (
                        (all_pts[:, 0] >= tbb.x0)
                        & (all_pts[:, 0] <= tbb.x1)
                        & (all_pts[:, 1] >= tbb.y0)
                        & (all_pts[:, 1] <= tbb.y1)
                    )
                    n_hit = int(inside.sum())
                    if (not has_halo and n_hit >= 3) or n_hit >= 10:
                        occlusion_notes.append(f"'{tx.get_text().strip()}' covers {n_hit} points")
                if len(all_curve_pts):
                    c_in = (
                        (all_curve_pts[:, 0] >= tbb.x0 + 1.0)
                        & (all_curve_pts[:, 0] <= tbb.x1 - 1.0)
                        & (all_curve_pts[:, 1] >= tbb.y0 + 1.0)
                        & (all_curve_pts[:, 1] <= tbb.y1 - 1.0)
                    )
                    if int(c_in.sum()) >= 2:
                        occlusion_notes.append(f"'{tx.get_text().strip()}' crosses primary curve")

    # Sibling data-axes overlap check (skip shared twin axes occupying identical bounds)
    for i in range(len(data_ax_bbs)):
        ax_i, bb_i = data_ax_bbs[i]
        area_i = max(1.0, bb_i.width * bb_i.height)
        for j in range(i + 1, len(data_ax_bbs)):
            ax_j, bb_j = data_ax_bbs[j]
            is_twin = (
                ax_j in ax_i.get_shared_x_axes().get_siblings(ax_i) or ax_j in ax_i.get_shared_y_axes().get_siblings(ax_i)
            ) and abs(bb_i.x0 - bb_j.x0) < 2.0 and abs(bb_i.y0 - bb_j.y0) < 2.0 and abs(bb_i.width - bb_j.width) < 2.0
            if is_twin or getattr(ax_i, "_figurista_inset", False) or getattr(ax_j, "_figurista_inset", False):
                continue
            ix = max(0.0, min(bb_i.x1, bb_j.x1) - max(bb_i.x0, bb_j.x0))
            iy = max(0.0, min(bb_i.y1, bb_j.y1) - max(bb_i.y0, bb_j.y0))
            area_j = max(1.0, bb_j.width * bb_j.height)
            frac = (ix * iy) / min(area_i, area_j)
            if frac > 0.02:
                geom_fails.append(f"axes overlap {frac:.0%}")

    # Colorbar gutter balance check
    for cax, cbb in colorbar_axes:
        parent = getattr(cax, "_figurista_colorbar_parent", None)
        pbb = parent.get_window_extent(renderer) if parent is not None else None
        if pbb is None:
            best_gap = float("inf")
            for _, dbb in data_ax_bbs:
                vy = min(cbb.y1, dbb.y1) - max(cbb.y0, dbb.y0)
                if vy > 0.3 * min(cbb.height, dbb.height) and dbb.x1 <= cbb.x0 + 4.0:
                    gap = cbb.x0 - dbb.x1
                    if gap < best_gap:
                        best_gap = gap
                        pbb = dbb
        if pbb is not None:
            gap_px = cbb.x0 - pbb.x1
            max_gap = max(0.08 * pbb.width, 5.0 * px_per_mm)
            if gap_px > max_gap:
                gutter_notes.append(f"colorbar gap {gap_px / px_per_mm:.1f} mm > {max_gap / px_per_mm:.1f} mm")

    collisions: list[str] = []
    for i in range(len(entries)):
        t1, b1, r1, tx1 = entries[i]
        a1 = max(1.0, (b1[2] - b1[0] - 2 * pad) * (b1[3] - b1[1] - 2 * pad))
        if b1[0] < -edge_tol or b1[1] < -edge_tol or b1[2] > fig_w + edge_tol or b1[3] > fig_h + edge_tol:
            collisions.append(f"clipped:'{t1}'")
        box_patch = getattr(tx1, "_figurista_box_patch", None)
        if isinstance(box_patch, FancyBboxPatch):
            try:
                pbb = box_patch.get_window_extent(renderer)
                if b1[0] < pbb.x0 - edge_tol or b1[2] > pbb.x1 + edge_tol or b1[1] < pbb.y0 - edge_tol or b1[3] > pbb.y1 + edge_tol:
                    collisions.append(f"box-overflow:'{t1}'")
                else:
                    min_pad_px = min(b1[0] - pbb.x0, pbb.x1 - b1[2], b1[1] - pbb.y0, pbb.y1 - b1[3])
                    if min_pad_px < 1.5 * px_per_pt:
                        box_pad_notes.append(f"tight-pad:'{t1}' ({min_pad_px / px_per_pt:.1f} pt)")
            except Exception:
                pass
        for j in range(i + 1, len(entries)):
            t2, b2, r2, _tx2 = entries[j]
            ix0 = max(b1[0] + pad, b2[0] + pad)
            iy0 = max(b1[1] + pad, b2[1] + pad)
            ix1 = min(b1[2] - pad, b2[2] - pad)
            iy1 = min(b1[3] - pad, b2[3] - pad)
            if ix1 > ix0 and iy1 > iy0:
                inter = (ix1 - ix0) * (iy1 - iy0)
                a2 = max(1.0, (b2[2] - b2[0] - 2 * pad) * (b2[3] - b2[1] - 2 * pad))
                diag_pair = (10.0 < r1 < 80.0) and (10.0 < r2 < 80.0)
                frac = 0.45 if diag_pair else 0.08
                if inter > frac * min(a1, a2):
                    collisions.append(f"'{t1}' <-> '{t2}'")

    # Panel-letter same-row alignment check
    panel_entries = [(t, bb, tx) for t, bb, _, tx in entries if getattr(tx, "_figurista_panel_label", False)]
    for i in range(len(panel_entries)):
        for j in range(i + 1, len(panel_entries)):
            t1, b1, _ = panel_entries[i]
            t2, b2, _ = panel_entries[j]
            dy = abs(b1[1] - b2[1])
            if 4.0 * px_per_pt < dy < 28.0 * px_per_pt and abs(b1[0] - b2[0]) > 20.0 * px_per_pt:
                alignment_notes.append(f"panel '{t1}' vs '{t2}' row drift {dy / px_per_pt:.1f} pt")

    leaks: list[str] = []
    for txt, _, _, _ in entries:
        for pat, hint in _ASCII_LEAK_PATTERNS:
            if pat.search(txt):
                leaks.append(f"'{txt}' ({hint})")
                break

    findings = [
        Finding(
            "layout.collision",
            "fail" if collisions else "ok",
            collisions[:5],
            [],
            f"Text overlaps or canvas clips detected: {'; '.join(collisions[:3])}"
            if collisions
            else "No text collisions or canvas clips detected.",
        ),
        Finding(
            "layout.detached_ticks",
            "fail" if detached_ticks else "ok",
            detached_ticks[:5],
            [],
            f"Tick(s) outside range-frame spine bounds: {'; '.join(detached_ticks[:3])}"
            if detached_ticks
            else "All visible ticks anchored inside spine bounds.",
        ),
        Finding(
            "text.ascii_leak",
            "fail" if leaks else "ok",
            leaks[:5],
            [],
            f"ASCII/code typography leaks detected: {'; '.join(leaks[:3])}"
            if leaks
            else "No ASCII unit/operator leaks detected.",
        ),
        Finding(
            "layout.occlusion",
            "warn" if occlusion_notes else "ok",
            occlusion_notes[:5],
            [],
            f"Un-haloed text overlaps scatter data: {'; '.join(occlusion_notes[:3])}"
            if occlusion_notes
            else "No text-over-scatter occlusions detected.",
        ),
        Finding(
            "layout.alignment",
            "warn" if alignment_notes else "ok",
            alignment_notes[:5],
            [],
            f"Alignment drift detected: {'; '.join(alignment_notes[:3])}"
            if alignment_notes
            else "Panel alignment and ticks consistent.",
        ),
        Finding(
            "layout.dead_space",
            "warn" if dead_axes else "ok",
            dead_axes[:3],
            [],
            f"Empty visible subplot(s): {'; '.join(dead_axes[:3])}"
            if dead_axes
            else "No empty subplots detected.",
        ),
        Finding(
            "layout.engine",
            "fail" if engine_issues else "ok",
            engine_issues[:3],
            [],
            f"Layout engine collapsed/warned: {'; '.join(engine_issues[:2])}" if engine_issues else "Layout engine converged cleanly.",
        ),
        Finding(
            "layout.geometry",
            "fail" if geom_fails else ("warn" if geom_warns else "ok"),
            (geom_fails + geom_warns)[:4],
            [],
            f"Axis geometry failure: {'; '.join(geom_fails[:3])}"
            if geom_fails
            else (f"Tight axis geometry: {'; '.join(geom_warns[:3])}" if geom_warns else "Subplot dimensions and separation ok."),
        ),
        Finding(
            "layout.label_bloat",
            "warn" if bloat_notes else "ok",
            bloat_notes[:4],
            [],
            f"Long/bloated axis labels narrow plot: {'; '.join(bloat_notes[:3])}" if bloat_notes else "Axis label widths balanced.",
        ),
        Finding(
            "layout.gutter_balance",
            "warn" if gutter_notes else "ok",
            gutter_notes[:4],
            [],
            f"Detached colorbar gutter: {'; '.join(gutter_notes[:3])}" if gutter_notes else "Companion gutters balanced.",
        ),
        Finding(
            "layout.axis_integrity",
            "warn" if axis_notes else "ok",
            axis_notes[:4],
            [],
            f"Axis integrity issue: {'; '.join(axis_notes[:3])}" if axis_notes else "Spines and tick intervals uniform.",
        ),
        Finding(
            "layout.box_pad",
            "warn" if box_pad_notes else "ok",
            box_pad_notes[:4],
            [],
            f"Cramped container inner padding: {'; '.join(box_pad_notes[:3])}" if box_pad_notes else "Container inner padding adequate.",
        ),
    ]

    if profile is not None:
        non_panel_sizes = [float(tx.get_fontsize()) for _, _, _, tx in entries if not getattr(tx, "_figurista_panel_label", False)]
        lo_pt, hi_pt = profile.text_pt
        if non_panel_sizes:
            min_pt = min(non_panel_sizes)
            findings.append(
                Finding(
                    "figure.text_min",
                    "fail" if min_pt + 0.1 < lo_pt else "ok",
                    round(min_pt, 2),
                    lo_pt,
                    f"Smallest Matplotlib text {min_pt:.2f} pt < {lo_pt} pt for {profile.name}."
                    if min_pt + 0.1 < lo_pt
                    else "Matplotlib minimum text size ok.",
                )
            )
            if hi_pt is not None:
                max_pt = max(non_panel_sizes)
                findings.append(
                    Finding(
                        "figure.text_max",
                        "fail" if max_pt - 0.1 > hi_pt else "ok",
                        round(max_pt, 2),
                        hi_pt,
                        f"Largest Matplotlib text {max_pt:.2f} pt > {hi_pt} pt for {profile.name}."
                        if max_pt - 0.1 > hi_pt
                        else "Matplotlib maximum text size ok.",
                    )
                )

        forbids_low = " | ".join(f.lower() for f in profile.forbids)
        forbid_hits: list[str] = []
        if "gridline" in forbids_low and has_visible_grid:
            forbid_hits.append("visible background gridlines")
        if ("coloured text" in forbids_low or "colored text" in forbids_low):
            for t, _, _, tx in entries:
                try:
                    r, g, b = mcolors.to_rgb(tx.get_color())
                    if max(r, g, b) - min(r, g, b) > 0.12:
                        forbid_hits.append(f"colored text '{t}'")
                        break
                except Exception:
                    pass
        has_header = any(getattr(tx, "_figurista_header", False) and tx.get_visible() and tx.get_text().strip() for _, _, _, tx in entries)
        if "title inside" in forbids_low and (
            (fig._suptitle is not None and fig._suptitle.get_visible() and fig._suptitle.get_text().strip())
            or has_header
        ):
            forbid_hits.append("figure-level title inside figure")
        if profile.forbids:
            findings.append(
                Finding(
                    "figure.forbids",
                    "fail" if forbid_hits else "ok",
                    forbid_hits,
                    [],
                    f"Forbidden element(s) for {profile.name}: {'; '.join(forbid_hits)}"
                    if forbid_hits
                    else f"No forbidden elements found for {profile.name}.",
                )
            )

    return findings


def _check_with_info(
    path: Path,
    info: dict,
    profile: Profile,
    width: str = "single",
    colors: list[str] | None = None,
    raster_kind: str = "mixed",
    extra_findings: list[Finding] | None = None,
) -> Report:
    ext = path.suffix.lower().lstrip(".")
    ext_norm = _EXT_ALIASES.get(ext, ext)
    findings: list[Finding] = []

    # 1. format.accepted
    rejected = {_EXT_ALIASES.get(r, r) for r in profile.rejected_formats}
    accepted = {_EXT_ALIASES.get(f, f) for f in profile.formats}
    if info.get("kind") == "other":
        findings.append(Finding("format.accepted", "fail", ext, profile.formats, f"Unsupported or unrecognized figure format '{ext or '<none>'}'."))
    elif ext_norm in rejected:
        findings.append(Finding("format.accepted", "fail", ext, profile.formats, f"Format '{ext}' is rejected by {profile.name}."))
    elif accepted and ext_norm not in accepted:
        findings.append(Finding("format.accepted", "warn", ext, profile.formats, f"Format '{ext}' is outside preferred formats {profile.formats}."))
    else:
        findings.append(Finding("format.accepted", "ok", ext, profile.formats, f"Format '{ext}' accepted."))

    # 2. size.width
    if width == "graphical_abstract" and profile.graphical_abstract_px and info["size_px"]:
        req_w_px, req_h_px = profile.graphical_abstract_px
        w_px, h_px = info["size_px"]
        ok_ga = w_px >= req_w_px and h_px >= req_h_px
        findings.append(
            Finding(
                "size.width",
                "ok" if ok_ga else "fail",
                info["size_px"],
                profile.graphical_abstract_px,
                "Graphical abstract dimensions meet minimum."
                if ok_ga
                else f"GA {info['size_px']} < {profile.graphical_abstract_px} px.",
            )
        )
    elif width == "graphical_abstract" and profile.graphical_abstract_px:
        findings.append(Finding("size.width", "no-rule", info["width_mm"], profile.graphical_abstract_px, "Pixel check applies to raster graphical abstract."))
    elif not profile.widths_mm:
        findings.append(Finding("size.width", "no-rule", info["width_mm"], None, f"No published width rule for {profile.name} ({width})."))
    elif width not in profile.widths_mm:
        findings.append(Finding("size.width", "fail", width, sorted(profile.widths_mm), f"Unknown width slot '{width}' for {profile.name}."))
    else:
        req_w = profile.widths_mm[width]
        if info["width_mm"] is None:
            findings.append(Finding("size.width", "warn", None, req_w, "Could not measure figure width."))
        elif abs(info["width_mm"] - req_w) <= WIDTH_TOL_MM:
            findings.append(Finding("size.width", "ok", round(info["width_mm"], 2), req_w, "Width within tolerance."))
        else:
            findings.append(Finding("size.width", "fail", round(info["width_mm"], 2), req_w, f"Width {info['width_mm']:.2f} mm != {req_w:.2f} mm."))

    # 3. size.height
    if profile.max_height_mm is None:
        findings.append(Finding("size.height", "no-rule", info["height_mm"], None, f"No max height rule for {profile.name}."))
    elif info["height_mm"] is None:
        findings.append(Finding("size.height", "warn", None, profile.max_height_mm, "Could not measure figure height."))
    elif info["height_mm"] <= profile.max_height_mm + WIDTH_TOL_MM:
        findings.append(Finding("size.height", "ok", round(info["height_mm"], 2), profile.max_height_mm, "Height within limit."))
    else:
        findings.append(Finding("size.height", "fail", round(info["height_mm"], 2), profile.max_height_mm, f"Height {info['height_mm']:.2f} mm exceeds {profile.max_height_mm:.2f} mm."))

    # 4-7. Text & font checks (vector PDF/SVG)
    if info["kind"] == "vector":
        findings.append(
            Finding(
                "text.editable",
                "ok" if info["editable_text"] else "fail",
                info["editable_text"],
                True,
                "Editable text present." if info["editable_text"] else "No editable text elements found.",
            )
        )
        findings.append(
            Finding(
                "font.type3",
                "fail" if info["has_type3"] else "ok",
                info["has_type3"],
                False,
                "Type 3 bitmap font detected." if info["has_type3"] else "No Type 3 fonts.",
            )
        )
        bad_fonts = [f for f in info["font_families"] if not _font_allowed(f, profile.fonts)]
        if not info["font_families"]:
            findings.append(Finding("font.family", "no-rule", [], profile.fonts, "No font families embedded (outlined paths or no text)."))
        elif (
            bad_fonts
            and all(_normalize_font(f) in {"arimo", "liberation sans"} for f in bad_fonts)
            and any(_normalize_font(p) in {"arial", "helvetica"} for p in profile.fonts)
        ):
            findings.append(Finding("font.family", "warn", info["font_families"], profile.fonts, "Using metric-compatible Arial/Helvetica fallback."))
        elif bad_fonts and profile.name == "neutral" and all(_normalize_font(f) in {"dejavu sans", "arimo", "liberation sans"} for f in bad_fonts):
            findings.append(Finding("font.family", "warn", info["font_families"], profile.fonts, "Using neutral DejaVu/Arimo fallback."))
        else:
            findings.append(
                Finding(
                    "font.family",
                    "fail" if bad_fonts else "ok",
                    info["font_families"],
                    profile.fonts,
                    f"Disallowed font(s): {bad_fonts}" if bad_fonts else "Font families match profile.",
                )
            )

        sizes, non_panel = _classify_text_runs(info["text_runs"], profile)
        lo, hi = profile.text_pt
        min_sz = min(sizes) if sizes else None
        if min_sz is None:
            findings.append(Finding("text.min", "no-rule", None, lo, "No text elements measured."))
        elif min_sz + 0.1 < lo:
            findings.append(Finding("text.min", "fail", round(min_sz, 2), lo, f"Smallest text {min_sz:.2f} pt < {lo} pt."))
        else:
            findings.append(Finding("text.min", "ok", round(min_sz, 2), lo, "Minimum text size ok."))

        max_sz = max(non_panel) if non_panel else None
        if hi is None:
            findings.append(Finding("text.max", "no-rule", round(max_sz, 2) if max_sz else None, None, f"No max text size rule for {profile.name}."))
        elif max_sz is None:
            findings.append(Finding("text.max", "no-rule", None, hi, "No non-panel text elements measured."))
        elif max_sz - 0.1 > hi:
            findings.append(Finding("text.max", "fail", round(max_sz, 2), hi, f"Largest non-panel text {max_sz:.2f} pt > {hi} pt."))
        else:
            findings.append(Finding("text.max", "ok", round(max_sz, 2), hi, "Maximum text size ok."))
    else:
        for cid in ("text.editable", "font.type3", "font.family", "text.min", "text.max"):
            findings.append(Finding(cid, "no-rule", None, None, f"{cid} not inspected for {ext}."))

    # 8. line.min
    if profile.min_line_pt is None:
        findings.append(Finding("line.min", "no-rule", info["min_line_pt"], None, f"No min line width rule for {profile.name}."))
    elif info["min_line_pt"] is None:
        findings.append(Finding("line.min", "no-rule", None, profile.min_line_pt, f"No stroked lines measured in {ext}."))
    elif info["min_line_pt"] > 0.0 and info["min_line_pt"] + 0.02 >= profile.min_line_pt:
        findings.append(Finding("line.min", "ok", round(info["min_line_pt"], 2), profile.min_line_pt, "Line weight ok."))
    else:
        findings.append(Finding("line.min", "fail", round(info["min_line_pt"], 2), profile.min_line_pt, f"Line {info['min_line_pt']:.2f} pt < {profile.min_line_pt} pt."))

    # 9. raster.dpi (nature-extended specifies maximum 300 dpi; others specify minimum per raster_kind)
    is_max_dpi = any("resolution above" in f.lower() for f in profile.forbids)
    req_dpi = profile.raster_dpi.get(raster_kind) or profile.raster_dpi.get("mixed") or profile.raster_dpi.get("photo")
    if info["kind"] != "raster" or req_dpi is None:
        findings.append(Finding("raster.dpi", "no-rule", info["dpi"], req_dpi, "No raster DPI rule applicable."))
    elif info["dpi"] is None:
        findings.append(Finding("raster.dpi", "fail", None, req_dpi, "Missing DPI metadata."))
    elif is_max_dpi:
        ok_dpi = info["dpi"] <= req_dpi + 1.0
        findings.append(
            Finding(
                "raster.dpi",
                "ok" if ok_dpi else "fail",
                round(info["dpi"], 1),
                f"<= {req_dpi}",
                "Raster DPI within maximum." if ok_dpi else f"DPI {info['dpi']:.1f} exceeds max {req_dpi}.",
            )
        )
    elif info["dpi"] + 1.0 < req_dpi:
        findings.append(Finding("raster.dpi", "fail", round(info["dpi"], 1), req_dpi, f"DPI {info['dpi']:.1f} < {req_dpi} ({raster_kind})."))
    else:
        findings.append(Finding("raster.dpi", "ok", round(info["dpi"], 1), req_dpi, "Raster DPI ok."))

    # 10. file.size
    size_mb = path.stat().st_size / (1024 * 1024)
    if profile.max_mb is None:
        findings.append(Finding("file.size", "no-rule", round(size_mb, 3), None, f"No max file size rule for {profile.name}."))
    elif size_mb <= profile.max_mb:
        findings.append(Finding("file.size", "ok", round(size_mb, 3), profile.max_mb, "File size within limit."))
    else:
        findings.append(Finding("file.size", "fail", round(size_mb, 3), profile.max_mb, f"File {size_mb:.2f} MB exceeds {profile.max_mb} MB."))

    # 11-12. colour.cvd & colour.grayscale
    if colors and len(colors) >= 2:
        pa = audit(colors)
        findings.append(
            Finding(
                "colour.cvd",
                "ok" if pa.min_delta_e >= 10.0 else "fail",
                round(pa.min_delta_e, 2),
                10.0,
                "Palette passes CVD ΔE2000 >= 10." if pa.min_delta_e >= 10.0 else f"Palette CVD ΔE2000 {pa.min_delta_e:.2f} < 10.",
            )
        )
        if profile.grayscale_required:
            findings.append(
                Finding(
                    "colour.grayscale",
                    "ok" if pa.min_delta_l >= 15.0 else "fail",
                    round(pa.min_delta_l, 2),
                    15.0,
                    "Grayscale ΔL* >= 15." if pa.min_delta_l >= 15.0 else f"Grayscale ΔL* {pa.min_delta_l:.2f} < 15.",
                )
            )
        else:
            findings.append(Finding("colour.grayscale", "no-rule", round(pa.min_delta_l, 2), None, f"Grayscale not required by {profile.name}."))
    else:
        findings.append(Finding("colour.cvd", "no-rule", None, 10.0, "No palette supplied."))
        findings.append(
            Finding(
                "colour.grayscale",
                "warn" if profile.grayscale_required else "no-rule",
                None,
                15.0 if profile.grayscale_required else None,
                "Grayscale required; pass --colors to verify ΔL* >= 15." if profile.grayscale_required else "No palette supplied.",
            )
        )

    # 13. glyph.missing
    candidates = [path.with_suffix(".warnings.json"), Path(f"{path}.warnings.json")]
    warn_file = next((c for c in candidates if c.exists()), None)
    if warn_file is not None:
        wlist = json.loads(warn_file.read_text(encoding="utf-8"))
        if wlist:
            findings.append(Finding("glyph.missing", "fail", wlist, [], f"Missing glyphs recorded: {wlist[0]}"))
        else:
            findings.append(Finding("glyph.missing", "ok", [], [], "No missing glyphs."))
    elif info["kind"] == "vector":
        findings.append(Finding("glyph.missing", "no-rule", None, [], "No export glyph-warnings sidecar present."))
    else:
        findings.append(Finding("glyph.missing", "no-rule", None, [], "Not applicable to raster image."))

    # 14. alt_text.present
    if profile.alt_text_required:
        alt_candidates = [Path(f"{path.with_suffix('')}.alt-text.md"), Path(f"{path}.alt-text.md")]
        alt_file = next((c for c in alt_candidates if c.is_file() and c.read_text(encoding="utf-8").strip()), None)
        findings.append(
            Finding(
                "alt_text.present",
                "ok" if alt_file is not None else "fail",
                alt_file.name if alt_file is not None else None,
                "<stem>.alt-text.md",
                f"Alt-text sidecar present ({alt_file.name})."
                if alt_file is not None
                else f"Missing required <stem>.alt-text.md for {profile.name}.",
            )
        )

    if extra_findings:
        findings.extend(extra_findings)

    passed = all(f.level != "fail" for f in findings)
    return Report(findings=findings, passed=passed)


def check(
    path: Path,
    profile: Profile,
    width: str = "single",
    colors: list[str] | None = None,
    raster_kind: str = "mixed",
    extra_findings: list[Finding] | None = None,
) -> Report:
    """Measure an exported figure file against a journal profile."""
    path = Path(path)
    info = _inspect_raw(path)
    return _check_with_info(
        path,
        info,
        profile,
        width=width,
        colors=colors,
        raster_kind=raster_kind,
        extra_findings=extra_findings,
    )


def match(path: Path, colors: list[str] | None = None) -> dict[str, Report]:
    """Check path against all verified ('read') journal profiles using a single file parse."""
    path = Path(path)
    info = _inspect_raw(path)
    measured_w = info["width_mm"]
    results: dict[str, Report] = {}
    for name in list_profiles(status="read"):
        prof = load_profile(name)
        if not prof.widths_mm:
            width_key = "single"
        elif measured_w is None:
            width_key = next(iter(prof.widths_mm))
        else:
            width_key = min(prof.widths_mm, key=lambda k: abs(prof.widths_mm[k] - measured_w))
        results[name] = _check_with_info(path, info, prof, width=width_key, colors=colors)
        if prof.graphical_abstract_px and info["kind"] == "raster" and info["size_px"]:
            results[f"{name} (GA)"] = _check_with_info(path, info, prof, width="graphical_abstract", colors=colors)
    return results
