"""Obstacle-aware spatial layout solver and convex 1D label packer for Figurista."""
from __future__ import annotations

import inspect
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from matplotlib import patheffects
from matplotlib.collections import PathCollection
from matplotlib.text import Annotation, Text

from figurista.style import INK_MUTED, INK_PRIMARY, Z_LABEL
from figurista.typography import measure_text_px


def _caller_source() -> tuple[str, int] | None:
    """Capture first non-figurista caller (filepath, lineno) for surgical diagnostics."""
    frame = inspect.currentframe()
    try:
        cur = frame.f_back if frame is not None else None
        while cur is not None:
            fname = cur.f_code.co_filename
            norm = fname.replace("\\", "/")
            if "/figurista/" not in norm and not norm.endswith("/figurista.py"):
                return (str(Path(fname)), int(cur.f_lineno))
            cur = cur.f_back
        return None
    finally:
        del frame


def pack_labels_1d(targets: list[float], min_sep: float, lo: float, hi: float) -> list[float]:
    """Exact O(n) Pool Adjacent Violators Algorithm (PAVA) enforcing min_sep inside [lo, hi]."""
    n = len(targets)
    if n == 0:
        return []
    if n == 1:
        return [float(min(max(targets[0], lo), hi))]
    lo_f, hi_f = float(min(lo, hi)), float(max(lo, hi))
    sep = max(float(min_sep), 0.0)
    order = sorted(range(n), key=lambda i: float(targets[i]))
    if (n - 1) * sep >= (hi_f - lo_f):
        even = np.linspace(lo_f, hi_f, n)
        out = [0.0] * n
        for rank, orig_i in enumerate(order):
            out[orig_i] = float(even[rank])
        return out

    z_hi = hi_f - (n - 1) * sep
    blocks: list[list[float]] = []  # [sum_z, count]
    for rank, orig_i in enumerate(order):
        z_val = float(targets[orig_i]) - rank * sep
        blocks.append([z_val, 1.0])
        while len(blocks) >= 2:
            m_prev = min(max(blocks[-2][0] / blocks[-2][1], lo_f), z_hi)
            m_curr = min(max(blocks[-1][0] / blocks[-1][1], lo_f), z_hi)
            if m_prev > m_curr:
                b_last = blocks.pop()
                blocks[-1][0] += b_last[0]
                blocks[-1][1] += b_last[1]
            else:
                break

    packed_sorted: list[float] = []
    rank = 0
    for s_val, cnt in blocks:
        mean_z = min(max(s_val / cnt, lo_f), z_hi)
        for _ in range(int(cnt)):
            packed_sorted.append(float(mean_z + rank * sep))
            rank += 1

    out = [0.0] * n
    for rank, orig_i in enumerate(order):
        out[orig_i] = packed_sorted[rank]
    return out


def _segments_intersect(
    a: tuple[float, float],
    b: tuple[float, float],
    c: tuple[float, float],
    d: tuple[float, float],
) -> bool:
    """Return True if open 2D segments AB and CD strictly cross each other."""
    def _cross(p: tuple[float, float], q: tuple[float, float], r: tuple[float, float]) -> float:
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    o1, o2 = _cross(a, b, c), _cross(a, b, d)
    o3, o4 = _cross(c, d, a), _cross(c, d, b)
    return (o1 * o2 < -1e-6) and (o3 * o4 < -1e-6)


