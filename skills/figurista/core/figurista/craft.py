"""Publication-grade spatial layout & visual engineering primitives for Figurista."""
from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Callable

import matplotlib
import numpy as np
from matplotlib import font_manager, patheffects
from matplotlib.collections import PathCollection
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
from matplotlib.transforms import ScaledTranslation, blended_transform_factory
from mpl_toolkits.axes_grid1 import make_axes_locatable
from PIL import Image, ImageDraw, ImageFont

from figurista.export import _to_rgb
from figurista.palette import Ink, simulate_rgb
from figurista.profiles import Profile
from figurista.style import (
    INK_MUTED,
    INK_PRIMARY,
    INK_SPINE,
    Z_BAND,
    Z_CI,
    Z_DATA,
    Z_LABEL,
    Z_REF,
    Z_SUMMARY,
)

_TYPO_SUBS: list[tuple[re.Pattern[str], str | Callable[[re.Match[str]], str]]] = [
    (re.compile(r"(\b\d+(?:\.\d+)?\s*)um2\b"), "\\1\u00b5m\u00b2"),
    (re.compile(r"\(um2\)"), "(\u00b5m\u00b2)"),
    (re.compile(r"(\b\d+(?:\.\d+)?\s*)um\b"), "\\1\u00b5m"),
    (re.compile(r"\(um\)"), "(\u00b5m)"),
    (re.compile(r"-log10\b", re.IGNORECASE), lambda _m: r"$-\mathrm{log}_{10}$"),
    (re.compile(r"\blog10\b", re.IGNORECASE), lambda _m: r"$\mathrm{log}_{10}$"),
    (re.compile(r"->"), "\u2192"),
    (re.compile(r"(\b\d+(?:\.\d+)?)\s+x\s+(?=\d+(?:\.\d+)?\b)"), "\\1 \u00d7 "),
]


def _rc_font_pt(delta: float = 0.0, *, floor: float | None = None, ceil: float | None = None, fig=None) -> float:
    """Resolve an active journal-profile-bounded font size from Matplotlib rcParams and figure metadata."""
    raw = matplotlib.rcParams.get("xtick.labelsize", matplotlib.rcParams.get("font.size", 7.0))
    try:
        base = float(raw)
    except (TypeError, ValueError):
        base = float(matplotlib.rcParams.get("font.size", 7.0))
    try:
        lbl_base = float(matplotlib.rcParams.get("axes.labelsize", base))
    except (TypeError, ValueError):
        lbl_base = base
    val = base + delta
    eff_floor = float(floor) if floor is not None else None
    if fig is not None and hasattr(fig, "_figurista_min_pt"):
        prof_min = float(fig._figurista_min_pt)
        eff_floor = prof_min if eff_floor is None else max(eff_floor, prof_min)
    elif eff_floor is not None:
        # When style.figure clamped tick_pt up to profile.text_pt[0], respect that bound.
        eff_floor = max(eff_floor, 2.0 * base - lbl_base)
    if eff_floor is not None:
        val = max(eff_floor, val)
    if ceil is not None:
        val = min(float(ceil), val)
    return float(val)


def wrap_axis_labels(labels: list[str], *, max_chars: int = 18, split_parens: bool = True) -> list[str]:
    """Split long axis labels or parenthetical metadata cleanly into at most 2 balanced lines."""
    out: list[str] = []
    for raw in labels:
        s = " ".join(str(raw).split())
        if not s:
            out.append(s)
            continue
        if split_parens:
            m = re.match(r"^(.*?)\s*(\([^()]+\))$", s)
            if m and (len(s) > max_chars or "(n" in m.group(2).lower() or "sd" in m.group(2).lower() or "base " in m.group(2).lower()):
                main = m.group(1).strip()
                par = m.group(2).strip()
                out.append(f"{main}\n{par}" if main else par)
                continue
        if len(s) <= max_chars:
            out.append(s)
            continue
        words = s.split(" ")
        if len(words) <= 1:
            out.append(s)
            continue
        best_i = 1
        best_score = float("inf")
        for i in range(1, len(words)):
            left = " ".join(words[:i])
            right = " ".join(words[i:])
            score = max(len(left), len(right)) + 0.25 * abs(len(left) - len(right))
            if score < best_score:
                best_score = score
                best_i = i
        out.append(" ".join(words[:best_i]) + "\n" + " ".join(words[best_i:]))
    return out


def set_wrapped_yticks(
    ax,
    positions,
    labels: list[str],
    *,
    max_chars: int = 18,
    split_parens: bool = True,
    secondary_muted: bool = False,
    primary_bold_idx: set[int] | None = None,
    fontsize: float | None = None,
    color: str = INK_PRIMARY,
    muted_color: str = INK_MUTED,
    pad_pt: float = 6.0,
) -> list:
    """Wrap long y-tick labels (with optional two-weight bold primary + muted secondary metadata)."""
    wrapped = wrap_axis_labels([str(l) for l in labels], max_chars=max_chars, split_parens=split_parens)
    pt = float(fontsize) if fontsize is not None else _rc_font_pt()
    pos_list = list(positions)
    ax.set_yticks(pos_list)

    if not secondary_muted:
        ax.set_yticklabels(wrapped, fontsize=pt)
        for idx, tlbl in enumerate(ax.get_yticklabels()):
            tlbl.set_color(color)
            if primary_bold_idx is not None and idx in primary_bold_idx:
                tlbl.set_fontweight("bold")
        return list(ax.get_yticklabels())

    reserve = [" " * max(len(line) for line in w.split("\n")) for w in wrapped]
    sec_pt = max(pt * 0.86, _rc_font_pt(floor=5.0))
    ax.set_yticklabels(reserve, fontsize=pt, alpha=0.0)
    ax._figurista_custom_yticks = True
    blended = blended_transform_factory(ax.transAxes, ax.transData)
    fig = ax.figure
    placed = []
    for idx, (y_val, w) in enumerate(zip(pos_list, wrapped, strict=True)):
        parts = w.split("\n", 1)
        weight = "bold" if (primary_bold_idx is None or idx in primary_bold_idx) else "normal"
        if len(parts) == 2:
            t_top = ax.text(
                0.0,
                float(y_val),
                parts[0],
                transform=blended + ScaledTranslation(-pad_pt / 72.0, 0.8 / 72.0, fig.dpi_scale_trans),
                ha="right",
                va="bottom",
                fontsize=pt,
                fontweight=weight,
                color=color,
                clip_on=False,
                zorder=Z_LABEL,
            )
            t_sub = ax.text(
                0.0,
                float(y_val),
                parts[1],
                transform=blended + ScaledTranslation(-pad_pt / 72.0, -0.6 / 72.0, fig.dpi_scale_trans),
                ha="right",
                va="top",
                fontsize=sec_pt,
                color=muted_color,
                clip_on=False,
                zorder=Z_LABEL,
            )
            t_top._figurista_wrapped_ytick = True
            t_sub._figurista_wrapped_ytick = True
            placed.extend([t_top, t_sub])
        else:
            t_one = ax.text(
                0.0,
                float(y_val),
                parts[0],
                transform=blended + ScaledTranslation(-pad_pt / 72.0, 0.0, fig.dpi_scale_trans),
                ha="right",
                va="center",
                fontsize=pt,
                fontweight=weight,
                color=color,
                clip_on=False,
                zorder=Z_LABEL,
            )
            t_one._figurista_wrapped_ytick = True
            placed.append(t_one)
    return placed


