from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from pathlib import Path

import lxml.etree
from PIL import Image
from pypdf import PdfReader
from pypdf.generic import ContentStream

from figurista.palette import audit
from figurista.profiles import Profile, list_profiles, load_profile

PT_TO_MM = 25.4 / 72.0
WIDTH_TOL_MM = 0.5
_SVG_UNITS_MM = {
    "mm": 1.0,
    "cm": 10.0,
    "in": 25.4,
    "pt": 25.4 / 72.0,
    "pc": 25.4 / 6.0,
    "px": 25.4 / 96.0,
    "": 25.4 / 96.0,
}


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


def _normalize_font(name: str) -> str:
    first = name.lstrip("/").split(",")[0].strip().strip("'\"")
    clean = re.sub(r"^[A-Z]{6}\+", "", first)
    base = clean.split("-")[0].lower()
    aliases = {
        "arialmt": "arial",
        "arial": "arial",
        "helveticaneue": "helvetica",
        "helvetica": "helvetica",
        "timesnewromanpsmt": "times new roman",
        "timesnewroman": "times new roman",
        "times": "times",
        "myriadpro": "myriad pro",
        "myriad": "myriad",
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


def _collect_pdf_fonts(resources, seen=None) -> list[tuple[str, str]]:
    if seen is None:
        seen = set()
    fonts: list[tuple[str, str]] = []
    if resources is None:
        return fonts
    res_id = id(resources)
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


def _measure_pdf_strokes(content_stream, reader: PdfReader, resources, init_ctm=(1.0, 0.0, 0.0, 1.0, 0.0, 0.0)) -> list[float]:
    strokes: list[float] = []
    ctm_stack: list[tuple[tuple[float, ...], float]] = []
    ctm = init_ctm
    lw = 1.0
    xobjs = resources.get("/XObject") if resources else None
    try:
        cs = ContentStream(content_stream, reader)
    except Exception:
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
            w_pt = abs(lw * scale)
            if w_pt > 0:
                strokes.append(w_pt)
        elif op == "Do" and operands and xobjs:
            name = str(operands[0])
            if name in xobjs:
                xo = xobjs[name].get_object()
                if str(xo.get("/Subtype", "")) == "/Form":
                    mat = tuple(float(v) for v in xo.get("/Matrix", [1, 0, 0, 1, 0, 0]))
                    sub_ctm = _mat_mul(mat, ctm)
                    sub_res = xo.get("/Resources", resources)
                    if hasattr(sub_res, "get_object"):
                        sub_res = sub_res.get_object()
                    strokes.extend(_measure_pdf_strokes(xo, reader, sub_res, sub_ctm))
    return strokes


def _inspect_pdf(path: Path, profile: Profile) -> dict:
    reader = PdfReader(str(path))
    page = reader.pages[0]
    box = page.mediabox
    width_mm = float(box.width) * PT_TO_MM
    height_mm = float(box.height) * PT_TO_MM

    res = page.get("/Resources")
    fonts = _collect_pdf_fonts(res)
    has_type3 = any(sub == "/Type3" for sub, _ in fonts)
    font_families = [_normalize_font(bf) for _, bf in fonts if bf]

    contents = page.get_contents()
    strokes = _measure_pdf_strokes(contents, reader, res) if contents is not None else []

    text_sizes: list[float] = []
    non_panel_sizes: list[float] = []
    text_chunks: list[str] = []

    def visitor(text, cm, tm, font_dict, font_size):
        s = text.strip()
        if not s:
            return
        text_chunks.append(s)
        a1, b1, c1, d1 = float(cm[0]), float(cm[1]), float(cm[2]), float(cm[3])
        a2, b2, c2, d2 = float(tm[0]), float(tm[1]), float(tm[2]), float(tm[3])
        yx = c2 * a1 + d2 * c1
        yy = c2 * b1 + d2 * d1
        scale = math.hypot(yx, yy)
        pt = scale * (abs(float(font_size)) if font_size else 1.0)
        if pt <= 0:
            return
        basefont = str(font_dict.get("/BaseFont", "")) if font_dict else ""
        is_bold = "bold" in basefont.lower()
        text_sizes.append(pt)
        if not _is_panel_letter(s, pt, is_bold, profile):
            non_panel_sizes.append(pt)

    page.extract_text(visitor_text=visitor)
    return {
        "kind": "vector",
        "width_mm": width_mm,
        "height_mm": height_mm,
        "has_type3": has_type3,
        "font_families": font_families,
        "editable_text": bool(text_chunks),
        "text_sizes": text_sizes,
        "non_panel_sizes": non_panel_sizes,
        "min_line_pt": min(strokes) if strokes else None,
        "dpi": None,
        "size_px": None,
    }


def _parse_len_mm(raw: str | None) -> float | None:
    if not raw:
        return None
    m = re.match(r"^\s*([+-]?\d+(?:\.\d+)?)\s*([a-zA-Z%]*)\s*$", raw)
    if not m:
        return None
    val = float(m.group(1))
    unit = m.group(2).lower()
    if unit not in _SVG_UNITS_MM:
        return None
    return val * _SVG_UNITS_MM[unit]


def _parse_len_pt(raw: str | None, scale: float = 1.0) -> float | None:
    if not raw:
        return None
    m = re.match(r"^\s*([+-]?\d+(?:\.\d+)?)\s*([a-zA-Z]*)\s*$", raw)
    if not m:
        return None
    val = float(m.group(1))
    unit = m.group(2).lower()
    if unit == "pt":
        return val * scale
    if unit in ("", "px"):
        return val * 0.75 * scale
    if unit in _SVG_UNITS_MM:
        return val * _SVG_UNITS_MM[unit] / PT_TO_MM * scale
    return None


def _svg_transform_scale(attr: str | None) -> float:
    if not attr:
        return 1.0
    scale = 1.0
    for m in re.finditer(r"(scale|matrix)\(([^)]+)\)", attr):
        kind = m.group(1)
        nums = [float(x) for x in re.split(r"[\s,]+", m.group(2).strip()) if x]
        if kind == "scale" and nums:
            scale *= abs(nums[0])
        elif kind == "matrix" and len(nums) >= 4:
            scale *= math.hypot(nums[2], nums[3])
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


def _inspect_svg(path: Path, profile: Profile) -> dict:
    root = lxml.etree.parse(str(path)).getroot()
    width_mm = _parse_len_mm(root.get("width"))
    height_mm = _parse_len_mm(root.get("height"))
    viewbox = root.get("viewBox")
    root_scale = 1.0
    if width_mm and viewbox:
        parts = [float(x) for x in re.split(r"[\s,]+", viewbox.strip()) if x]
        if len(parts) == 4 and parts[2] > 0:
            root_scale = (width_mm / PT_TO_MM) / parts[2]

    text_sizes: list[float] = []
    non_panel_sizes: list[float] = []
    line_widths: list[float] = []
    font_families: list[str] = []
    text_count = 0

    def walk(elem, cum_scale: float):
        nonlocal text_count
        s_here = cum_scale * _svg_transform_scale(elem.get("transform"))
        tag = lxml.etree.QName(elem).localname
        style = _parse_style_dict(elem.get("style"))

        sw = elem.get("stroke-width") or style.get("stroke-width")
        stroke = elem.get("stroke") or style.get("stroke")
        if sw and stroke != "none":
            lw = _parse_len_pt(sw, s_here)
            if lw is not None and lw > 0:
                line_widths.append(lw)

        if tag == "text":
            text_count += 1
            txt = "".join(elem.itertext()).strip()
            fsize = elem.get("font-size") or style.get("font-size")
            ffam = elem.get("font-family") or style.get("font-family")
            fweight = (elem.get("font-weight") or style.get("font-weight") or "").lower()
            if "font" in style:
                m_sz = re.search(r"(?:^|\s)(\d+(?:\.\d+)?)\s*(pt|px|mm|cm|in)\b", style["font"], re.I)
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
            if ffam:
                first_fam = ffam.split(",")[0].strip().strip("'\"")
                if first_fam:
                    font_families.append(first_fam)
            pt = _parse_len_pt(fsize, s_here)
            if pt is not None and pt > 0 and txt:
                text_sizes.append(pt)
                is_bold = fweight in {"bold", "700", "800", "900"}
                if not _is_panel_letter(txt, pt, is_bold, profile):
                    non_panel_sizes.append(pt)

        for child in elem:
            walk(child, s_here)

    walk(root, root_scale)
    return {
        "kind": "vector",
        "width_mm": width_mm,
        "height_mm": height_mm,
        "has_type3": False,
        "font_families": font_families,
        "editable_text": text_count > 0,
        "text_sizes": text_sizes,
        "non_panel_sizes": non_panel_sizes,
        "min_line_pt": min(line_widths) if line_widths else None,
        "dpi": None,
        "size_px": None,
    }


def _inspect_eps(path: Path) -> dict:
    head = path.read_text(encoding="latin1", errors="ignore")[:8192]
    m = re.search(r"%%(?:HiRes)?BoundingBox:\s*([+-]?\d+(?:\.\d+)?)\s+([+-]?\d+(?:\.\d+)?)\s+([+-]?\d+(?:\.\d+)?)\s+([+-]?\d+(?:\.\d+)?)", head)
    w_mm = (float(m.group(3)) - float(m.group(1))) * PT_TO_MM if m else None
    h_mm = (float(m.group(4)) - float(m.group(2))) * PT_TO_MM if m else None
    return {
        "kind": "eps",
        "width_mm": w_mm,
        "height_mm": h_mm,
        "has_type3": False,
        "font_families": [],
        "editable_text": None,
        "text_sizes": [],
        "non_panel_sizes": [],
        "min_line_pt": None,
        "dpi": None,
        "size_px": None,
    }


def _inspect_raster(path: Path) -> dict:
    with Image.open(path) as im:
        dpi_info = im.info.get("dpi")
        dpi = float(dpi_info[0]) if dpi_info and dpi_info[0] else None
        if dpi is None and hasattr(im, "tag_v2"):
            xres = im.tag_v2.get(282)
            if xres:
                dpi = float(xres)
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
        "text_sizes": [],
        "non_panel_sizes": [],
        "min_line_pt": None,
        "dpi": dpi,
        "size_px": (w_px, h_px),
    }