@dataclass
class ObstacleGrid:
    """Display-space occupancy grid over an Axes with O(1) summed-area box queries."""

    occupancy: np.ndarray  # shape (H, W) float32
    sat: np.ndarray  # shape (H+1, W+1) summed-area table
    x0: float
    y0: float
    x1: float
    y1: float
    leaders: tuple[tuple[tuple[float, float], tuple[float, float]], ...] = field(default_factory=tuple)

    @property
    def height(self) -> int:
        return int(self.occupancy.shape[0])

    @property
    def width(self) -> int:
        return int(self.occupancy.shape[1])

    @property
    def cell_w(self) -> float:
        return max((self.x1 - self.x0) / max(self.width, 1), 1e-6)

    @property
    def cell_h(self) -> float:
        return max((self.y1 - self.y0) / max(self.height, 1), 1e-6)

    def px_to_cell(self, x_px: float, y_px: float) -> tuple[int, int]:
        c = int(np.clip((x_px - self.x0) / self.cell_w, 0, self.width - 1))
        r = int(np.clip((y_px - self.y0) / self.cell_h, 0, self.height - 1))
        return (r, c)

    def cell_center_px(self, r: float, c: float) -> tuple[float, float]:
        return (self.x0 + (c + 0.5) * self.cell_w, self.y0 + (r + 0.5) * self.cell_h)

    def box_score(self, r0: int, c0: int, r1: int, c1: int) -> float:
        r0c, r1c = max(0, r0), min(self.height, r1)
        c0c, c1c = max(0, c0), min(self.width, c1)
        if r1c <= r0c or c1c <= c0c:
            return 0.0
        return float(self.sat[r1c, c1c] - self.sat[r0c, c1c] - self.sat[r1c, c0c] + self.sat[r0c, c0c])

    def segment_hits(
        self,
        p0_px: tuple[float, float],
        p1_px: tuple[float, float],
        *,
        standoff_start_px: float | None = None,
        standoff_end_px: float = 6.0,
    ) -> float:
        """Count unique occupied grid cells along segment p0->p1 using fixed pixel standoffs (length-invariant)."""
        dx = p1_px[0] - p0_px[0]
        dy = p1_px[1] - p0_px[1]
        length = math.hypot(dx, dy)
        s0 = float(standoff_start_px) if standoff_start_px is not None else max(1.6 * math.hypot(self.cell_w, self.cell_h), 10.0)
        s1 = max(float(standoff_end_px), 4.0)
        if length <= s0 + s1 + 1.0:
            return 0.0
        t0 = s0 / length
        t1 = 1.0 - s1 / length
        step_px = max(min(self.cell_w, self.cell_h) * 0.85, 2.0)
        n_steps = min(max(int(math.ceil((length - s0 - s1) / step_px)) + 1, 2), 96)
        ts = np.linspace(t0, t1, n_steps)
        xs = p0_px[0] + ts * dx
        ys = p0_px[1] + ts * dy
        cs = np.clip(((xs - self.x0) / self.cell_w).astype(int), 0, self.width - 1)
        rs = np.clip(((ys - self.y0) / self.cell_h).astype(int), 0, self.height - 1)
        seen = set(zip(rs.tolist(), cs.tolist()))
        return float(sum(float(self.occupancy[r, c]) for r, c in seen))

    @classmethod
    def from_axes(cls, ax, *, rows: int = 72, cols: int = 96) -> "ObstacleGrid":
        ax.figure.canvas.draw()
        rend = ax.figure.canvas.get_renderer()
        bb = ax.get_window_extent(rend)
        x0, y0, x1, y1 = float(bb.x0), float(bb.y0), float(bb.x1), float(bb.y1)
        occ = np.zeros((rows, cols), dtype=np.float32)
        cw = max((x1 - x0) / cols, 1e-6)
        ch = max((y1 - y0) / rows, 1e-6)

        def _mark_pts(pts: np.ndarray, weight: float = 1.0, pad: int = 0) -> None:
            if len(pts) == 0:
                return
            valid = np.all(np.isfinite(pts), axis=1)
            pts = pts[valid]
            if len(pts) == 0:
                return
            cs = np.floor((pts[:, 0] - x0) / cw).astype(int)
            rs = np.floor((pts[:, 1] - y0) / ch).astype(int)
            inside = (cs >= 0) & (cs < cols) & (rs >= 0) & (rs < rows)
            for r, c in zip(rs[inside], cs[inside]):
                if pad <= 0:
                    occ[r, c] += weight
                else:
                    r_lo, r_hi = max(0, r - pad), min(rows, r + pad + 1)
                    c_lo, c_hi = max(0, c - pad), min(cols, c + pad + 1)
                    occ[r_lo:r_hi, c_lo:c_hi] += weight

        def _mark_box(bx0: float, by0: float, bx1: float, by1: float, weight: float = 1.5) -> None:
            c_lo = max(0, int(math.floor((bx0 - x0) / cw)))
            c_hi = min(cols, int(math.ceil((bx1 - x0) / cw)))
            r_lo = max(0, int(math.floor((by0 - y0) / ch)))
            r_hi = min(rows, int(math.ceil((by1 - y0) / ch)))
            if r_hi > r_lo and c_hi > c_lo:
                occ[r_lo:r_hi, c_lo:c_hi] += weight

        # 1. Plotted Line2D curves (unit-safe get_xydata + segment interpolation)
        for ln in ax.lines:
            if not ln.get_visible() or ln.get_transform() != ax.transData or float(ln.get_zorder()) <= 0.6:
                continue
            try:
                xy = np.asarray(ln.get_xydata(), dtype=float)
            except (TypeError, ValueError):
                continue
            if xy.ndim != 2 or len(xy) < 2:
                continue
            disp = ax.transData.transform(xy)
            weight = 2.2 if (ln.get_linestyle() == "-" and float(ln.get_linewidth() or 0.0) >= 1.0) else 1.8
            _mark_pts(disp, weight=weight)
            # Sample between vertices so straight segments/brackets also populate intermediate cells
            for p_a, p_b in zip(disp[:-1], disp[1:]):
                if not (np.all(np.isfinite(p_a)) and np.all(np.isfinite(p_b))):
                    continue
                dist_cells = max(abs(p_b[0] - p_a[0]) / cw, abs(p_b[1] - p_a[1]) / ch)
                steps = min(max(int(dist_cells * 1.5), 2), 80)
                if steps > 2:
                    seg = np.column_stack([np.linspace(p_a[0], p_b[0], steps), np.linspace(p_a[1], p_b[1], steps)])
                    _mark_pts(seg, weight=weight)

        # 2. Scatter / beeswarm PathCollections (exact cell marking; candidate box margin_px handles clearance)
        for col in ax.collections:
            if isinstance(col, PathCollection) and col.get_visible():
                offs = col.get_offsets()
                if len(offs):
                    disp = col.get_offset_transform().transform(offs)
                    _mark_pts(disp, weight=1.5, pad=0)

        # 3. Data patches (bars, boxes) — ignore subtle low-alpha background bands
        for patch in ax.patches:
            if not patch.get_visible():
                continue
            alpha = patch.get_alpha()
            if (alpha is not None and float(alpha) <= 0.16) or float(patch.get_zorder()) <= 0.6:
                continue
            try:
                pbb = patch.get_window_extent(rend)
                if pbb.width > 1.0 and pbb.height > 1.0:
                    _mark_box(pbb.x0, pbb.y0, pbb.x1, pbb.y1, weight=1.25)
            except Exception:
                continue

        # 4. Existing interior texts (glyph-only bounds + existing Annotation leader segments)
        skip = {id(ax.title), id(ax._left_title), id(ax._right_title), id(ax.xaxis.label), id(ax.yaxis.label)}
        leaders: list[tuple[tuple[float, float], tuple[float, float]]] = []
        for tx in ax.texts:
            if id(tx) in skip or not tx.get_visible() or not tx.get_text().strip():
                continue
            try:
                tbb = Text.get_window_extent(tx, rend) if isinstance(tx, Text) else tx.get_window_extent(rend)
                _mark_box(tbb.x0 - 2.0, tbb.y0 - 2.0, tbb.x1 + 2.0, tbb.y1 + 2.0, weight=3.0)
                if isinstance(tx, Annotation) and getattr(tx, "arrowprops", None) and tx.xycoords == "data":
                    xy_px = ax.transData.transform(tx.xy)
                    if np.all(np.isfinite(xy_px)):
                        p_a = (float(xy_px[0]), float(xy_px[1]))
                        p_b = (0.5 * (float(tbb.x0) + float(tbb.x1)), 0.5 * (float(tbb.y0) + float(tbb.y1)))
                        leaders.append((p_a, p_b))
                        dist_c = max(abs(p_b[0] - p_a[0]) / cw, abs(p_b[1] - p_a[1]) / ch)
                        steps = min(max(int(dist_c * 1.5), 2), 48)
                        if steps > 2:
                            seg = np.column_stack([np.linspace(p_a[0], p_b[0], steps), np.linspace(p_a[1], p_b[1], steps)])
                            _mark_pts(seg[1:-1], weight=1.5)
            except Exception:
                continue

        sat = np.pad(occ, ((1, 0), (1, 0)), mode="constant").cumsum(axis=0).cumsum(axis=1)
        return cls(occupancy=occ, sat=sat, x0=x0, y0=y0, x1=x1, y1=y1, leaders=tuple(leaders))