def attach_colorbar(
    ax,
    mappable,
    *,
    size: str = "4.8%",
    pad: float = 0.06,
    label: str = "",
    fontsize: float | None = None,
    ticks: list[float] | None = None,
    outline_lw: float = 0.5,
):
    """Attach a flush height-matched colorbar directly next to an image/heatmap axis."""
    pt = float(fontsize) if fontsize is not None else _rc_font_pt()
    div = make_axes_locatable(ax)
    cax = div.append_axes("right", size=size, pad=pad)
    cb = ax.figure.colorbar(mappable, cax=cax)
    cb.outline.set_linewidth(outline_lw)
    cb.ax.tick_params(labelsize=pt)
    if ticks is not None:
        cb.set_ticks(ticks)
    if label:
        cb.set_label(label, fontsize=pt)
    cax._figurista_colorbar_parent = ax
    return cb, cax


def typo(text: str) -> str:
    """Normalize ASCII scientific leaks into print typography (Arial-safe mathtext for log10)."""
    out = text
    for pat, repl in _TYPO_SUBS:
        out = pat.sub(repl, out)
    return out


def _filter_axis_ticks(axis, bounds: tuple[float, float]) -> None:
    lo, hi = min(bounds), max(bounds)
    ticks = list(axis.get_ticklocs())
    labels = [t.get_text() for t in axis.get_ticklabels()]
    kept_locs: list[float] = []
    kept_lbls: list[str] = []
    dropped = False
    for idx, loc in enumerate(ticks):
        if lo - 1e-6 <= float(loc) <= hi + 1e-6:
            kept_locs.append(float(loc))
            kept_lbls.append(labels[idx] if idx < len(labels) else "")
        else:
            dropped = True
    if dropped and kept_locs:
        if any(kept_lbls):
            axis.set_ticks(kept_locs, labels=kept_lbls)
        else:
            axis.set_ticks(kept_locs)
    elif dropped and not kept_locs:
        axis.set_ticks([])


def range_frame(
    ax,
    x_bounds: tuple[float, float] | str | None = "auto",
    y_bounds: tuple[float, float] | str | None = "auto",
    *,
    clip_ticks: bool = True,
) -> None:
    """Trim visible bottom and left spines cleanly to data bounds without clobbering shared sibling axes."""
    xb = ax.dataLim.intervalx if x_bounds == "auto" else x_bounds
    yb = ax.dataLim.intervaly if y_bounds == "auto" else y_bounds
    if xb is not None and np.all(np.isfinite(xb)) and abs(float(xb[1]) - float(xb[0])) > 0 and "bottom" in ax.spines:
        b = (min(float(xb[0]), float(xb[1])), max(float(xb[0]), float(xb[1])))
        ax.spines["bottom"].set_bounds(*b)
        shared_x = len(ax.get_shared_x_axes().get_siblings(ax)) > 1
        x_lbls_visible = any(tx.get_visible() and tx.get_text().strip() for tx in ax.get_xticklabels())
        if clip_ticks and ax.spines["bottom"].get_visible() and (not shared_x or (ax.xaxis.get_ticks_position() != "none" and x_lbls_visible)):
            _filter_axis_ticks(ax.xaxis, b)
    if yb is not None and np.all(np.isfinite(yb)) and abs(float(yb[1]) - float(yb[0])) > 0 and "left" in ax.spines:
        b = (min(float(yb[0]), float(yb[1])), max(float(yb[0]), float(yb[1])))
        ax.spines["left"].set_bounds(*b)
        shared_y = len(ax.get_shared_y_axes().get_siblings(ax)) > 1
        lbls_visible = any(tx.get_visible() and tx.get_text().strip() for tx in ax.get_yticklabels())
        if clip_ticks and ax.spines["left"].get_visible() and (not shared_y or lbls_visible):
            _filter_axis_ticks(ax.yaxis, b)


def inline_top_unit(ax, unit: str, fmt: str = "{:g}") -> None:
    """Attach unit directly to top y-tick label, safely normalizing -0.0 and inverted limits."""
    y0, y1 = sorted(float(v) for v in ax.get_ylim())
    ticks = [0.0 if abs(float(t)) < 1e-12 else float(t) for t in ax.get_yticks() if y0 - 1e-9 <= float(t) <= y1 + 1e-9]
    if not ticks:
        return
    ax.set_yticks(ticks)
    labels = [fmt.format(0.0 if abs(t) < 1e-12 else t).replace("-", "\u2212") for t in ticks]
    top_idx = int(np.argmin(ticks) if ax.yaxis_inverted() else np.argmax(ticks))
    labels[top_idx] = f"{labels[top_idx]} {unit}"
    ax.set_yticklabels(labels)


