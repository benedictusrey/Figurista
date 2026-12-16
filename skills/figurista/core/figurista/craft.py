"""Publication-grade spatial layout & visual engineering primitives for Figurista."""
from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Callable

import numpy as np
from matplotlib import font_manager, patheffects
from matplotlib.collections import PathCollection
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
from PIL import Image, ImageDraw, ImageFont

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
    (re.compile(r"-log10\(", re.IGNORECASE), lambda _m: r"$-\mathrm{log}_{10}$("),
    (re.compile(r"\blog10\b", re.IGNORECASE), lambda _m: r"$\mathrm{log}_{10}$"),
    (re.compile(r"->"), "\u2192"),
    (re.compile(r"(\b\d+)\s+x\s+(\d+\b)"), "\\1 \u00d7 \\2"),
]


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


def range_frame(
    ax,
    x_bounds: tuple[float, float] | str | None = "auto",
    y_bounds: tuple[float, float] | str | None = "auto",
    *,
    clip_ticks: bool = True,
) -> None:
    """Trim visible bottom and left spines cleanly to data bounds and drop out-of-range ticks."""
    xb = ax.dataLim.intervalx if x_bounds == "auto" else x_bounds
    yb = ax.dataLim.intervaly if y_bounds == "auto" else y_bounds
    if xb is not None and np.all(np.isfinite(xb)) and xb[1] > xb[0] and "bottom" in ax.spines:
        b = (float(xb[0]), float(xb[1]))
        ax.spines["bottom"].set_bounds(*b)
        if clip_ticks:
            _filter_axis_ticks(ax.xaxis, b)
    if yb is not None and np.all(np.isfinite(yb)) and yb[1] > yb[0] and "left" in ax.spines:
        b = (float(yb[0]), float(yb[1]))
        ax.spines["left"].set_bounds(*b)
        if clip_ticks:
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
        return ax.plot([sp[0], sp[1]], [value, value], color=color, linestyle=linestyle, linewidth=linewidth, alpha=alpha, zorder=zorder)[0]
    sp = span or (ax.spines["left"].get_bounds() if "left" in ax.spines else None) or ax.get_ylim()
    return ax.plot([value, value], [sp[0], sp[1]], color=color, linestyle=linestyle, linewidth=linewidth, alpha=alpha, zorder=zorder)[0]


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
    fontsize: float = 7.0,
    fontweight: str = "bold",
    elbow: bool = True,
    colored_text: bool = True,
    auto_xlim: bool = False,
    markers: list[str] | None = None,
) -> list[tuple[float, str]]:
    """De-conflict right-hand endpoint labels (supports log/inverted y, matching markers, and auto_xlim)."""
    if not entries:
        return []
    ymin_raw, ymax_raw = ax.get_ylim()
    xmin, xmax = ax.get_xlim()
    xspan = max(abs(xmax - xmin), 1e-6)
    is_log = ax.get_yscale() == "log"
    to_lin = (lambda v: math.log10(max(float(v), 1e-12))) if is_log else float
    to_dat = (lambda v: 10.0 ** float(v)) if is_log else float

    y_lo, y_hi = sorted((to_lin(ymin_raw), to_lin(ymax_raw)))
    yspan = max(y_hi - y_lo, 1e-6)

    if min_sep is not None:
        sep = float(min_sep)
    else:
        fig_h_pt = max(float(ax.figure.get_figheight()) * 72.0 * max(ax.get_position().height, 0.2), 36.0)
        sep = max(yspan * ((fontsize * 1.45) / fig_h_pt), yspan * 0.07)

    indexed = list(enumerate(entries))
    sorted_items = sorted(indexed, key=lambda item: to_lin(item[1][0]))
    adj = [to_lin(item[1][0]) for item in sorted_items]

    for _ in range(50):
        moved = False
        for i in range(1, len(adj)):
            gap = adj[i] - adj[i - 1]
            if gap < sep:
                push = 0.5 * (sep - gap)
                adj[i - 1] -= push
                adj[i] += push
                moved = True
        if adj[0] < y_lo + 0.02 * yspan:
            shift = (y_lo + 0.02 * yspan) - adj[0]
            adj = [v + shift for v in adj]
        if adj[-1] > y_hi - 0.02 * yspan:
            shift = adj[-1] - (y_hi - 0.02 * yspan)
            adj = [v - shift for v in adj]
            for i in range(len(adj) - 2, -1, -1):
                if adj[i + 1] - adj[i] < sep:
                    adj[i] = adj[i + 1] - sep
        adj[0] = max(adj[0], y_lo + 0.01 * yspan)
        if not moved:
            break

    x_gap = x_pad_frac * xspan
    x_mid = x_end + 0.42 * x_gap
    x_txt = x_end + (1.20 * x_gap if not colored_text else x_gap)
    placed: list[tuple[float, str]] = []
    texts = []

    for (orig_i, (y_orig, label, color)), y_adj_lin in zip(sorted_items, adj):
        y_adj = to_dat(y_adj_lin)
        if elbow:
            ax.plot([x_end, x_mid, x_txt - 0.25 * x_gap], [y_orig, y_orig, y_adj], color=color, lw=0.75, alpha=0.68, clip_on=False, zorder=Z_LABEL - 0.5)
        mk = markers[orig_i] if (markers and orig_i < len(markers)) else "o"
        if not colored_text or (markers and orig_i < len(markers)):
            ax.scatter([x_txt - 0.14 * x_gap], [y_adj], color=color, marker=mk, edgecolor="white", linewidth=0.35, s=18, zorder=Z_LABEL, clip_on=False)
            x_label = x_txt + (0.12 * x_gap if colored_text else 0.0)
        else:
            x_label = x_txt
        txt_color = INK_PRIMARY if not colored_text else color
        t = ax.text(x_label, y_adj, label, color=txt_color, fontsize=fontsize, fontweight=fontweight, va="center", ha="left", clip_on=False, zorder=Z_LABEL)
        texts.append(t)
        placed.append((y_adj, label))

    if auto_xlim and texts:
        ax.figure.canvas.draw()
        rend = ax.figure.canvas.get_renderer()
        inv = ax.transData.inverted()
        max_x_data = xmax
        for t in texts:
            bb = t.get_window_extent(rend)
            x_right = float(inv.transform((bb.x1, bb.y0))[0])
            max_x_data = max(max_x_data, x_right + 0.03 * xspan)
        if max_x_data > xmax:
            ax.set_xlim(xmin, max_x_data)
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
    halo: bool = True,
):
    """Attach a crisp point-offset annotation with hairline leader at label z-order."""
    align = ha or ("left" if dx_pt >= 0 else "right")
    ann = ax.annotate(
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
        zorder=Z_LABEL,
    )
    if halo:
        ann.set_path_effects([patheffects.withStroke(linewidth=2.4, foreground=ax.get_facecolor())])
    return ann