def find_free_pocket(
    ax,
    box_w_px: float,
    box_h_px: float,
    *,
    anchor_data: tuple[float, float] | None = None,
    prefer: str = "nearest",
    margin_px: float = 4.0,
    grid: ObstacleGrid | None = None,
    bounds_data: tuple[float, float, float, float] | None = None,
) -> tuple[float, float]:
    """Find optimal obstacle-free (x_data, y_data) center for a text box inside ax (or optional data bounds)."""
    g = grid if grid is not None else ObstacleGrid.from_axes(ax)
    bw = max(1, min(g.width - 2, int(math.ceil((box_w_px + 2.0 * margin_px) / g.cell_w))))
    bh = max(1, min(g.height - 2, int(math.ceil((box_h_px + 2.0 * margin_px) / g.cell_h))))

    r_lo_lim, r_hi_lim = 1, max(1, g.height - bh - 1)
    c_lo_lim, c_hi_lim = 1, max(1, g.width - bw - 1)
    if bounds_data is not None:
        bx0_d, bx1_d, by0_d, by1_d = bounds_data
        p0 = ax.transData.transform((bx0_d, by0_d))
        p1 = ax.transData.transform((bx1_d, by1_d))
        px_lo, px_hi = min(float(p0[0]), float(p1[0])), max(float(p0[0]), float(p1[0]))
        py_lo, py_hi = min(float(p0[1]), float(p1[1])), max(float(p0[1]), float(p1[1]))
        c_min_b = max(1, int(math.ceil((px_lo - g.x0) / g.cell_w)))
        c_max_b = min(c_hi_lim, int(math.floor((px_hi - g.x0) / g.cell_w)) - bw)
        r_min_b = max(1, int(math.ceil((py_lo - g.y0) / g.cell_h)))
        r_max_b = min(r_hi_lim, int(math.floor((py_hi - g.y0) / g.cell_h)) - bh)
        if c_max_b >= c_min_b:
            c_lo_lim, c_hi_lim = c_min_b, c_max_b
        else:
            c_mid = int(np.clip(round(0.5 * (c_min_b + c_max_b)), 1, max(1, g.width - bw - 1)))
            c_lo_lim = c_hi_lim = c_mid
        if r_max_b >= r_min_b:
            r_lo_lim, r_hi_lim = r_min_b, r_max_b
        else:
            r_mid = int(np.clip(round(0.5 * (r_min_b + r_max_b)), 1, max(1, g.height - bh - 1)))
            r_lo_lim = r_hi_lim = r_mid

    rs = np.arange(r_lo_lim, r_hi_lim + 1)
    cs = np.arange(c_lo_lim, c_hi_lim + 1)
    rr, cc = np.meshgrid(rs, cs, indexing="ij")

    # O(1) vectorized obstacle sum for every candidate box position
    obs = g.sat[rr + bh, cc + bw] - g.sat[rr, cc + bw] - g.sat[rr + bh, cc] + g.sat[rr, cc]
    # Also reward breathing room in an expanded 1-cell halo around the box
    r_pad0 = np.maximum(0, rr - 1)
    c_pad0 = np.maximum(0, cc - 1)
    r_pad1 = np.minimum(g.height, rr + bh + 1)
    c_pad1 = np.minimum(g.width, cc + bw + 1)
    halo_obs = g.sat[r_pad1, c_pad1] - g.sat[r_pad0, c_pad1] - g.sat[r_pad1, c_pad0] + g.sat[r_pad0, c_pad0]

    center_x = g.x0 + (cc + 0.5 * bw) * g.cell_w
    center_y = g.y0 + (rr + 0.5 * bh) * g.cell_h
    diag = max(math.hypot(g.x1 - g.x0, g.y1 - g.y0), 1.0)

    if prefer == "top-left":
        tx_px, ty_px = g.x0 + 0.12 * (g.x1 - g.x0), g.y1 - 0.12 * (g.y1 - g.y0)
    elif prefer == "top-right":
        tx_px, ty_px = g.x1 - 0.12 * (g.x1 - g.x0), g.y1 - 0.12 * (g.y1 - g.y0)
    elif prefer == "bottom-left":
        tx_px, ty_px = g.x0 + 0.12 * (g.x1 - g.x0), g.y0 + 0.12 * (g.y1 - g.y0)
    elif prefer == "bottom-right":
        tx_px, ty_px = g.x1 - 0.12 * (g.x1 - g.x0), g.y0 + 0.12 * (g.y1 - g.y0)
    elif anchor_data is not None:
        a_px = ax.transData.transform(anchor_data)
        ax_p, ay_p = float(a_px[0]), float(a_px[1])
        w_ax, h_ax = g.x1 - g.x0, g.y1 - g.y0
        if prefer == "left":
            tx_px, ty_px = ax_p - 0.14 * w_ax, ay_p
        elif prefer == "right":
            tx_px, ty_px = ax_p + 0.14 * w_ax, ay_p
        elif prefer == "above":
            tx_px, ty_px = ax_p, ay_p + 0.14 * h_ax
        elif prefer == "below":
            tx_px, ty_px = ax_p, ay_p - 0.14 * h_ax
        else:
            tx_px, ty_px = ax_p, ay_p
    else:
        tx_px, ty_px = 0.5 * (g.x0 + g.x1), 0.5 * (g.y0 + g.y1)

    anchor_px = tuple(float(v) for v in ax.transData.transform(anchor_data)) if anchor_data is not None else None
    dist = np.hypot(center_x - tx_px, center_y - ty_px) / diag
    if anchor_px is not None:
        anchor_dist = np.hypot(center_x - anchor_px[0], center_y - anchor_px[1]) / diag
        too_close = np.where(anchor_dist < 0.065, (0.065 - anchor_dist) * 260.0, 0.0)
    else:
        too_close = 0.0

    # Vectorized full-grid leader-leader X-crossing rejection BEFORE candidate slicing
    cross_pen = np.zeros_like(cost_obs := obs * 10000.0)
    if anchor_px is not None and g.leaders:
        ax_p, ay_p = anchor_px
        ab_x = center_x - ax_p
        ab_y = center_y - ay_p
        for la, lb in g.leaders:
            cd_x = lb[0] - la[0]
            cd_y = lb[1] - la[1]
            o1 = ab_x * (la[1] - ay_p) - ab_y * (la[0] - ax_p)
            o2 = ab_x * (lb[1] - ay_p) - ab_y * (lb[0] - ax_p)
            o3 = cd_x * (ay_p - la[1]) - cd_y * (ax_p - la[0])
            o4 = cd_x * (center_y - la[1]) - cd_y * (center_x - la[0])
            hits = (o1 * o2 < -1e-6) & (o3 * o4 < -1e-6)
            cross_pen = np.where(hits, cross_pen + 25000.0, cross_pen)

    cost = cost_obs + cross_pen + halo_obs * 30.0 + dist * 320.0 + too_close

    # Tie-break top-120 non-crossing lowest-cost candidates with length-invariant obstacle ray-casting
    flat_idx = np.argsort(cost.ravel())[:120]
    best_idx = int(flat_idx[0])
    best_total = float("inf")
    end_standoff = 0.5 * math.hypot(box_w_px, box_h_px) + margin_px
    for idx in flat_idx:
        ri, ci = np.unravel_index(int(idx), cost.shape)
        c_val = float(cost[ri, ci])
        if anchor_px is not None:
            cand_px = (float(center_x[ri, ci]), float(center_y[ri, ci]))
            c_val += g.segment_hits(anchor_px, cand_px, standoff_end_px=end_standoff) * 260.0
        if c_val < best_total:
            best_total = c_val
            best_idx = int(idx)

    bi, bj = np.unravel_index(best_idx, cost.shape)
    px_best = (float(center_x[bi, bj]), float(center_y[bi, bj]))
    xd, yd = ax.transData.inverted().transform(px_best)
    return (float(xd), float(yd))