def ref_line(
    ax,
    value: float,
    *,
    axis: str = "y",
    span: tuple[float, float] | None = None,
    color: str = "#64748b",
    linestyle: str = "--",
    linewidth: float = 0.85,
    alpha: float = 0.9,
    zorder: float = Z_REF,
):
    """Draw a reference line clipped cleanly to perpendicular spine bounds or explicit span."""
    if axis == "y":
        sp = span or (ax.spines["bottom"].get_bounds() if "bottom" in ax.spines else None) or ax.get_xlim()
        return ax.plot([sp[0], sp[1]], [value, value], color=color, linestyle=linestyle, linewidth=linewidth, alpha=alpha, zorder=zorder, scalex=False, scaley=False)[0]
    sp = span or (ax.spines["left"].get_bounds() if "left" in ax.spines else None) or ax.get_ylim()
    return ax.plot([value, value], [sp[0], sp[1]], color=color, linestyle=linestyle, linewidth=linewidth, alpha=alpha, zorder=zorder, scalex=False, scaley=False)[0]


def halo_text(
    ax,
    x: float,
    y: float,
    text: str,
    *,
    bg: str | None = None,
    halo_lw: float = 2.6,
    zorder: float = Z_LABEL,
    **kwargs,
):
    """Place text with a clean background-matched stroke halo (no harsh white rectangle sticker)."""
    stroke_col = bg if bg is not None else ax.get_facecolor()
    txt = ax.text(x, y, text, zorder=zorder, **kwargs)
    txt.set_path_effects([patheffects.withStroke(linewidth=halo_lw, foreground=stroke_col)])
    return txt


def _silverman_kde(vals: np.ndarray, grid: np.ndarray) -> np.ndarray:
    n = len(vals)
    span = float(vals.max() - vals.min()) if n else 0.0
    if n < 2 or span <= 1e-12:
        return np.zeros_like(grid)
    sd = float(np.std(vals, ddof=1))
    iqr = float(np.percentile(vals, 75) - np.percentile(vals, 25))
    scale = min(sd, iqr / 1.34) if iqr > 0 else sd
    bw = max(0.9 * max(scale, 1e-6) * (n ** -0.2), span * 0.05)
    diffs = (grid[:, None] - vals[None, :]) / bw
    dens = np.exp(-0.5 * diffs * diffs).mean(axis=1) / (bw * np.sqrt(2.0 * np.pi))
    peak = float(dens.max())
    if peak > 0:
        dens = dens / peak
    dens[0] = 0.0
    dens[-1] = 0.0
    return dens