def place_callouts(
    ax,
    items: list[tuple],
    *,
    fontsize: float = 6.5,
    color: str = INK_PRIMARY,
    halo: bool = True,
    radius_pt: float = 18.0,
) -> list:
    """Place multiple point callouts cleanly using an 8-compass-slot obstacle-avoidance scorer."""
    if not items:
        return []
    ax.figure.canvas.draw()
    rend = ax.figure.canvas.get_renderer()
    px_per_pt = float(ax.figure.dpi) / 72.0
    ax_bb = ax.get_window_extent(rend)

    # Collect obstacle points (scatter + sampled lines) in display coordinates
    obs_pts: list[np.ndarray] = []
    for col in ax.collections:
        if isinstance(col, PathCollection) and col.get_visible():
            offs = col.get_offsets()
            if len(offs):
                obs_pts.append(ax.transData.transform(offs))
    for ln in ax.lines:
        if ln.get_visible() and ln.get_transform() == ax.transData:
            xd, yd = ln.get_xdata(), ln.get_ydata()
            if len(xd) >= 2:
                obs_pts.append(ax.transData.transform(np.column_stack([xd, yd])))
    all_obs = np.vstack(obs_pts) if obs_pts else np.empty((0, 2))

    # Pre-existing text boxes to dodge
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

        est_w = max(len(text) * fontsize * 0.55, 16.0) * px_per_pt
        est_h = fontsize * 1.4 * px_per_pt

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
            score += 0.05 * math.hypot(dx_pt, dy_pt)
            if score < best_score:
                best_score = score
                best_dx, best_dy = dx_pt, dy_pt

        ann = callout_label(ax, x, y, text, best_dx, best_dy, color=col, fontsize=fontsize, halo=halo)
        ax.figure.canvas.draw()
        try:
            bb = ann.get_window_extent(rend)
            occupied_bbs.append((bb.x0, bb.y0, bb.x1, bb.y1))
        except Exception:
            pass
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
    """Place consistent panel letters snapped cleanly to same-row vertical baselines and aligned outer left."""
    if not axes:
        return []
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
        top = min(1.0 - (pt + 2.0) / fig_h_pt, max(positions[i].y1 for i in grp) + y_pad_pt / fig_h_pt)
        for i in grp:
            row_y1_top[i] = top

    rend = fig.canvas.get_renderer()
    out = []
    for idx, (ax, p) in enumerate(zip(axes, positions)):
        letter = chr((ord("A") if upper else ord("a")) + idx)
        if left_edge_fig is not None and abs(p.x0 - min_x0) < 0.04:
            x_fig = left_edge_fig
        else:
            tick_left = p.x0
            if ax.yaxis.get_visible():
                for tx in ax.get_yticklabels():
                    if tx.get_visible() and tx.get_text().strip():
                        try:
                            bb = tx.get_window_extent(rend)
                            tick_left = min(tick_left, float(fig.transFigure.inverted().transform((bb.x0, bb.y0))[0]))
                        except Exception:
                            pass
            x_fig = max(0.008, min(p.x0 + x_shift_pt / fig_w_pt, tick_left - 8.0 / fig_w_pt))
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
    col_x: list[float],
    col_ha: list[str],
    *,
    y_top: float = 0.94,
    row_h: float = 0.22,
    fontsize: float = 6.8,
    zebra: bool = True,
    span_x: tuple[float, float] = (0.0, 1.0),
    row_colors: list[str | None] | None = None,
) -> None:
    """Render an aligned, span-bounded proportional table cleanly inside a dedicated GridSpec axis."""
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    for hx, h_txt, ha in zip(col_x, headers, col_ha):
        ax.text(hx, y_top, h_txt, ha=ha, va="top", fontsize=fontsize, fontweight="bold", color=INK_PRIMARY, zorder=Z_LABEL)

    y_cur = y_top - 0.85 * row_h
    ax.plot([span_x[0], span_x[1]], [y_cur + 0.35 * row_h, y_cur + 0.35 * row_h], color="#cbd5e1", lw=0.65, zorder=Z_REF)

    for r_idx, row in enumerate(rows):
        y_mid = y_cur - 0.5 * row_h
        if zebra and r_idx % 2 == 0:
            ax.add_patch(
                Rectangle(
                    (span_x[0], y_cur - row_h),
                    span_x[1] - span_x[0],
                    row_h,
                    facecolor="#f4f6f8",
                    edgecolor="none",
                    zorder=Z_BAND,
                )
            )
        rc = row_colors[r_idx] if (row_colors and r_idx < len(row_colors)) else None
        if rc is not None:
            ax.add_patch(
                Rectangle(
                    (span_x[0], y_cur - 0.84 * row_h),
                    0.012,
                    0.68 * row_h,
                    facecolor=rc,
                    edgecolor="none",
                    zorder=Z_DATA,
                )
            )
        for c_idx, (cx, val, ha) in enumerate(zip(col_x, row, col_ha)):
            ax.text(
                cx,
                y_mid,
                str(val),
                ha=ha,
                va="center",
                fontsize=fontsize,
                fontweight="bold" if (c_idx == 0 and rc is not None) else "normal",
                color=rc if (c_idx > 0 and rc is not None) else INK_PRIMARY,
                zorder=Z_LABEL,
            )
        y_cur -= row_h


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
    ax.axvspan(x0, x1, color=color, alpha=alpha, lw=0, zorder=Z_BAND)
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
    fontsize: float = 6.5,
) -> None:
    """Draw a clean orthogonal significance bracket at label z-order with clip_on=False."""
    ymin, ymax = ax.get_ylim()
    h = height if height is not None else 0.03 * max(abs(ymax - ymin), 1e-6)
    ax.plot([x1, x1, x2, x2], [y - h, y, y, y - h], color=INK_PRIMARY, lw=0.75, clip_on=False, zorder=Z_LABEL)
    ax.text(0.5 * (x1 + x2), y + 0.25 * h, text, ha="center", va="bottom", fontsize=fontsize, color=INK_PRIMARY, clip_on=False, zorder=Z_LABEL)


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
    title_pt: float = 8.0,
    sub_pt: float = 7.0,
    left: float = 0.03,
    top_rect: float | None = None,
) -> None:
    """Place left-aligned declarative title, deck subtitle, and top accent rule using physical point metrics."""
    fig_h_pt = max(float(fig.get_figheight()) * 72.0, 72.0)
    n_title = title.count("\n") + 1
    n_sub = (subtitle.count("\n") + 1) if subtitle else 0
    rule_y = 1.0 - 4.0 / fig_h_pt
    title_y = 1.0 - (10.0 if rule else 5.0) / fig_h_pt
    title_block_pt = n_title * title_pt * 1.28 + 3.0
    sub_y = title_y - title_block_pt / fig_h_pt
    sub_block_pt = (n_sub * sub_pt * 1.25 + 4.0) if subtitle else 0.0
    needed_top = min(0.95, max(0.58, sub_y - (sub_block_pt + 5.0) / fig_h_pt))
    resolved_top = min(needed_top, float(top_rect)) if top_rect is not None else needed_top

    le = fig.get_layout_engine()
    if le is not None and hasattr(le, "set"):
        cur = _get_layout_rect(le)
        y0 = max(cur[1], 0.03)
        if resolved_top > y0 + 0.12:
            le.set(rect=(0.0, y0, 1.0, resolved_top - y0))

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
    fig.text(left, title_y, title, fontsize=title_pt, fontweight="bold", color=INK_PRIMARY, ha="left", va="top")
    if subtitle:
        fig.text(left, sub_y, subtitle, fontsize=sub_pt, color=INK_MUTED, ha="left", va="top")