def smart_annotate(
    ax,
    xy: tuple[float, float],
    text: str,
    *,
    fontsize: float | None = None,
    color: str = INK_PRIMARY,
    fontweight: str = "normal",
    prefer: str = "nearest",
    halo: bool = True,
    bounds_data: tuple[float, float, float, float] | None = None,
):
    """Automatically place a collision-free Annotation with minimal leader crossings and source tagging."""
    from figurista.craft import _rc_font_pt

    pt = float(fontsize) if fontsize is not None else _rc_font_pt(-0.5, floor=5.0, fig=ax.figure)
    w_px, h_px = measure_text_px(ax, text, pt, fontweight=fontweight)
    tx, ty = find_free_pocket(ax, w_px, h_px, anchor_data=xy, prefer=prefer, bounds_data=bounds_data)
    ann = ax.annotate(
        text,
        xy=xy,
        xytext=(tx, ty),
        textcoords="data",
        ha="center",
        va="center",
        color=color,
        fontsize=pt,
        fontweight=fontweight,
        arrowprops={"arrowstyle": "-", "color": INK_MUTED, "lw": 0.6, "shrinkA": 2, "shrinkB": 2},
        zorder=Z_LABEL,
    )
    if halo:
        ann.set_path_effects([patheffects.withStroke(linewidth=2.4, foreground=ax.get_facecolor())])
    src = _caller_source()
    if src is not None:
        ann._figurista_src = src
    return ann