def _beeswarm_offsets(vals: np.ndarray, spread: float) -> np.ndarray:
    """Deterministic one-sided density-binned offsets inside [0.05*spread, spread] (zero duplicate twin stacking)."""
    n = len(vals)
    if n <= 1:
        return np.full(n, 0.25 * spread)
    order = np.argsort(vals, kind="mergesort")
    sorted_v = vals[order]
    span = float(sorted_v[-1] - sorted_v[0])
    n_bins = max(8, min(28, n // 3))
    raw_offsets = np.zeros(n)
    if span <= 1e-12:
        for rank in range(n):
            raw_offsets[rank] = 0.1 + 0.9 * (rank / max(n - 1, 1))
    else:
        bins = np.floor((sorted_v - sorted_v[0]) / span * (n_bins - 1)).astype(int)
        groups = [np.where(bins == b)[0] for b in np.unique(bins)]
        max_k = max(len(g) for g in groups)
        for idx in groups:
            for rank, pos in enumerate(idx):
                raw_offsets[pos] = 0.08 + 0.92 * (rank / max(max_k, 1))
    out = np.zeros(n)
    out[order] = np.clip(raw_offsets, 0.05, 1.0) * spread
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
) -> tuple[float, float]:
    """Draw half-KDE (clipped to [min, max]) + one-sided beeswarm + white-haloed interval; returns (min, max)."""
    if summary not in {"median_iqr", "mean_sd"}:
        raise ValueError(f"Unsupported raincloud summary '{summary}'; expected 'median_iqr' or 'mean_sd'.")
    if orientation not in {"vertical", "horizontal"}:
        raise ValueError(f"Unsupported raincloud orientation '{orientation}'; expected 'vertical' or 'horizontal'.")
    all_min = float("inf")
    all_max = float("-inf")
    for vals_in, pos, ink in zip(groups, positions, inks, strict=True):
        vals = np.asarray(vals_in, dtype=float)
        vals = vals[np.isfinite(vals)]
        if len(vals) == 0:
            continue
        vmin, vmax = float(vals.min()), float(vals.max())
        all_min = min(all_min, vmin)
        all_max = max(all_max, vmax)
        grid = np.linspace(vmin, vmax, 120) if vmax > vmin else np.array([vmin])
        dens = _silverman_kde(vals, grid)

        offsets = -0.05 * width - _beeswarm_offsets(vals, width * 0.72)
        cloud_x = pos + 0.06 * width + dens * (width * 0.88)

        if summary == "median_iqr":
            center = float(np.median(vals))
            lo, hi = float(np.percentile(vals, 25)), float(np.percentile(vals, 75))
        else:
            center = float(vals.mean())
            sd = float(vals.std(ddof=1)) if len(vals) > 1 else 0.0
            lo, hi = center - sd, center + sd

        if orientation == "horizontal":
            if np.any(dens > 0):
                ax.fill_between(grid, pos + 0.06 * width, cloud_x, color=ink.fill, alpha=0.22, linewidth=0, zorder=Z_CI)
                ax.plot(grid, cloud_x, color=ink.stroke, linewidth=0.95, zorder=Z_DATA)
            ax.scatter(vals, pos + offsets, color=ink.fill, edgecolor="white", linewidth=0.4, marker=ink.marker, s=point_size, alpha=0.84, zorder=Z_DATA + 0.5)
            ax.plot([lo, hi], [pos, pos], color="white", linewidth=2.8, solid_capstyle="round", zorder=Z_SUMMARY)
            ax.plot([lo, hi], [pos, pos], color=INK_PRIMARY, linewidth=1.45, solid_capstyle="round", zorder=Z_SUMMARY + 0.2)
            ax.scatter([center], [pos], color=ink.stroke, edgecolor="white", linewidth=0.9, marker="D", s=28, zorder=Z_SUMMARY + 0.5)
        else:
            if np.any(dens > 0):
                ax.fill_betweenx(grid, pos + 0.06 * width, cloud_x, color=ink.fill, alpha=0.22, linewidth=0, zorder=Z_CI)
                ax.plot(cloud_x, grid, color=ink.stroke, linewidth=0.95, zorder=Z_DATA)
            ax.scatter(pos + offsets, vals, color=ink.fill, edgecolor="white", linewidth=0.4, marker=ink.marker, s=point_size, alpha=0.84, zorder=Z_DATA + 0.5)
            ax.plot([pos, pos], [lo, hi], color="white", linewidth=2.8, solid_capstyle="round", zorder=Z_SUMMARY)
            ax.plot([pos, pos], [lo, hi], color=INK_PRIMARY, linewidth=1.45, solid_capstyle="round", zorder=Z_SUMMARY + 0.2)
            ax.scatter([pos], [center], color=ink.stroke, edgecolor="white", linewidth=0.9, marker="D", s=28, zorder=Z_SUMMARY + 0.5)
    return (0.0, 1.0) if all_min == float("inf") else (all_min, all_max)


def direct_labels(
    ax,
    x_end: float,
    entries: list[tuple[float, str, str]],
    *,
    min_sep: float | None = None,
    x_pad_frac: float = 0.03,
    fontsize: float | None = None,
    fontweight: str = "bold",
    elbow: bool = True,
    colored_text: bool = True,
    auto_xlim: bool = False,
    markers: list[str] | None = None,
) -> list[tuple[float, str]]:
    """De-conflict right-hand endpoint labels (supports log/inverted y, matching markers, and pixel-exact auto_xlim)."""
    if not entries:
        return []
    pt = float(fontsize) if fontsize is not None else _rc_font_pt()
    ymin_raw, ymax_raw = ax.get_ylim()
    xmin, xmax = ax.get_xlim()
    x_dir = 1.0 if xmax >= xmin else -1.0
    xspan = max(abs(xmax - xmin), 1e-6)
    is_log = ax.get_yscale() == "log"
    to_lin = (lambda v: math.log10(max(float(v), 1e-12))) if is_log else float
    to_dat = (lambda v: 10.0 ** float(v)) if is_log else float

    y_lo, y_hi = sorted((to_lin(ymin_raw), to_lin(ymax_raw)))
    yspan = max(y_hi - y_lo, 1e-6)

    ax.figure.canvas.draw()
    rend = ax.figure.canvas.get_renderer()
    ax_bb = ax.get_window_extent(rend)
    fig_h_pt = max(float(ax.figure.get_figheight()) * 72.0 * max(ax.get_position().height, 0.2), 36.0)
    if min_sep is not None:
        sep = float(min_sep)
    else:
        sep = max(yspan * ((pt * 1.45) / fig_h_pt), yspan * 0.07)

    indexed = list(enumerate(entries))
    sorted_items = sorted(indexed, key=lambda item: to_lin(item[1][0]))
    adj = [to_lin(item[1][0]) for item in sorted_items]

    from figurista.spatial import pack_labels_1d

    lo_lim = y_lo + 0.02 * yspan
    hi_lim = y_hi - 0.02 * yspan
    adj = pack_labels_1d(adj, sep, lo_lim, hi_lim)

    x_gap = x_pad_frac * xspan
    x_mid = x_end + x_dir * 0.42 * x_gap
    px_per_pt = float(ax.figure.dpi) / 72.0
    marker_pad_data = (4.5 * px_per_pt) * (xspan / max(ax_bb.width, 36.0))
    x_txt = x_end + x_dir * x_gap
    placed: list[tuple[float, str]] = []
    texts = []

    for (orig_i, (y_orig, label, color)), y_adj_lin in zip(sorted_items, adj):
        y_adj = to_dat(y_adj_lin)
        if elbow:
            ax.plot([x_end, x_mid, x_txt - x_dir * 0.28 * x_gap], [y_orig, y_orig, y_adj], color=color, lw=0.75, alpha=0.68, clip_on=False, zorder=Z_LABEL - 0.5, scalex=False, scaley=False)
        mk = markers[orig_i] if (markers and orig_i < len(markers)) else "o"
        if not colored_text or (markers and orig_i < len(markers)):
            ax.scatter([x_txt - x_dir * 0.08 * x_gap], [y_adj], color=color, marker=mk, edgecolor="white", linewidth=0.35, s=18, zorder=Z_LABEL, clip_on=False)
            x_label = x_txt + x_dir * marker_pad_data
        else:
            x_label = x_txt
        txt_color = INK_PRIMARY if not colored_text else color
        t = ax.text(x_label, y_adj, label, color=txt_color, fontsize=pt, fontweight=fontweight, va="center", ha="left", clip_on=False, zorder=Z_LABEL)
        texts.append(t)
        placed.append((y_adj, label))

    if auto_xlim and texts:
        ax.figure.canvas.draw()
        rend = ax.figure.canvas.get_renderer()
        ax_bb = ax.get_window_extent(rend)
        ax_w_px = max(float(ax_bb.width), 36.0)
        max_w_px = max(float(t.get_window_extent(rend).width) for t in texts) + (14.0 if markers or not colored_text else 4.0) * px_per_pt
        frac_avail = max(1.0 - (max_w_px / ax_w_px) - 0.02, 0.25)
        new_span = max(xspan, abs(x_txt - xmin) / frac_avail)
        overhang_px = max(float(t.get_window_extent(rend).x1) - ax_bb.x1 for t in texts)
        if overhang_px > 0:
            target_frac = max((ax_w_px - max_w_px - 6.0 * px_per_pt) / ax_w_px, 0.28)
            new_span = max(new_span, abs(x_txt - xmin) / target_frac)
        new_xmax = xmin + x_dir * new_span
        if (x_dir > 0 and new_xmax > xmax) or (x_dir < 0 and new_xmax < xmax):
            ax.set_xlim(xmin, new_xmax)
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
    fontsize: float | None = None,
    fontweight: str = "normal",
    ha: str | None = None,
    halo: bool = True,
):
    """Attach a crisp point-offset annotation with hairline leader at label z-order."""
    pt = float(fontsize) if fontsize is not None else _rc_font_pt(-0.5, floor=5.0, fig=ax.figure)
    align = ha or ("left" if dx_pt >= 0 else "right")
    ann = ax.annotate(
        text,
        xy=(x, y),
        xytext=(dx_pt, dy_pt),
        textcoords="offset points",
        ha=align,
        va="center",
        color=color,
        fontsize=pt,
        fontweight=fontweight,
        arrowprops={"arrowstyle": "-", "color": INK_MUTED, "lw": 0.6, "shrinkA": 2, "shrinkB": 2},
        zorder=Z_LABEL,
    )
    if halo:
        ann.set_path_effects([patheffects.withStroke(linewidth=2.4, foreground=ax.get_facecolor())])
    return ann


