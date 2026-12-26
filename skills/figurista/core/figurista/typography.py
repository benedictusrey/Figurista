"""Typography, micro-copy, glyph measurement, and automatic table-layout engine for Figurista."""
from __future__ import annotations

import math
import re
from typing import Callable

import matplotlib
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath

from figurista.profiles import Profile

_MATH_SPLIT_RE = re.compile(r"(\$[^$]+\$)")
_NUM_CELL_RE = re.compile(r"^[\s\u2212\-+]?(?:\d+(?:,\d{3})*(?:\.\d+)?|\.\d+)(?:\s*[%a-zA-Zµ°]+|\s*\([^)]*\))?\s*$")

_PROSE_SUBS: list[tuple[re.Pattern[str], str | Callable[[re.Match[str]], str]]] = [
    (re.compile(r"(\b\d+(?:\.\d+)?\s*)um2\b"), "\\1\u00b5m\u00b2"),
    (re.compile(r"\(um2\)"), "(\u00b5m\u00b2)"),
    (re.compile(r"(\b\d+(?:\.\d+)?\s*)um\b"), "\\1\u00b5m"),
    (re.compile(r"\(um\)"), "(\u00b5m)"),
    (re.compile(r"\bdegC\b"), "\u00b0C"),
    (re.compile(r"\bR\^2\b"), "R\u00b2"),
    (re.compile(r"\+/-"), "\u00b1"),
    (re.compile(r"<->"), "\u2194"),
    (re.compile(r"->"), "\u2192"),
    (re.compile(r"<="), "\u2264"),
    (re.compile(r">="), "\u2265"),
    (re.compile(r"!="), "\u2260"),
    (re.compile(r"-log10\b", re.IGNORECASE), lambda _m: r"$-\mathrm{log}_{10}$"),
    (re.compile(r"\blog10\b", re.IGNORECASE), lambda _m: r"$\mathrm{log}_{10}$"),
    (re.compile(r"-log2\b", re.IGNORECASE), lambda _m: r"$-\mathrm{log}_2$"),
    (re.compile(r"\blog2\b", re.IGNORECASE), lambda _m: r"$\mathrm{log}_2$"),
    (re.compile(r"(\b\d+(?:\.\d+)?)\s+x\s+(?=\d+(?:\.\d+)?\b)"), "\\1 \u00d7 "),
]
_UNARY_MINUS_RE = re.compile(r"(?<![A-Za-z0-9eE\u2212])-(?=\d)")


def smart_typo(text: str) -> str:
    """Normalize scientific/statistical units, operators, math logs, and unary minus without corrupting $...$ mathtext."""
    if not text:
        return text
    parts = _MATH_SPLIT_RE.split(text)
    out: list[str] = []
    for idx, chunk in enumerate(parts):
        if idx % 2 == 1:
            out.append(chunk)
            continue
        cur = chunk
        for pat, rep in _PROSE_SUBS:
            cur = pat.sub(rep, cur)
        # Re-split in case _PROSE_SUBS introduced new $...$ mathtext tokens before unary minus conversion
        subparts = _MATH_SPLIT_RE.split(cur)
        rebuilt = []
        for s_idx, sub in enumerate(subparts):
            rebuilt.append(sub if s_idx % 2 == 1 else _UNARY_MINUS_RE.sub("\u2212", sub))
        out.append("".join(rebuilt))
    return "".join(out)


