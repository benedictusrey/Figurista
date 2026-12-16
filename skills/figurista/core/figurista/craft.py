"""Publication-grade visual engineering primitives for Figurista (deterministic, numpy/matplotlib/Pillow only)."""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
from PIL import Image, ImageDraw, ImageFont

from figurista.palette import Ink, _CVD_MATRICES, _linear_to_srgb, _srgb_to_linear
from figurista.style import INK_MUTED, INK_PRIMARY, INK_SPINE

_TYPO_SUBS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"(\b\d+(?:\.\d+)?\s*)um2\b"), "\\1\u00b5m\u00b2"),
    (re.compile(r"\(um2\)"), "(\u00b5m\u00b2)"),
    (re.compile(r"(\b\d+(?:\.\d+)?\s*)um\b"), "\\1\u00b5m"),
    (re.compile(r"\(um\)"), "(\u00b5m)"),
    (re.compile(r"-log10\(", re.IGNORECASE), lambda _m: r"$-\mathrm{log}_{10}$("),
    (re.compile(r"\blog10\b", re.IGNORECASE), lambda _m: r"$\mathrm{log}_{10}$"),
    (re.compile(r"->"), "\u2192"),
    (re.compile(r"(\b\d+)\s+x\s+(\d+\b)"), "\\1 \u00d7 \\2"),
]


def typo(text: str) -> str:
    """Normalize common ASCII scientific leaks into clean publication typography."""
    out = text
    for pat, repl in _TYPO_SUBS:
        out = pat.sub(repl, out)
    return out


def range_frame(
    ax,
    x_bounds: tuple[float, float] | None = None,
    y_bounds: tuple[float, float] | None = None,
) -> None:
    """Trim visible bottom and left spines cleanly to data bounds (Tufte / eLife range frame)."""
    if x_bounds is not None and "bottom" in ax.spines:
        ax.spines["bottom"].set_bounds(float(x_bounds[0]), float(x_bounds[1]))
    if y_bounds is not None and "left" in ax.spines:
        ax.spines["left"].set_bounds(float(y_bounds[0]), float(y_bounds[1]))


def inline_top_unit(ax, unit: str, fmt: str = "{:g}") -> None:
    """Attach unit directly to top visible y-tick label so a rotated y-axis title is unnecessary."""
    ticks = [t for t in ax.get_yticks() if ax.get_ylim()[0] - 1e-9 <= t <= ax.get_ylim()[1] + 1e-9]
    if not ticks:
        return
    ax.set_yticks(ticks)
    labels = [fmt.format(t).replace("-", "\u2212") for t in ticks]
    labels[-1] = f"{labels[-1]} {unit}"
    ax.set_yticklabels(labels)


def _silverman_kde(vals: np.ndarray, grid: np.ndarray) -> np.ndarray:
    n = len(vals)
    if n < 2:
        return np.zeros_like(grid)
    sd = float(np.std(vals, ddof=1))
    iqr = float(np.percentile(vals, 75) - np.percentile(vals, 25))
    scale = min(sd, iqr / 1.34) if iqr > 0 else sd
    bw = max(0.9 * max(scale, 1e-6) * (n ** -0.2), (float(vals.max() - vals.min()) or 1.0) * 0.04)
    diffs = (grid[:, None] - vals[None, :]) / bw
    dens = np.exp(-0.5 * diffs * diffs).mean(axis=1) / (bw * np.sqrt(2.0 * np.pi))
    peak = float(dens.max())
    return dens / peak if peak > 0 else dens