def place_callouts(
    ax,
    items: list[tuple],
    *,
    fontsize: float | None = None,
    color: str = INK_PRIMARY,
    halo: bool = True,
    radius_pt: float = 18.0,
) -> list:
    """Place multiple point callouts cleanly using an 8-compass-slot obstacle-avoidance scorer (single canvas draw)."""
    if not items:
        return []
    pt = float(fontsize) if fontsize is not None else _rc_font_pt(-0.5, floor=5.0, fig=ax.figure)
    ax.figure.canvas.draw()
    rend = ax.figure.canvas.get_renderer()
    px_per_pt = float(ax.figure.dpi) / 72.0
    ax_bb = ax.get_window_extent(rend)

    # Collect obstacle points (scatter + sampled transData lines) in display coordinates
    obs_pts: list[np.ndarray] = []
    line_pts: list[np.ndarray] = []
    for col in ax.collections:
        if isinstance(col, PathCollection) and col.get_visible():
            offs = col.get_offsets()
            if len(offs):
                obs_pts.append(col.get_offset_transform().transform(offs))
    for ln in ax.lines:
        if ln.get_visible() and ln.get_transform() == ax.transData:
            try:
                xy_l = np.asarray(ln.get_xydata(), dtype=float)
            except (TypeError, ValueError):
                continue
            if xy_l.ndim == 2 and len(xy_l) >= 2 and np.all(np.isfinite(xy_l)):
                pts_d = ax.transData.transform(xy_l)
                obs_pts.append(pts_d)
                if float(ln.get_linewidth() or 0.0) >= 1.0 and ln.get_linestyle() == "-":
                    line_pts.append(pts_d)
    all_obs = np.vstack(obs_pts) if obs_pts else np.empty((0, 2))
    all_curves = np.vstack(line_pts) if line_pts else np.empty((0, 2))

    occupied_bbs: list[tuple[float, float, float, float]] = []
    for t in ax.texts:
        if t.get_visible() and t.get_text().strip():
            try:
                b = t.get_window_extent(rend)
                occupied_bbs.append((b.x0, b.y0, b.x1, b.y1))
            except Exception:
                pass

    dirs = [(1.0, 0.0), (0.8, 0.8), (0.0, 1.0), (-0.8, 0.8), (-1.0, 0.0), (-0.8, -0.8), (0.0, -1.0), (0.8, -0.8)]
    candidates = [(ux * radius_pt * mult, uy * radius_pt * mult) for mult in (1.0, 1.45) for ux, uy in dirs]

    placed = []
    for raw in items:
        x, y, text = float(raw[0]), float(raw[1]), str(raw[2])
        col = str(raw[3]) if len(raw) > 3 and raw[3] is not None else color
        pt_disp = ax.transData.transform((x, y))
        best_dx, best_dy = candidates[0]
        best_score = float("inf")
        best_bb = (pt_disp[0], pt_disp[1], pt_disp[0] + 10.0, pt_disp[1] + 10.0)

        lines_txt = text.splitlines() or [text]
        max_len = max(len(line) for line in lines_txt)
        est_w = max(max_len * pt * 0.56, 16.0) * px_per_pt
        est_h = pt * 1.38 * len(lines_txt) * px_per_pt

        for dx_pt, dy_pt in candidates:
            cx = pt_disp[0] + dx_pt * px_per_pt
            cy = pt_disp[1] + dy_pt * px_per_pt
            if dx_pt >= 0:
                bx0, bx1 = cx, cx + est_w
            else:
                bx0, bx1 = cx - est_w, cx
            by0, by1 = cy - 0.5 * est_h, cy + 0.5 * est_h

            score = 0.0
            if bx0 < ax_bb.x0 + 2 or bx1 > ax_bb.x1 - 2 or by0 < ax_bb.y0 + 2 or by1 > ax_bb.y1 - 2:
                score += 5000.0
            for ox0, oy0, ox1, oy1 in occupied_bbs:
                ix = max(0.0, min(bx1, ox1) - max(bx0, ox0) + 4.0)
                iy = max(0.0, min(by1, oy1) - max(by0, oy0) + 4.0)
                if ix > 0 and iy > 0:
                    score += ix * iy
            if len(all_obs):
                hits = (
                    (all_obs[:, 0] >= bx0 - 2.0)
                    & (all_obs[:, 0] <= bx1 + 2.0)
                    & (all_obs[:, 1] >= by0 - 2.0)
                    & (all_obs[:, 1] <= by1 + 2.0)
                )
                score += 25.0 * float(hits.sum())
            if len(all_curves):
                curve_hits = (
                    (all_curves[:, 0] >= bx0 - 2.0)
                    & (all_curves[:, 0] <= bx1 + 2.0)
                    & (all_curves[:, 1] >= by0 - 2.0)
                    & (all_curves[:, 1] <= by1 + 2.0)
                )
                score += 120.0 * float(curve_hits.sum())
            score += 0.05 * math.hypot(dx_pt, dy_pt)
            if score < best_score:
                best_score = score
                best_dx, best_dy = dx_pt, dy_pt
                best_bb = (bx0, by0, bx1, by1)

        ann = callout_label(ax, x, y, text, best_dx, best_dy, color=col, fontsize=pt, halo=halo)
        occupied_bbs.append(best_bb)
        placed.append(ann)
    return placed


