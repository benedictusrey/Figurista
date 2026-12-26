"""Scientific imaging, micrograph contrast, ROI cropping, scale bars, and CVD-safe fluorescence engine."""
from __future__ import annotations

import math

import numpy as np
from matplotlib import patheffects
from matplotlib.patches import ConnectionPatch, Rectangle

from figurista.palette import _hex_to_rgb
from figurista.style import INK_PRIMARY, Z_INSET, Z_LABEL

_CVD_FLUOR_HEX = ["#d81b60", "#00bcd4", "#ffc107"]  # Magenta, Cyan, Amber (never red+green)
_NICE_BARS = [0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 50.0, 100.0, 200.0, 500.0, 1000.0]


def normalize_contrast(
    img: np.ndarray,
    *,
    p_low: float = 1.0,
    p_high: float = 99.5,
    gamma: float = 1.0,
) -> tuple[np.ndarray, float, float]:
    """Deterministic percentile contrast stretch returning (normalized_[0,1], vmin, vmax)."""
    arr = np.asarray(img, dtype=float)
    if arr.size == 0:
        return (arr.copy(), 0.0, 0.0)
    finite = arr[np.isfinite(arr)]
    if finite.size == 0:
        return (np.zeros_like(arr, dtype=float), 0.0, 0.0)
    vmin = float(np.percentile(finite, p_low))
    vmax = float(np.percentile(finite, p_high))
    if vmax <= vmin + 1e-12:
        return (np.zeros_like(arr, dtype=float), vmin, vmax)
    raw_norm = np.where(np.isfinite(arr), (arr - vmin) / (vmax - vmin), 0.0)
    norm = np.clip(raw_norm, 0.0, 1.0)
    if gamma != 1.0 and gamma > 0:
        norm = np.power(norm, float(gamma))
    return (norm, vmin, vmax)


def smart_crop_roi(
    img: np.ndarray,
    *,
    pad_frac: float = 0.18,
    threshold_pct: float = 80.0,
    square: bool = False,
) -> tuple[np.ndarray, tuple[int, int, int, int]]:
    """Tightly crop around foreground biological/signal structure, eliminating wasted noisy borders."""
    arr = np.asarray(img)
    if arr.ndim < 2:
        return (arr.copy(), (0, int(arr.shape[0]) if arr.ndim == 1 else 0, 0, 0))
    if arr.shape[0] < 4 or arr.shape[1] < 4:
        return (arr.copy(), (0, int(arr.shape[0]), 0, int(arr.shape[1])))
    gray = np.nanmean(arr.astype(float), axis=-1) if arr.ndim == 3 else arr.astype(float)
    h, w = gray.shape
    finite = gray[np.isfinite(gray)]
    if finite.size == 0:
        return (arr.copy(), (0, h, 0, w))
    bg = float(np.nanmedian(finite))
    diff = np.where(np.isfinite(gray), np.abs(gray - bg), 0.0)
    hi = float(np.nanpercentile(diff, threshold_pct))
    robust_max = float(np.nanpercentile(diff, 99.5))
    mask = diff > max(hi, robust_max * 0.25)
    if not np.any(mask):
        return (arr.copy(), (0, h, 0, w))

    # Reject isolated single-pixel hot dust via 3x3 neighborhood support
    padded = np.pad(mask.astype(np.int32), 1, mode="constant")
    nbr = sum(padded[dr : dr + h, dc : dc + w] for dr in range(3) for dc in range(3))
    clean_mask = mask & (nbr >= 3)
    if np.any(clean_mask):
        mask = clean_mask

    ys, xs = np.nonzero(mask)
    r0, r1 = int(ys.min()), int(ys.max()) + 1
    c0, c1 = int(xs.min()), int(xs.max()) + 1
    rh, cw = max(r1 - r0, 1), max(c1 - c0, 1)
    pad_r = max(2, int(round(rh * pad_frac)))
    pad_c = max(2, int(round(cw * pad_frac)))
    r0, r1 = max(0, r0 - pad_r), min(h, r1 + pad_r)
    c0, c1 = max(0, c0 - pad_c), min(w, c1 + pad_c)

    if square:
        side = min(max(r1 - r0, c1 - c0), min(h, w))
        rc = 0.5 * (r0 + r1)
        cc = 0.5 * (c0 + c1)
        r0 = int(np.clip(round(rc - 0.5 * side), 0, max(h - side, 0)))
        c0 = int(np.clip(round(cc - 0.5 * side), 0, max(w - side, 0)))
        r1 = min(h, r0 + side)
        c1 = min(w, c0 + side)

    return (arr[r0:r1, c0:c1].copy(), (r0, r1, c0, c1))