def balance_headline(text: str, *, max_chars: int = 48, max_lines: int = 2) -> str:
    """Wrap titles/subtitles with balanced line widths and no orphan widow words on the final line."""
    words = str(text).split()
    if not words:
        return ""
    joined = " ".join(words)
    if len(joined) <= max_chars or max_lines <= 1 or len(words) <= 1:
        return joined

    n = len(words)
    needed_lines = min(max_lines, n, max(2, math.ceil(len(joined) / max(max_chars, 8))))
    target = len(joined) / needed_lines

    def _line_len(i: int, j: int) -> int:
        return sum(len(words[k]) for k in range(i, j)) + (j - i - 1)

    best_cost = float("inf")
    best_lines: list[str] = [joined]

    if needed_lines == 2 or n <= 2:
        for cut in range(1, n):
            l1, l2 = _line_len(0, cut), _line_len(cut, n)
            over = max(0, l1 - max_chars) ** 2 * 4.0 + max(0, l2 - max_chars) ** 2 * 4.0
            balance = (l1 - l2) ** 2
            widow = 2500.0 if (n >= 4 and (n - cut) == 1 and l2 < 12) else 0.0
            cost = over + balance + widow
            if cost < best_cost:
                best_cost = cost
                best_lines = [" ".join(words[:cut]), " ".join(words[cut:])]
        return "\n".join(best_lines)

    # DP for 3+ lines (cleanly bounded by max_lines)
    dp: dict[tuple[int, int], tuple[float, list[str]]] = {(0, 0): (0.0, [])}
    for line_no in range(1, needed_lines + 1):
        for end in range(line_no, n + 1):
            for start in range(line_no - 1, end):
                if (line_no - 1, start) not in dp:
                    continue
                if line_no == needed_lines and end != n:
                    continue
                prev_cost, prev_lines = dp[(line_no - 1, start)]
                ll = _line_len(start, end)
                over = max(0, ll - max_chars) ** 2 * 4.0
                diff = (ll - target) ** 2
                widow = 2500.0 if (line_no == needed_lines and n >= 5 and (end - start) == 1 and ll < 12) else 0.0
                cand = prev_cost + over + diff + widow
                key = (line_no, end)
                if key not in dp or cand < dp[key][0]:
                    dp[key] = (cand, prev_lines + [" ".join(words[start:end])])

    if (needed_lines, n) in dp:
        return "\n".join(dp[(needed_lines, n)][1])
    return joined


def measure_text_px(
    ax,
    text: str,
    fontsize: float,
    fontweight: str = "normal",
    *,
    linespacing: float = 1.25,
) -> tuple[float, float]:
    """Measure exact rendered text (width_px, height_px) using Matplotlib TextPath and figure DPI."""
    if not text or not text.strip():
        return (0.0, 0.0)
    dpi = float(getattr(ax.figure, "dpi", 100.0) or 100.0)
    px_per_pt = dpi / 72.0
    fam = matplotlib.rcParams.get("font.family", ["sans-serif"])
    prop = FontProperties(family=fam, weight=fontweight, size=float(fontsize))
    lines = str(text).splitlines() or [""]
    max_w_pt = 0.0
    line_heights_pt: list[float] = []
    for ln in lines:
        if not ln.strip():
            line_heights_pt.append(float(fontsize))
            continue
        try:
            tp = TextPath((0, 0), ln, prop=prop)
            bb = tp.get_extents()
            max_w_pt = max(max_w_pt, float(bb.width))
            line_heights_pt.append(max(float(bb.height), float(fontsize) * 0.72))
        except Exception:
            max_w_pt = max(max_w_pt, len(ln) * float(fontsize) * 0.56)
            line_heights_pt.append(float(fontsize))
    total_h_pt = line_heights_pt[0] + sum(float(fontsize) * linespacing for _ in line_heights_pt[1:])
    return (max_w_pt * px_per_pt, total_h_pt * px_per_pt)


def ensure_mathtext_floor(fontsize: float, profile: Profile, text: str) -> float:
    """Lift parent font size when text contains mathtext subscripts/superscripts while respecting profile.text_pt[1]."""
    pt = float(fontsize)
    if re.search(r"\$[^$]*[_^][^$]*\$", str(text)):
        floor_pt = float(profile.text_pt[0]) / 0.70
        if profile.text_pt[1] is not None:
            floor_pt = min(floor_pt, float(profile.text_pt[1]))
        return max(pt, floor_pt)
    return pt