def align_panel_labels(
    fig,
    axes: list,
    profile: Profile,
    *,
    y_pad_pt: float = 5.0,
    x_shift_pt: float = -24.0,
    left_edge_fig: float | None = None,
) -> list:
    """Place consistent panel letters snapped cleanly to same-row title baselines without colliding with left neighbors."""
    if not axes:
        return []
    if len(axes) > 26:
        raise ValueError(f"align_panel_labels supports at most 26 panels (a-z), got {len(axes)}")
    fig_w_pt = max(float(fig.get_figwidth()) * 72.0, 72.0)
    fig_h_pt = max(float(fig.get_figheight()) * 72.0, 72.0)

    pl = profile.panel_label
    pt = pl.pt if pl is not None else max(8.0, profile.text_pt[0])
    weight = pl.weight if pl is not None else "bold"
    upper = (pl.case == "upper") if pl is not None else False

    needed_top = 1.0 - (pt + y_pad_pt + 4.0) / fig_h_pt
    le = fig.get_layout_engine()
    if le is not None and hasattr(le, "set"):
        cur = _get_layout_rect(le)
        cur_top = cur[1] + cur[3]
        if cur_top > needed_top:
            le.set(rect=(cur[0], cur[1], cur[2], max(0.15, needed_top - cur[1])))

    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    positions = [ax.get_position() for ax in axes]
    min_x0 = min(p.x0 for p in positions)
    row_groups: list[list[int]] = []
    for idx, p in enumerate(positions):
        matched = False
        for grp in row_groups:
            if abs(p.y1 - positions[grp[0]].y1) < 0.04:
                grp.append(idx)
                matched = True
                break
        if not matched:
            row_groups.append([idx])

    row_y1_top = {}
    for grp in row_groups:
        row_top = max(positions[i].y1 for i in grp) + y_pad_pt / fig_h_pt
        for i in grp:
            t_art = getattr(axes[i], "title", None)
            if t_art is not None and t_art.get_visible() and t_art.get_text().strip():
                try:
                    t_bb = t_art.get_window_extent(rend)
                    row_top = max(row_top, float(fig.transFigure.inverted().transform((t_bb.x0, t_bb.y0))[1]))
                except Exception:
                    pass
        top = min(1.0 - (pt + 2.0) / fig_h_pt, row_top)
        for i in grp:
            row_y1_top[i] = top

    out = []
    for idx, (ax, p) in enumerate(zip(axes, positions)):
        letter = chr((ord("A") if upper else ord("a")) + idx)
        if left_edge_fig is not None and abs(p.x0 - min_x0) < 0.04:
            x_fig = left_edge_fig
        else:
            tick_left = p.x0
            if ax.yaxis.get_visible():
                wrapped_yt = [tx for tx in ax.texts if getattr(tx, "_figurista_wrapped_ytick", False)]
                for tx in list(ax.get_yticklabels()) + wrapped_yt + ([ax.yaxis.get_label()] if ax.yaxis.get_label().get_text().strip() else []):
                    if tx.get_visible() and tx.get_text().strip():
                        try:
                            bb = tx.get_window_extent(rend)
                            tick_left = min(tick_left, float(fig.transFigure.inverted().transform((bb.x0, bb.y0))[0]))
                        except Exception:
                            pass
            prev_right = 0.0
            for j, pj in enumerate(positions):
                if j != idx and abs(pj.y1 - p.y1) < 0.12 and pj.x1 <= p.x0 + 0.02:
                    prev_right = max(prev_right, float(pj.x1))
            min_clear_x = prev_right + 4.0 / fig_w_pt if prev_right > 0.0 else 0.008
            cand_x = min(p.x0 + x_shift_pt / fig_w_pt, tick_left - 8.0 / fig_w_pt)
            x_fig = max(min_clear_x, min(cand_x, p.x1 - 8.0 / fig_w_pt))
        t = fig.text(
            x_fig,
            row_y1_top[idx],
            letter,
            fontsize=pt,
            fontweight=weight,
            color=INK_PRIMARY,
            ha="left",
            va="bottom",
            zorder=Z_LABEL + 1,
        )
        t._figurista_panel_label = True
        out.append(t)
    return out