def smart_note(
    ax,
    text: str,
    *,
    corner: str = "auto",
    fontsize: float | None = None,
    color: str = INK_MUTED,
):
    """Place an interior statistical/legend note in the cleanest obstacle-free corner."""
    from figurista.craft import _rc_font_pt

    pt = float(fontsize) if fontsize is not None else _rc_font_pt(-0.5, floor=5.0, fig=ax.figure)
    g = ObstacleGrid.from_axes(ax)
    w_px, h_px = measure_text_px(ax, text, pt)
    bw = max(1, min(g.width - 2, int(math.ceil((w_px + 8.0) / g.cell_w))))
    bh = max(1, min(g.height - 2, int(math.ceil((h_px + 8.0) / g.cell_h))))

    slots = {
        "top-left": (0.025, 0.975, "left", "top", g.height - bh - 1, 1),
        "top-right": (0.975, 0.975, "right", "top", g.height - bh - 1, g.width - bw - 1),
        "bottom-left": (0.025, 0.035, "left", "bottom", 1, 1),
        "bottom-right": (0.975, 0.035, "right", "bottom", 1, g.width - bw - 1),
    }
    if corner in slots:
        chosen = slots[corner]
    else:
        chosen = min(
            slots.values(),
            key=lambda s: g.box_score(s[4], s[5], s[4] + bh, s[5] + bw),
        )
    tx = ax.text(
        chosen[0],
        chosen[1],
        text,
        transform=ax.transAxes,
        ha=chosen[2],
        va=chosen[3],
        fontsize=pt,
        color=color,
        zorder=Z_LABEL,
    )
    src = _caller_source()
    if src is not None:
        tx._figurista_src = src
    return tx