def _beeswarm_offsets(vals: np.ndarray, spread: float) -> np.ndarray:
    """Deterministic rank-folded density-binned horizontal jitter around zero."""
    n = len(vals)
    if n <= 1:
        return np.zeros(n)
    order = np.argsort(vals, kind="mergesort")
    sorted_v = vals[order]
    span = max(float(sorted_v[-1] - sorted_v[0]), 1e-9)
    n_bins = max(8, min(28, n // 3))
    bins = np.floor((sorted_v - sorted_v[0]) / span * (n_bins - 1)).astype(int)
    raw_offsets = np.zeros(n)
    for b in np.unique(bins):
        idx = np.where(bins == b)[0]
        k = len(idx)
        for rank, pos in enumerate(idx):
            signed = ((rank + 1) // 2) * (1 if rank % 2 == 0 else -1)
            raw_offsets[pos] = signed / max(1, (k + 1) / 2)
    out = np.zeros(n)
    out[order] = np.clip(raw_offsets, -1.0, 1.0) * spread
    return out


def raincloud(
    ax,
    groups: list[np.ndarray],
    positions: list[float],
    inks: list[Ink],
    *,
    width: float = 0.34,
    summary: str = "mean_sd",
    orientation: str = "vertical",
    point_size: float = 11.0,
) -> None:
    """Draw half-KDE cloud + deterministic beeswarm + white-haloed summary diamond & interval bar."""
    for vals_in, pos, ink in zip(groups, positions, inks):
        vals = np.asarray(vals_in, dtype=float)
        vals = vals[np.isfinite(vals)]
        if len(vals) == 0:
            continue
        pad = max(float(vals.std(ddof=1)) * 0.6 if len(vals) > 1 else 0.5, 1e-3)
        grid = np.linspace(float(vals.min()) - pad, float(vals.max()) + pad, 120)
        dens = _silverman_kde(vals, grid)

        offsets = -0.05 * width - np.abs(_beeswarm_offsets(vals, width * 0.68))
        cloud_x = pos + 0.06 * width + dens * (width * 0.88)

        if summary == "median_iqr":
            center = float(np.median(vals))
            lo, hi = float(np.percentile(vals, 25)), float(np.percentile(vals, 75))
        else:
            center = float(vals.mean())
            sd = float(vals.std(ddof=1)) if len(vals) > 1 else 0.0
            lo, hi = center - sd, center + sd

        if orientation == "horizontal":
            ax.fill_between(grid, pos + 0.06 * width, cloud_x, color=ink.fill, alpha=0.22, linewidth=0, zorder=2)
            ax.plot(grid, cloud_x, color=ink.stroke, linewidth=0.95, zorder=3)
            ax.scatter(vals, pos + offsets, color=ink.fill, edgecolor="white", linewidth=0.4, marker=ink.marker, s=point_size, alpha=0.82, zorder=4)
            ax.plot([lo, hi], [pos, pos], color="white", linewidth=2.8, solid_capstyle="round", zorder=5)
            ax.plot([lo, hi], [pos, pos], color=INK_PRIMARY, linewidth=1.45, solid_capstyle="round", zorder=6)
            ax.scatter([center], [pos], color=ink.stroke, edgecolor="white", linewidth=0.9, marker="D", s=28, zorder=7)
        else:
            ax.fill_betweenx(grid, pos + 0.06 * width, cloud_x, color=ink.fill, alpha=0.22, linewidth=0, zorder=2)
            ax.plot(cloud_x, grid, color=ink.stroke, linewidth=0.95, zorder=3)
            ax.scatter(pos + offsets, vals, color=ink.fill, edgecolor="white", linewidth=0.4, marker=ink.marker, s=point_size, alpha=0.82, zorder=4)
            ax.plot([pos, pos], [lo, hi], color="white", linewidth=2.8, solid_capstyle="round", zorder=5)
            ax.plot([pos, pos], [lo, hi], color=INK_PRIMARY, linewidth=1.45, solid_capstyle="round", zorder=6)
            ax.scatter([pos], [center], color=ink.stroke, edgecolor="white", linewidth=0.9, marker="D", s=28, zorder=7)


def direct_labels(
    ax,
    x_end: float,
    entries: list[tuple[float, str, str]],
    *,
    min_sep: float | None = None,
    x_pad_frac: float = 0.03,
    fontsize: float = 7.0,
    fontweight: str = "bold",
    elbow: bool = True,
    colored_text: bool = True,
) -> list[tuple[float, str]]:
    """De-conflict right-hand endpoint labels via OWID iterative relaxation + 3-segment elbow lines."""
    if not entries:
        return []
    ymin, ymax = ax.get_ylim()
    xmin, xmax = ax.get_xlim()
    yspan = max(abs(ymax - ymin), 1e-6)
    xspan = max(abs(xmax - xmin), 1e-6)
    sep = float(min_sep) if min_sep is not None else yspan * 0.065

    sorted_items = sorted([(float(y), str(lbl), str(col)) for y, lbl, col in entries], key=lambda t: t[0])
    adj = [item[0] for item in sorted_items]
    for _ in range(40):
        moved = False
        for i in range(1, len(adj)):
            gap = adj[i] - adj[i - 1]
            if gap < sep:
                push = 0.5 * (sep - gap)
                adj[i - 1] -= push
                adj[i] += push
                moved = True
        if adj[0] < ymin + 0.02 * yspan:
            shift = (ymin + 0.02 * yspan) - adj[0]
            adj = [v + shift for v in adj]
        if adj[-1] > ymax - 0.02 * yspan:
            shift = adj[-1] - (ymax - 0.02 * yspan)
            adj = [v - shift for v in adj]
            for i in range(len(adj) - 2, -1, -1):
                if adj[i + 1] - adj[i] < sep:
                    adj[i] = adj[i + 1] - sep
        if not moved:
            break

    x_gap = x_pad_frac * xspan
    x_mid = x_end + 0.42 * x_gap
    x_txt = x_end + (1.15 * x_gap if not colored_text else x_gap)
    placed: list[tuple[float, str]] = []
    for (y_orig, label, color), y_adj in zip(sorted_items, adj):
        if elbow:
            ax.plot([x_end, x_mid, x_txt - 0.25 * x_gap], [y_orig, y_orig, y_adj], color=color, lw=0.75, alpha=0.65, clip_on=False)
        if not colored_text:
            ax.scatter([x_txt - 0.14 * x_gap], [y_adj], color=color, s=16, zorder=6, clip_on=False)
            txt_color = INK_PRIMARY
        else:
            txt_color = color
        ax.text(x_txt, y_adj, label, color=txt_color, fontsize=fontsize, fontweight=fontweight, va="center", ha="left", clip_on=False)
        placed.append((y_adj, label))
    return placed


def callout_label(
    ax,
    x: float,
    y: float,
    text: str,
    dx_pt: float,
    dy_pt: float,
    *,
    color: str = INK_PRIMARY,
    fontsize: float = 6.5,
    fontweight: str = "normal",
    ha: str | None = None,
):
    """Attach a crisp point-offset annotation with a hairline leader to (x, y)."""
    align = ha or ("left" if dx_pt >= 0 else "right")
    return ax.annotate(
        text,
        xy=(x, y),
        xytext=(dx_pt, dy_pt),
        textcoords="offset points",
        ha=align,
        va="center",
        color=color,
        fontsize=fontsize,
        fontweight=fontweight,
        arrowprops={"arrowstyle": "-", "color": INK_MUTED, "lw": 0.6, "shrinkA": 2, "shrinkB": 2},
    )


def regime_band(
    ax,
    x0: float,
    x1: float,
    *,
    label: str | None = None,
    color: str = "#5c0d43",
    alpha: float = 0.055,
    text_color: str | None = None,
    fontsize: float = 6.5,
    y_frac: float = 0.96,
) -> None:
    """Shade an analytical regime or reference band (e.g. baseline 1951-80 or post-reform)."""
    ax.axvspan(x0, x1, color=color, alpha=alpha, lw=0, zorder=0)
    if label:
        ax.text(
            0.5 * (x0 + x1),
            y_frac,
            label,
            transform=ax.get_xaxis_transform(),
            ha="center",
            va="top",
            fontsize=fontsize,
            color=text_color or INK_MUTED,
            fontweight="bold",
        )


def sig_bracket(
    ax,
    x1: float,
    x2: float,
    y: float,
    text: str,
    *,
    height: float | None = None,
    fontsize: float = 6.5,
) -> None:
    """Draw a clean orthogonal significance bracket with exact statistical text."""
    ymin, ymax = ax.get_ylim()
    h = height if height is not None else 0.03 * max(abs(ymax - ymin), 1e-6)
    ax.plot([x1, x1, x2, x2], [y - h, y, y, y - h], color=INK_PRIMARY, lw=0.75, clip_on=False)
    ax.text(0.5 * (x1 + x2), y + 0.25 * h, text, ha="center", va="bottom", fontsize=fontsize, color=INK_PRIMARY)


def editorial_header(
    fig,
    title: str,
    subtitle: str | None = None,
    *,
    accent: str = "#5c0d43",
    rule: bool = True,
    title_pt: float = 8.0,
    sub_pt: float = 7.0,
    left: float = 0.03,
    top_rect: float = 0.85,
) -> None:
    """Place left-aligned declarative title, deck subtitle, and top accent rule, reserving layout headroom."""
    le = fig.get_layout_engine()
    if le is not None and hasattr(le, "set"):
        cur = getattr(le, "_params", {}).get("rect", (0.0, 0.0, 1.0, 1.0)) if hasattr(le, "_params") else (0.0, 0.0, 1.0, 1.0)
        y0 = max(float(cur[1]), 0.04)
        y_top = min(1.0, 0.04 + top_rect)
        if y_top > y0 + 0.1:
            le.set(rect=(0.0, y0, 1.0, y_top - y0))
    if rule:
        fig.add_artist(
            Line2D(
                [left, left + 0.07],
                [0.985, 0.985],
                transform=fig.transFigure,
                color=accent,
                linewidth=2.2,
                solid_capstyle="butt",
            )
        )
    fig.text(left, 0.96, title, fontsize=title_pt, fontweight="bold", color=INK_PRIMARY, ha="left", va="top")
    if subtitle:
        fig.text(left, 0.915, subtitle, fontsize=sub_pt, color=INK_MUTED, ha="left", va="top")


def source_footer(fig, text: str, *, left: float = 0.03, fontsize: float = 6.0) -> None:
    """Add an unobtrusive provenance/methodology footer along the bottom figure margin."""
    le = fig.get_layout_engine()
    if le is not None and hasattr(le, "set"):
        cur = getattr(le, "_params", {}).get("rect", (0.0, 0.0, 1.0, 1.0)) if hasattr(le, "_params") else (0.0, 0.0, 1.0, 1.0)
        y0 = max(float(cur[1]), 0.055)
        y_top = float(cur[1]) + float(cur[3])
        if y_top > y0 + 0.1:
            le.set(rect=(0.0, y0, 1.0, y_top - y0))
    fig.text(left, 0.015, text, fontsize=fontsize, color=INK_MUTED, ha="left", va="bottom")


def flow_box(
    ax,
    cx: float,
    cy: float,
    w: float,
    h: float,
    title: str,
    body: str | None = None,
    *,
    facecolor: str = "#f8f9fa",
    edgecolor: str = "#cbd5e1",
    accent: str | None = None,
    title_color: str = INK_PRIMARY,
    body_color: str = INK_MUTED,
    title_pt: float = 8.0,
    body_pt: float = 7.0,
    lw: float = 0.9,
) -> tuple[float, float, float, float]:
    """Draw a sleek zero-pad card returning exact outer bounds (x0, y0, x1, y1) for flush arrows."""
    x0, y0 = cx - 0.5 * w, cy - 0.5 * h
    x1, y1 = cx + 0.5 * w, cy + 0.5 * h
    rr = min(0.08 * min(w, h), 0.14)
    patch = FancyBboxPatch(
        (x0, y0),
        w,
        h,
        boxstyle=f"round,pad=0.0,rounding_size={rr}",
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=lw,
        zorder=2,
    )
    ax.add_patch(patch)
    if accent:
        bar_w = min(0.035 * w, 0.08)
        ax.add_patch(Rectangle((x0, y0 + 0.06 * h), bar_w, 0.88 * h, facecolor=accent, edgecolor="none", zorder=3))
    if body:
        ax.text(cx, cy + 0.16 * h, title, ha="center", va="center", fontsize=title_pt, fontweight="bold", color=title_color, zorder=4)
        ax.text(cx, cy - 0.18 * h, body, ha="center", va="center", fontsize=body_pt, color=body_color, zorder=4)
    else:
        ax.text(cx, cy, title, ha="center", va="center", fontsize=title_pt, fontweight="bold", color=title_color, zorder=4)
    return (x0, y0, x1, y1)


def flow_arrow(
    ax,
    p1: tuple[float, float],
    p2: tuple[float, float],
    *,
    color: str = INK_SPINE,
    lw: float = 1.0,
    mutation_scale: float = 9.0,
) -> None:
    """Connect exact outer box border points with zero wall penetration."""
    arrow = FancyArrowPatch(
        p1,
        p2,
        arrowstyle="-|>",
        mutation_scale=mutation_scale,
        linewidth=lw,
        color=color,
        shrinkA=0.0,
        shrinkB=0.0,
        zorder=5,
    )
    ax.add_patch(arrow)


def contact_sheet(image_path: Path, out_path: Path) -> Path:
    """Generate a 3-panel Original | Grayscale | Deuteranopia verification strip."""
    image_path = Path(image_path)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(image_path) as im:
        rgb = im.convert("RGB")
        w, h = rgb.size
        arr = np.asarray(rgb, dtype=float) / 255.0

    lin = _srgb_to_linear(arr)
    lum = 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]
    gray_srgb = (_linear_to_srgb(np.stack([lum, lum, lum], axis=-1)) * 255.0).round().astype(np.uint8)
    deut_lin = lin @ _CVD_MATRICES["deutan"].T
    deut_srgb = (_linear_to_srgb(deut_lin) * 255.0).round().astype(np.uint8)

    bar_h = max(28, int(round(h * 0.07)))
    sheet = Image.new("RGB", (w * 3, h + bar_h), (255, 255, 255))
    sheet.paste(rgb, (0, bar_h))
    sheet.paste(Image.fromarray(gray_srgb), (w, bar_h))
    sheet.paste(Image.fromarray(deut_srgb), (w * 2, bar_h))

    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("arial.ttf", max(12, int(bar_h * 0.48)))
    except OSError:
        font = ImageFont.load_default()
    for idx, label in enumerate(("Original", "Grayscale (BT.709)", "Deuteranopia (Machado 2009)")):
        x = idx * w + 12
        draw.text((x, max(4, (bar_h - int(bar_h * 0.5)) // 2)), label, fill=(24, 28, 36), font=font)
    for div_x in (w, w * 2):
        draw.line([(div_x, 0), (div_x, h + bar_h)], fill=(203, 213, 225), width=2)

    sheet.save(out_path, format="PNG")
    return out_path