def aligned_table(
    ax,
    headers: list[str],
    rows: list[list[str]],
    col_x: list[float] | None = None,
    col_ha: list[str] | None = None,
    *,
    y_top: float = 0.94,
    row_h: float = 0.22,
    fontsize: float | None = None,
    zebra: bool = True,
    span_x: tuple[float, float] = (0.0, 1.0),
    row_colors: list[str | None] | None = None,
    row_ys: list[float] | None = None,
    header_y: float | None = None,
    x_coords_in_data: bool = False,
    auto_layout: bool = False,
) -> None:
    """Render an aligned table in axes or data coordinates without clobbering shared x/y limits."""
    pt = float(fontsize) if fontsize is not None else _rc_font_pt(fig=ax.figure)
    auto_spec = None
    if auto_layout or col_x is None or col_ha is None:
        from figurista.typography import auto_table_layout

        if x_coords_in_data:
            x0_lim, x1_lim = ax.get_xlim()
            x_rng = x1_lim - x0_lim if abs(x1_lim - x0_lim) > 1e-9 else 1.0
            frac_span = (
                max(0.0, min(1.0, (float(span_x[0]) - x0_lim) / x_rng)),
                max(0.0, min(1.0, (float(span_x[1]) - x0_lim) / x_rng)),
            )
            if frac_span[1] <= frac_span[0] + 1e-4:
                frac_span = (0.0, 1.0)
            auto_spec = auto_table_layout(ax, headers, rows, fontsize=pt, span_x=frac_span, y_top=y_top)
            mapped_col_x = [x0_lim + cx * x_rng for cx in auto_spec["col_x"]]
        else:
            auto_spec = auto_table_layout(ax, headers, rows, fontsize=pt, span_x=span_x, y_top=y_top)
            mapped_col_x = auto_spec["col_x"]
        if col_x is None or auto_layout:
            col_x = mapped_col_x
        if col_ha is None or auto_layout:
            col_ha = auto_spec["col_ha"]
        if auto_layout and row_ys is None:
            row_h = auto_spec["row_h"]
    shared_any = len(ax.get_shared_x_axes().get_siblings(ax)) > 1 or len(ax.get_shared_y_axes().get_siblings(ax)) > 1
    if row_ys is None and not x_coords_in_data and not shared_any:
        ax.set_xlim(0.0, 1.0)
        ax.set_ylim(0.0, 1.0)
    for side in ("left", "right", "top", "bottom"):
        if side in ax.spines:
            ax.spines[side].set_visible(False)
    ax.tick_params(axis="both", length=0, labelleft=False, labelbottom=False)
    ax.patch.set_alpha(0.0)

    if x_coords_in_data and row_ys is None:
        trans = blended_transform_factory(ax.transData, ax.transAxes)
    elif row_ys is not None and not x_coords_in_data:
        trans = blended_transform_factory(ax.transAxes, ax.transData)
    elif x_coords_in_data and row_ys is not None:
        trans = ax.transData
    else:
        trans = ax.transAxes

    n_rows = max(len(rows), 1)
    hdr_lines = max((str(h).count("\n") + 1 for h in headers if h), default=1) if row_ys is None else 1
    hdr_weight = 0.85 + 0.95 * max(hdr_lines - 1, 0)
    if row_ys is None:
        if auto_layout and auto_spec is not None:
            row_h_eff = float(auto_spec["row_h"])
            y_hdr = float(auto_spec["y_top"])
        else:
            row_h_eff = min(float(row_h), max((y_top - 0.04) / (n_rows + hdr_weight + 0.2), 0.06))
            y_hdr = y_top
    else:
        if len(row_ys) != len(rows):
            raise ValueError(f"row_ys length ({len(row_ys)}) must match rows length ({len(rows)})")
        diffs = [abs(b - a) for a, b in zip(row_ys[:-1], row_ys[1:]) if abs(b - a) > 1e-9]
        row_h_eff = float(min(diffs)) * 0.72 if diffs else float(row_h)
        y_hdr = float(header_y) if header_y is not None else ((float(max(row_ys)) + 0.9 * row_h_eff) if row_ys else y_top)

    use_bottom_hdr = bool(auto_layout and auto_spec is not None and row_ys is None and "header_base_y" in auto_spec)
    y_hdr_draw = float(auto_spec["header_base_y"]) if use_bottom_hdr else y_hdr
    va_hdr = "bottom" if (use_bottom_hdr or row_ys is not None) else "top"
    for hx, h_txt, ha in zip(col_x, headers, col_ha, strict=True):
        ax.text(hx, y_hdr_draw, h_txt, transform=trans, ha=ha, va=va_hdr, fontsize=pt, fontweight="bold", color=INK_PRIMARY, zorder=Z_LABEL)

    if row_ys is None:
        if auto_layout and auto_spec is not None:
            y_cur = y_hdr - float(auto_spec["header_drop"])
            rule_y = float(auto_spec["rule_y"])
        else:
            y_cur = y_hdr - hdr_weight * row_h_eff
            rule_y = y_cur + (0.24 if hdr_lines > 1 else 0.35) * row_h_eff
        ax.plot([span_x[0], span_x[1]], [rule_y, rule_y], transform=trans, color="#cbd5e1", lw=0.65, zorder=Z_REF, clip_on=False)

    col0_x = col_x[0] if col_x else 0.0
    if row_colors and not x_coords_in_data and col_x and col_ha[0] == "left" and col0_x - span_x[0] < 0.022:
        eff_col_x = [span_x[0] + 0.026] + list(col_x[1:])
    else:
        eff_col_x = list(col_x)

    for r_idx, row in enumerate(rows):
        if row_ys is None:
            y_mid = y_cur - 0.5 * row_h_eff
            y_bot = y_cur - row_h_eff
            y_cur -= row_h_eff
        else:
            y_mid = float(row_ys[r_idx])
            y_bot = y_mid - 0.48 * row_h_eff
        if zebra and r_idx % 2 == 0:
            ax.add_patch(
                Rectangle(
                    (span_x[0], y_bot),
                    span_x[1] - span_x[0],
                    row_h_eff * (0.96 if row_ys is not None else 1.0),
                    transform=trans,
                    facecolor="#f4f6f8",
                    edgecolor="none",
                    zorder=Z_BAND,
                    clip_on=False,
                )
            )
        rc = row_colors[r_idx] if (row_colors and r_idx < len(row_colors)) else None
        if rc is not None:
            bar_w = (span_x[1] - span_x[0]) * 0.015
            ax.add_patch(
                Rectangle(
                    (span_x[0], y_bot + 0.14 * row_h_eff),
                    bar_w,
                    0.70 * row_h_eff,
                    transform=trans,
                    facecolor=rc,
                    edgecolor="none",
                    zorder=Z_DATA,
                    clip_on=False,
                )
            )
        for c_idx, (cx, val, ha) in enumerate(zip(eff_col_x, row, col_ha, strict=True)):
            ax.text(
                cx,
                y_mid,
                str(val),
                transform=trans,
                ha=ha,
                va="center",
                fontsize=pt,
                fontweight="bold" if (c_idx == 0 and rc is not None) else "normal",
                color=rc if (c_idx > 0 and rc is not None) else INK_PRIMARY,
                zorder=Z_LABEL,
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
    fontsize: float | None = None,
    y_frac: float = 0.96,
) -> None:
    """Shade an analytical regime or reference band (e.g. baseline 1951-80 or post-reform)."""
    pt = float(fontsize) if fontsize is not None else _rc_font_pt(-0.5, floor=5.0, fig=ax.figure)
    ax.axvspan(x0, x1, color=color, alpha=alpha, lw=0, zorder=Z_BAND)
    if label:
        ax.text(
            0.5 * (x0 + x1),
            y_frac,
            label,
            transform=ax.get_xaxis_transform(),
            ha="center",
            va="top",
            fontsize=pt,
            color=text_color or INK_MUTED,
            fontweight="bold",
            zorder=Z_LABEL,
        )


def sig_bracket(
    ax,
    x1: float,
    x2: float,
    y: float,
    text: str,
    *,
    height: float | None = None,
    fontsize: float | None = None,
) -> None:
    """Draw a clean orthogonal significance bracket at label z-order with clip_on=False."""
    pt = float(fontsize) if fontsize is not None else _rc_font_pt(-0.5, floor=5.0, fig=ax.figure)
    ymin, ymax = ax.get_ylim()
    h = height if height is not None else 0.03 * max(abs(ymax - ymin), 1e-6)
    ax.plot([x1, x1, x2, x2], [y - h, y, y, y - h], color=INK_PRIMARY, lw=0.75, clip_on=False, zorder=Z_LABEL, scalex=False, scaley=False)
    ax.text(0.5 * (x1 + x2), y + 0.25 * h, text, ha="center", va="bottom", fontsize=pt, color=INK_PRIMARY, clip_on=False, zorder=Z_LABEL)


def _get_layout_rect(le) -> tuple[float, float, float, float]:
    if hasattr(le, "get"):
        info = le.get()
        if isinstance(info, dict) and info.get("rect") is not None and len(info["rect"]) == 4:
            return tuple(float(v) for v in info["rect"])
    if hasattr(le, "_params") and "rect" in le._params:
        return tuple(float(v) for v in le._params["rect"])
    return (0.0, 0.0, 1.0, 1.0)