def auto_headroom(
    ax,
    *,
    brackets: int = 1,
    top_note: bool = False,
    extra_frac: float = 0.0,
) -> tuple[float, float]:
    """Expand upper y-limit cleanly based on plotted data max so brackets and top notes never collide."""
    cur_lo, cur_hi = ax.get_ylim()
    y_max_data = float("-inf")
    y_min_data = float("inf")

    for ln in ax.lines:
        if ln.get_visible() and ln.get_transform() == ax.transData and 0.6 < float(ln.get_zorder()) < Z_LABEL - 0.5:
            try:
                xy = np.asarray(ln.get_xydata(), dtype=float)
            except (TypeError, ValueError):
                continue
            if xy.ndim == 2 and len(xy):
                yd = xy[:, 1][np.isfinite(xy[:, 1])]
                if len(yd):
                    y_max_data = max(y_max_data, float(yd.max()))
                    y_min_data = min(y_min_data, float(yd.min()))

    for col in ax.collections:
        if isinstance(col, PathCollection) and col.get_visible():
            offs = col.get_offsets()
            if len(offs):
                yd = ax.transData.inverted().transform(col.get_offset_transform().transform(offs))[:, 1]
                yd = yd[np.isfinite(yd)]
                if len(yd):
                    y_max_data = max(y_max_data, float(yd.max()))
                    y_min_data = min(y_min_data, float(yd.min()))

    for patch in ax.patches:
        if patch.get_visible() and patch.get_transform() == ax.transData and hasattr(patch, "get_y") and hasattr(patch, "get_height"):
            py0 = float(patch.get_y())
            py1 = py0 + float(patch.get_height())
            y_max_data = max(y_max_data, max(py0, py1))
            y_min_data = min(y_min_data, min(py0, py1))

    if not math.isfinite(y_max_data):
        y_max_data = max(cur_lo, cur_hi)
    if not math.isfinite(y_min_data):
        y_min_data = min(cur_lo, cur_hi)

    head_frac = 0.13 * max(int(brackets), 0) + (0.11 if top_note else 0.0) + max(float(extra_frac), 0.0)
    is_log = ax.get_yscale() == "log"
    inverted = float(cur_lo) > float(cur_hi)

    if is_log:
        if inverted:
            lo_pos = max(min(float(cur_hi), y_min_data), 1e-12)
            hi_pos = max(float(cur_lo), y_max_data, lo_pos * 1.1)
            span_log = max(math.log10(hi_pos) - math.log10(lo_pos), 0.2)
            new_hi = min(float(cur_hi), 10.0 ** (math.log10(max(y_min_data, 1e-12)) - span_log * head_frac))
        else:
            lo_pos = max(min(float(cur_lo), y_min_data), 1e-12)
            hi_pos = max(y_max_data, float(cur_hi), lo_pos * 1.1)
            span_log = max(math.log10(hi_pos) - math.log10(lo_pos), 0.2)
            new_hi = max(float(cur_hi), 10.0 ** (math.log10(max(y_max_data, 1e-12)) + span_log * head_frac))
    elif inverted:
        span = max(max(float(cur_lo), y_max_data) - y_min_data, abs(cur_lo - cur_hi), 1e-6)
        new_hi = min(float(cur_hi), y_min_data - span * head_frac)
    else:
        span = max(y_max_data - min(cur_lo, y_min_data), abs(cur_hi - cur_lo), 1e-6)
        new_hi = max(float(cur_hi), y_max_data + span * head_frac)

    ax.set_ylim(float(cur_lo), float(new_hi))
    return (float(cur_lo), float(new_hi))