def source_footer(fig, text: str, *, left: float = 0.03, fontsize: float = 6.0) -> None:
    """Add an unobtrusive bottom footer, preserving top rect while sizing bottom padding in points."""
    fig_h_pt = max(float(fig.get_figheight()) * 72.0, 72.0)
    n_lines = text.count("\n") + 1
    pad_bottom = (n_lines * fontsize * 1.3 + 7.0) / fig_h_pt

    le = fig.get_layout_engine()
    if le is not None and hasattr(le, "set"):
        cur = _get_layout_rect(le)
        y0 = max(cur[1], pad_bottom)
        y_top = cur[1] + cur[3]
        if y_top > y0 + 0.12:
            le.set(rect=(0.0, y0, 1.0, y_top - y0))
    fig.text(left, 4.0 / fig_h_pt, text, fontsize=fontsize, color=INK_MUTED, ha="left", va="bottom")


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
    """Draw a zero-pad card with clipped left accent bar and containment-tagged text; returns exact (x0, y0, x1, y1)."""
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
        bar = Rectangle((x0, y0), bar_w, h, facecolor=accent, edgecolor="none", zorder=3)
        ax.add_patch(bar)
        bar.set_clip_path(patch)
    if body:
        t1 = ax.text(cx, cy + 0.16 * h, title, ha="center", va="center", fontsize=title_pt, fontweight="bold", color=title_color, zorder=4)
        t2 = ax.text(cx, cy - 0.18 * h, body, ha="center", va="center", fontsize=body_pt, color=body_color, zorder=4)
        t1._figurista_box_patch = patch
        t2._figurista_box_patch = patch
    else:
        t1 = ax.text(cx, cy, title, ha="center", va="center", fontsize=title_pt, fontweight="bold", color=title_color, zorder=4)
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
        rgb = im.convert("RGB")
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