def editorial_header(
    fig,
    title: str,
    subtitle: str | None = None,
    *,
    accent: str = "#5c0d43",
    rule: bool = True,
    title_pt: float | None = None,
    sub_pt: float | None = None,
    left: float = 0.03,
    top_rect: float | None = None,
) -> None:
    """Place left-aligned declarative title, deck subtitle, and top accent rule using physical point metrics."""
    t_pt = float(title_pt) if title_pt is not None else _rc_font_pt(1.0)
    s_pt = float(sub_pt) if sub_pt is not None else _rc_font_pt()
    fig_h_pt = max(float(fig.get_figheight()) * 72.0, 72.0)
    n_title = title.count("\n") + 1
    n_sub = (subtitle.count("\n") + 1) if subtitle else 0
    rule_y = 1.0 - 4.0 / fig_h_pt
    title_y = 1.0 - (10.0 if rule else 5.0) / fig_h_pt
    title_block_pt = n_title * t_pt * 1.28 + 3.0
    sub_y = title_y - title_block_pt / fig_h_pt
    sub_block_pt = (n_sub * s_pt * 1.25 + 4.0) if subtitle else 0.0
    needed_top = min(0.95, max(0.58, sub_y - (sub_block_pt + 5.0) / fig_h_pt))
    resolved_top = min(needed_top, float(top_rect)) if top_rect is not None else needed_top

    le = fig.get_layout_engine()
    if le is not None and hasattr(le, "set"):
        cur = _get_layout_rect(le)
        y0 = max(cur[1], 0.03)
        if resolved_top > y0 + 0.12:
            le.set(rect=(cur[0], y0, cur[2], resolved_top - y0))

    if rule:
        fig.add_artist(
            Line2D(
                [left, left + 0.07],
                [rule_y, rule_y],
                transform=fig.transFigure,
                color=accent,
                linewidth=2.2,
                solid_capstyle="butt",
            )
        )
    hdr = fig.text(left, title_y, title, fontsize=t_pt, fontweight="bold", color=INK_PRIMARY, ha="left", va="top")
    hdr._figurista_header = True
    if subtitle:
        fig.text(left, sub_y, subtitle, fontsize=s_pt, color=INK_MUTED, ha="left", va="top")


def source_footer(fig, text: str, *, left: float = 0.03, fontsize: float | None = None) -> None:
    """Add an unobtrusive bottom footer, preserving top rect while sizing bottom padding in points."""
    pt = float(fontsize) if fontsize is not None else _rc_font_pt(-1.0, floor=5.0, fig=fig)
    fig_h_pt = max(float(fig.get_figheight()) * 72.0, 72.0)
    n_lines = text.count("\n") + 1
    pad_bottom = (n_lines * pt * 1.3 + 7.0) / fig_h_pt

    le = fig.get_layout_engine()
    if le is not None and hasattr(le, "set"):
        cur = _get_layout_rect(le)
        y0 = max(cur[1], pad_bottom)
        y_top = cur[1] + cur[3]
        if y_top > y0 + 0.12:
            le.set(rect=(cur[0], y0, cur[2], y_top - y0))
    fig.text(left, 4.0 / fig_h_pt, text, fontsize=pt, color=INK_MUTED, ha="left", va="bottom")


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
    title_pt: float | None = None,
    body_pt: float | None = None,
    lw: float = 0.9,
) -> tuple[float, float, float, float]:
    """Draw a zero-pad card with clipped left accent bar and containment-tagged text; returns exact (x0, y0, x1, y1)."""
    t_pt = float(title_pt) if title_pt is not None else _rc_font_pt(1.0)
    b_pt = float(body_pt) if body_pt is not None else _rc_font_pt()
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
        bar_w = 0.03 * w
        bar = Rectangle((x0, y0), bar_w, h, facecolor=accent, edgecolor="none", zorder=3)
        ax.add_patch(bar)
        bar.set_clip_path(patch)
    if body:
        t1 = ax.text(cx, cy + 0.16 * h, title, ha="center", va="center", fontsize=t_pt, fontweight="bold", color=title_color, zorder=4)
        t2 = ax.text(cx, cy - 0.18 * h, body, ha="center", va="center", fontsize=b_pt, color=body_color, zorder=4)
        t1._figurista_box_patch = patch
        t2._figurista_box_patch = patch
    else:
        t1 = ax.text(cx, cy, title, ha="center", va="center", fontsize=t_pt, fontweight="bold", color=title_color, zorder=4)
        t1._figurista_box_patch = patch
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
    """Generate a portable 3-panel Original | Grayscale | Deuteranopia verification strip."""
    image_path = Path(image_path)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(image_path) as im:
        rgb = _to_rgb(im)
        w, h = rgb.size
        arr = np.asarray(rgb, dtype=float) / 255.0

    gray_srgb = (simulate_rgb(arr, "gray") * 255.0).round().astype(np.uint8)
    deut_srgb = (simulate_rgb(arr, "deutan") * 255.0).round().astype(np.uint8)

    bar_h = max(28, int(round(h * 0.07)))
    sheet = Image.new("RGB", (w * 3, h + bar_h), (255, 255, 255))
    sheet.paste(rgb, (0, bar_h))
    sheet.paste(Image.fromarray(gray_srgb), (w, bar_h))
    sheet.paste(Image.fromarray(deut_srgb), (w * 2, bar_h))

    draw = ImageDraw.Draw(sheet)
    font = None
    for fam in ("Arial", "Liberation Sans", "DejaVu Sans"):
        try:
            fpath = font_manager.findfont(fam, fallback_to_default=False)
            if fpath and Path(fpath).is_file():
                font = ImageFont.truetype(fpath, max(12, int(bar_h * 0.48)))
                break
        except Exception:
            continue
    if font is None:
        font = ImageFont.load_default()
    for idx, label in enumerate(("Original", "Grayscale (BT.709)", "Deuteranopia (Machado 2009)")):
        x = idx * w + 12
        draw.text((x, max(4, (bar_h - int(bar_h * 0.5)) // 2)), label, fill=(24, 28, 36), font=font)
    for div_x in (w, w * 2):
        draw.line([(div_x, 0), (div_x, h + bar_h)], fill=(203, 213, 225), width=2)

    sheet.save(out_path, format="PNG")
    return out_path