def check(
    path: Path,
    profile: Profile,
    width: str = "single",
    colors: list[str] | None = None,
) -> Report:
    """Measure an exported figure file against a journal profile."""
    path = Path(path)
    ext = path.suffix.lower().lstrip(".")
    findings: list[Finding] = []

    # 1. format.accepted
    if ext in set(profile.rejected_formats):
        findings.append(Finding("format.accepted", "fail", ext, profile.formats, f"Format '{ext}' is rejected by {profile.name}."))
    elif profile.formats and ext not in set(profile.formats):
        findings.append(Finding("format.accepted", "warn", ext, profile.formats, f"Format '{ext}' is outside preferred formats {profile.formats}."))
    else:
        findings.append(Finding("format.accepted", "ok", ext, profile.formats, f"Format '{ext}' accepted."))

    # Inspect file contents
    if ext == "pdf":
        info = _inspect_pdf(path, profile)
    elif ext == "svg":
        info = _inspect_svg(path, profile)
    elif ext == "eps":
        info = _inspect_eps(path)
    elif ext in {"png", "jpg", "jpeg", "tiff", "tif"}:
        info = _inspect_raster(path)
    else:
        info = {"kind": "other", "width_mm": None, "height_mm": None, "has_type3": False,
                "font_families": [], "editable_text": None, "text_sizes": [], "non_panel_sizes": [],
                "min_line_pt": None, "dpi": None, "size_px": None}

    # 2. size.width
    if width == "graphical_abstract" and profile.graphical_abstract_px and info["size_px"]:
        req_w_px, req_h_px = profile.graphical_abstract_px
        w_px, h_px = info["size_px"]
        ok_ga = w_px >= req_w_px and h_px >= req_h_px
        findings.append(
            Finding("size.width", "ok" if ok_ga else "fail", info["size_px"], profile.graphical_abstract_px,
                    "Graphical abstract dimensions meet minimum." if ok_ga else f"GA {info['size_px']} < {profile.graphical_abstract_px} px.")
        )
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
            Finding("text.editable", "ok" if info["editable_text"] else "fail", info["editable_text"], True,
                    "Editable text present." if info["editable_text"] else "No editable text elements found.")
        )
        findings.append(
            Finding("font.type3", "fail" if info["has_type3"] else "ok", info["has_type3"], False,
                    "Type 3 bitmap font detected." if info["has_type3"] else "No Type 3 fonts.")
        )
        bad_fonts = [f for f in info["font_families"] if not _font_allowed(f, profile.fonts)]
        if bad_fonts and all(_normalize_font(f) == "arimo" for f in bad_fonts) and any(_normalize_font(p) in {"arial", "helvetica"} for p in profile.fonts):
            findings.append(Finding("font.family", "warn", info["font_families"], profile.fonts, "Using metric-compatible Arimo fallback for Arial/Helvetica."))
        else:
            findings.append(
                Finding("font.family", "fail" if bad_fonts else "ok", info["font_families"], profile.fonts,
                        f"Disallowed font(s): {bad_fonts}" if bad_fonts else "Font families match profile.")
            )

        lo, hi = profile.text_pt
        sizes = info["text_sizes"]
        min_sz = min(sizes) if sizes else None
        if min_sz is None:
            findings.append(Finding("text.min", "no-rule", None, lo, "No text elements measured."))
        elif min_sz + 0.1 < lo:
            findings.append(Finding("text.min", "fail", round(min_sz, 2), lo, f"Smallest text {min_sz:.2f} pt < {lo} pt."))
        else:
            findings.append(Finding("text.min", "ok", round(min_sz, 2), lo, "Minimum text size ok."))

        non_panel = info["non_panel_sizes"]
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
    elif info["min_line_pt"] + 0.02 >= profile.min_line_pt:
        findings.append(Finding("line.min", "ok", round(info["min_line_pt"], 2), profile.min_line_pt, "Line weight ok."))
    else:
        findings.append(Finding("line.min", "fail", round(info["min_line_pt"], 2), profile.min_line_pt, f"Line {info['min_line_pt']:.2f} pt < {profile.min_line_pt} pt."))

    # 9. raster.dpi (nature-extended specifies maximum 300 dpi; others specify minimum)
    is_max_dpi = any("resolution above" in f.lower() for f in profile.forbids)
    req_dpi = profile.raster_dpi.get("photo") or profile.raster_dpi.get("mixed")
    if info["kind"] != "raster" or req_dpi is None:
        findings.append(Finding("raster.dpi", "no-rule", info["dpi"], req_dpi, "No raster DPI rule applicable."))
    elif info["dpi"] is None:
        findings.append(Finding("raster.dpi", "fail", None, req_dpi, "Missing DPI metadata."))
    elif is_max_dpi:
        ok_dpi = info["dpi"] <= req_dpi + 1.0
        findings.append(Finding("raster.dpi", "ok" if ok_dpi else "fail", round(info["dpi"], 1), f"<= {req_dpi}",
                                "Raster DPI within maximum." if ok_dpi else f"DPI {info['dpi']:.1f} exceeds max {req_dpi}."))
    elif info["dpi"] + 1.0 < req_dpi:
        findings.append(Finding("raster.dpi", "fail", round(info["dpi"], 1), req_dpi, f"DPI {info['dpi']:.1f} < {req_dpi}."))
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
            Finding("colour.cvd", "ok" if pa.min_delta_e >= 10.0 else "fail", round(pa.min_delta_e, 2), 10.0,
                    "Palette passes CVD ΔE2000 >= 10." if pa.min_delta_e >= 10.0 else f"Palette CVD ΔE2000 {pa.min_delta_e:.2f} < 10.")
        )
        if profile.grayscale_required:
            findings.append(
                Finding("colour.grayscale", "ok" if pa.min_delta_l >= 15.0 else "fail", round(pa.min_delta_l, 2), 15.0,
                        "Grayscale ΔL* >= 15." if pa.min_delta_l >= 15.0 else f"Grayscale ΔL* {pa.min_delta_l:.2f} < 15.")
            )
        else:
            findings.append(Finding("colour.grayscale", "no-rule", round(pa.min_delta_l, 2), None, f"Grayscale not required by {profile.name}."))
    else:
        findings.append(Finding("colour.cvd", "no-rule", None, 10.0, "No palette supplied."))
        findings.append(Finding("colour.grayscale", "no-rule", None, 15.0 if profile.grayscale_required else None, "No palette supplied."))

    # 13. glyph.missing (check dotted stems and report no-rule when no sidecar exists)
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

    passed = all(f.level != "fail" for f in findings)
    return Report(findings=findings, passed=passed)


def _best_width_key(path: Path, profile: Profile) -> str:
    if not profile.widths_mm:
        return "single"
    ext = path.suffix.lower().lstrip(".")
    measured_w: float | None = None
    if ext == "pdf":
        measured_w = _inspect_pdf(path, profile)["width_mm"]
    elif ext == "svg":
        measured_w = _inspect_svg(path, profile)["width_mm"]
    elif ext == "eps":
        measured_w = _inspect_eps(path)["width_mm"]
    elif ext in {"png", "jpg", "jpeg", "tiff", "tif"}:
        measured_w = _inspect_raster(path)["width_mm"]
    if measured_w is None:
        return next(iter(profile.widths_mm))
    return min(profile.widths_mm, key=lambda k: abs(profile.widths_mm[k] - measured_w))


def match(path: Path, colors: list[str] | None = None) -> dict[str, Report]:
    """Check path against all verified ('read') journal profiles."""
    path = Path(path)
    results: dict[str, Report] = {}
    for name in list_profiles(status="read"):
        prof = load_profile(name)
        width_key = _best_width_key(path, prof)
        results[name] = check(path, prof, width=width_key, colors=colors)
    return results