def auto_table_layout(
    ax,
    headers: list[str],
    rows: list[list[str]],
    *,
    fontsize: float | None = None,
    min_col_gap_pt: float = 8.0,
    span_x: tuple[float, float] = (0.0, 1.0),
    y_top: float = 0.96,
) -> dict:
    """Compute glyph-verified col_x, col_ha, row_h, and header_drop in axes coordinates with zero column/rule overlap."""
    from figurista.craft import _rc_font_pt

    pt = float(fontsize) if fontsize is not None else _rc_font_pt(fig=ax.figure)
    dpi = float(getattr(ax.figure, "dpi", 100.0) or 100.0)
    px_per_pt = dpi / 72.0
    try:
        ax.figure.canvas.draw()
        ax_bb = ax.get_window_extent(ax.figure.canvas.get_renderer())
        ax_w_px = max(float(ax_bb.width), 40.0)
        ax_h_px = max(float(ax_bb.height), 30.0)
    except Exception:
        pos = ax.get_position()
        ax_w_px = max(float(ax.figure.get_figwidth()) * dpi * max(float(pos.width), 0.05), 40.0)
        ax_h_px = max(float(ax.figure.get_figheight()) * dpi * max(float(pos.height), 0.05), 30.0)

    n_cols = len(headers)
    if n_cols == 0:
        return {"col_x": [], "col_ha": [], "y_top": y_top, "row_h": 0.2, "header_drop": 0.2, "rule_y": y_top - 0.15}

    col_ha: list[str] = []
    col_w_px: list[float] = []
    max_hdr_h_px = 0.0
    max_row_h_px = 0.0

    for c in range(n_cols):
        cells = [str(r[c]) for r in rows if c < len(r) and str(r[c]).strip()]
        if c == 0:
            col_ha.append("left")
        else:
            num_hits = sum(1 for v in cells if _NUM_CELL_RE.match(v))
            col_ha.append("right" if cells and num_hits / len(cells) >= 0.6 else "left")

        hw, hh = measure_text_px(ax, str(headers[c]), pt, fontweight="bold")
        max_hdr_h_px = max(max_hdr_h_px, hh)
        cw = hw
        for v in cells:
            vw, vh = measure_text_px(ax, v, pt, fontweight="normal")
            cw = max(cw, vw)
            max_row_h_px = max(max_row_h_px, vh)
        col_w_px.append(max(cw, pt * px_per_pt * 2.0))

    span_w = max(float(span_x[1]) - float(span_x[0]), 0.05)
    pad_edge = min(0.02 * span_w, 4.0 * px_per_pt / ax_w_px)
    usable_w_frac = max(span_w - 2.0 * pad_edge, 0.5 * span_w)
    usable_w_px = usable_w_frac * ax_w_px
    gap_px = min_col_gap_pt * px_per_pt

    total_need = sum(col_w_px) + gap_px * max(n_cols - 1, 0)
    extra_px = max(0.0, usable_w_px - total_need)
    eff_gap_px = gap_px + (extra_px / max(n_cols - 1, 1) if n_cols > 1 else 0.0)
    scale = (usable_w_px / total_need) if total_need > usable_w_px else 1.0

    col_x: list[float] = []
    cursor_px = 0.0
    for c in range(n_cols):
        w_c = col_w_px[c] * scale
        if c == n_cols - 1 and col_ha[c] == "right":
            x_frac = float(span_x[1]) - pad_edge
        elif col_ha[c] == "right":
            x_frac = float(span_x[0]) + pad_edge + (cursor_px + w_c) / ax_w_px
        else:
            x_frac = float(span_x[0]) + pad_edge + cursor_px / ax_w_px
        col_x.append(round(float(x_frac), 4))
        cursor_px += w_c + eff_gap_px * scale

    hdr_pad_px = max(3.0 * px_per_pt, 0.35 * pt * px_per_pt)
    raw_rule_drop = (max_hdr_h_px + 1.15 * hdr_pad_px) / ax_h_px
    max_rule_drop = max(0.22, min(0.55, float(y_top) - 0.22))
    rule_drop = min(raw_rule_drop, max_rule_drop)
    rule_y = float(y_top) - rule_drop
    header_base_y = rule_y + min((0.65 * hdr_pad_px) / ax_h_px, 0.35 * rule_drop)
    row_gap = min((0.85 * hdr_pad_px) / ax_h_px, max(0.01, (rule_y - 0.04) * 0.15))
    header_drop = rule_drop + row_gap
    n_rows = max(len(rows), 1)
    avail_rows = max(float(y_top) - header_drop - 0.03, 0.08)
    row_h = avail_rows / n_rows

    return {
        "col_x": col_x,
        "col_ha": col_ha,
        "y_top": float(y_top),
        "header_base_y": round(float(header_base_y), 4),
        "row_h": round(float(row_h), 4),
        "header_drop": round(float(header_drop), 4),
        "rule_y": round(float(rule_y), 4),
    }