def smart_scale_bar(
    ax,
    img: np.ndarray,
    pixel_size_um: float,
    *,
    bar_um: float | None = None,
    corner: str = "auto",
    fontsize: float | None = None,
) -> dict:
    """Place a high-contrast scale bar in the lowest-variance corner of a micrograph."""
    from figurista.craft import _rc_font_pt

    arr = np.asarray(img, dtype=float)
    if arr.ndim < 2 or arr.shape[0] == 0 or arr.shape[1] == 0:
        raise ValueError("smart_scale_bar expects a non-empty 2D or 3D image array.")
    px_size = float(pixel_size_um)
    if not math.isfinite(px_size) or px_size <= 0.0:
        raise ValueError(f"pixel_size_um must be positive and finite, got {pixel_size_um!r}")
    gray = np.nanmean(arr, axis=-1) if arr.ndim == 3 else arr
    h, w = gray.shape[:2]
    total_w_um = w * px_size
    if bar_um is not None:
        chosen_um = float(bar_um)
        if not math.isfinite(chosen_um) or chosen_um <= 0.0 or chosen_um > 0.85 * total_w_um:
            raise ValueError(f"bar_um ({bar_um!r}) must lie strictly in (0, 0.85 * FOV={0.85 * total_w_um:.3g} um].")
    else:
        target = 0.20 * total_w_um
        exp = math.floor(math.log10(max(target, 1e-12)))
        cands = [m * (10.0 ** exp) for m in (0.5, 1.0, 2.0, 5.0, 10.0) if 0.04 * total_w_um <= m * (10.0 ** exp) <= 0.45 * total_w_um]
        chosen_um = min(cands, key=lambda b: abs(b - target)) if cands else target

    # Normalize corner luminance to [0, 1] to evaluate local contrast and variance
    finite_g = gray[np.isfinite(gray)]
    lo_g = float(finite_g.min()) if finite_g.size else 0.0
    hi_g = float(finite_g.max()) if finite_g.size else 0.0
    gn = np.where(np.isfinite(gray), (gray - lo_g) / max(hi_g - lo_g, 1e-9), 0.0) if hi_g > lo_g else np.zeros_like(gray)
    rh, cw = max(8, h // 4), max(12, w // 3)
    origin_lower = bool(ax.images) and getattr(ax.images[-1], "origin", "upper") == "lower"
    if origin_lower:
        patches = {
            "bottom-right": gn[:rh, max(0, w - cw) :],
            "bottom-left": gn[:rh, :cw],
            "top-right": gn[max(0, h - rh) :, max(0, w - cw) :],
            "top-left": gn[max(0, h - rh) :, :cw],
        }
    else:
        patches = {
            "bottom-right": gn[max(0, h - rh) :, max(0, w - cw) :],
            "bottom-left": gn[max(0, h - rh) :, :cw],
            "top-right": gn[:rh, max(0, w - cw) :],
            "top-left": gn[:rh, :cw],
        }
    if corner in patches:
        best_corner = corner
    else:
        # Prefer bottom corners slightly on tie while avoiding high-variance textured regions
        bias = {"bottom-right": 0.0, "bottom-left": 0.002, "top-right": 0.015, "top-left": 0.018}
        best_corner = min(patches, key=lambda k: float(np.nanvar(patches[k])) + bias[k])

    local_mean = float(np.nanmean(patches[best_corner]))
    fg_color = "#181c24" if local_mean > 0.62 else "#ffffff"
    halo_color = "#ffffff" if fg_color == "#181c24" else "#181c24"

    x0_ax, x1_ax = ax.get_xlim()
    y0_ax, y1_ax = ax.get_ylim()
    x_span = x1_ax - x0_ax
    y_span = y1_ax - y0_ax
    # Exact physical bar fraction — never silently clamp and falsify printed scale length
    bar_frac = chosen_um / total_w_um
    bar_len = abs(x_span) * bar_frac
    margin_x = abs(x_span) * 0.06
    margin_y = abs(y_span) * 0.075

    x_dir = 1.0 if x_span >= 0 else -1.0
    y_dir = 1.0 if y_span >= 0 else -1.0
    if "right" in best_corner:
        bx1 = x1_ax - x_dir * margin_x
        bx0 = bx1 - x_dir * bar_len
    else:
        bx0 = x0_ax + x_dir * margin_x
        bx1 = bx0 + x_dir * bar_len

    if "bottom" in best_corner:
        by = y0_ax + y_dir * margin_y
        ty = by + y_dir * (abs(y_span) * 0.032)
        va = "bottom"
    else:
        by = y1_ax - y_dir * margin_y
        ty = by - y_dir * (abs(y_span) * 0.032)
        va = "top"

    pt = float(fontsize) if fontsize is not None else _rc_font_pt(fig=ax.figure)
    rounded_um = round(chosen_um)
    bar_lbl = f"{int(rounded_um)} \u00b5m" if abs(chosen_um - rounded_um) < 1e-6 else f"{chosen_um:g} \u00b5m"

    ax.plot([bx0, bx1], [by, by], color=halo_color, linewidth=3.4, solid_capstyle="butt", zorder=Z_LABEL - 0.1)
    ax.plot([bx0, bx1], [by, by], color=fg_color, linewidth=2.0, solid_capstyle="butt", zorder=Z_LABEL)
    tx = ax.text(
        0.5 * (bx0 + bx1),
        ty,
        bar_lbl,
        color=fg_color,
        fontsize=pt,
        fontweight="bold",
        ha="center",
        va=va,
        zorder=Z_LABEL + 0.1,
    )
    tx.set_path_effects([patheffects.withStroke(linewidth=2.0, foreground=halo_color, alpha=0.8)])
    return {"corner": best_corner, "bar_um": chosen_um, "label": bar_lbl, "color": fg_color}


def composite_fluorescence(
    channels: dict[str, np.ndarray],
    *,
    palette: str = "cvd_safe",
) -> tuple[np.ndarray, dict[str, str]]:
    """Composite 1-3 2D fluorescence channels into a CVD-safe RGB uint8 image (magenta, cyan, amber)."""
    if palette != "cvd_safe":
        raise ValueError(f"Unsupported fluorescence palette '{palette}'; only 'cvd_safe' (magenta/cyan/amber) is supported.")
    if not channels or len(channels) > 3:
        raise ValueError(f"Expected 1 to 3 channels, got {len(channels)}")
    colors = _CVD_FLUOR_HEX[: len(channels)]
    first = np.asarray(next(iter(channels.values())), dtype=float)
    if first.ndim != 2:
        raise ValueError(f"Fluorescence channels must be 2D grayscale arrays, got shape {first.shape}")
    acc = np.zeros((*first.shape, 3), dtype=float)
    legend_map: dict[str, str] = {}

    for (name, raw), hex_c in zip(channels.items(), colors):
        arr_c = np.asarray(raw, dtype=float)
        if arr_c.ndim != 2 or arr_c.shape != first.shape:
            raise ValueError(f"Channel '{name}' shape {arr_c.shape} does not match expected 2D shape {first.shape}")
        norm, _, _ = normalize_contrast(arr_c)
        r, g, b = _hex_to_rgb(hex_c)
        acc[:, :, 0] += norm * (r / 255.0)
        acc[:, :, 1] += norm * (g / 255.0)
        acc[:, :, 2] += norm * (b / 255.0)
        legend_map[str(name)] = hex_c

    rgb = np.clip(np.round(acc * 255.0), 0, 255).astype(np.uint8)
    return (rgb, legend_map)


def add_zoom_inset(
    ax,
    img: np.ndarray,
    roi_xywh: tuple[float, float, float, float],
    *,
    inset_bounds: tuple[float, float, float, float] = (0.56, 0.56, 0.40, 0.40),
    extent: tuple[float, float, float, float] | None = None,
    cmap: str = "viridis",
    border_color: str = "#ffffff",
):
    """Draw a zoomed micrograph inset with ROI box and non-crossing connectors, matching parent y orientation."""
    rx, ry, rw, rh = [float(v) for v in roi_xywh]
    ax.add_patch(
        Rectangle(
            (rx, ry),
            rw,
            rh,
            facecolor="none",
            edgecolor=border_color,
            linewidth=1.1,
            linestyle="-",
            zorder=Z_INSET - 0.5,
        )
    )
    ax_in = ax.inset_axes(list(inset_bounds), zorder=Z_INSET)
    ax_in._figurista_inset = True
    arr_img = np.asarray(img)
    kwargs: dict[str, object] = {}
    if arr_img.ndim == 2:
        kwargs["cmap"] = cmap
        if ax.images:
            parent_im = ax.images[-1]
            kwargs["norm"] = parent_im.norm
            kwargs["origin"] = parent_im.origin
    elif ax.images:
        kwargs["origin"] = ax.images[-1].origin
    if extent is not None:
        kwargs["extent"] = list(extent)
    ax_in.imshow(arr_img, **kwargs)
    ax_in.set_xlim(rx, rx + rw)

    py0, py1 = ax.get_ylim()
    y_inverted = float(py0) > float(py1)
    if y_inverted:
        ax_in.set_ylim(ry + rh, ry)
        conn_pairs = [((rx, ry), (0.0, 1.0)), ((rx + rw, ry + rh), (1.0, 0.0))]
    else:
        ax_in.set_ylim(ry, ry + rh)
        conn_pairs = [((rx, ry + rh), (0.0, 1.0)), ((rx + rw, ry), (1.0, 0.0))]
    ax_in.set_xticks([])
    ax_in.set_yticks([])
    for sp in ax_in.spines.values():
        sp.set_edgecolor(border_color)
        sp.set_linewidth(1.0)

    # Crisp non-crossing corner connectors linking ROI to inset frame
    for (p_roi, p_in) in conn_pairs:
        con = ConnectionPatch(
            xyA=p_roi,
            coordsA=ax.transData,
            xyB=p_in,
            coordsB=ax_in.transAxes,
            color=border_color,
            linewidth=0.75,
            alpha=0.85,
            zorder=Z_INSET - 0.2,
        )
        ax.figure.add_artist(con)
    return ax_in
