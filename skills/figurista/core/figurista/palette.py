from __future__ import annotations

import math
import re
from dataclasses import dataclass

import numpy as np

FIVE: list[str] = ["#5c0d43", "#30613c", "#7679cb", "#e39e18", "#8be4fd"]
EDITORIAL: list[str] = ["#133c55", "#b83a2d", "#d99a1e", "#5c8ead", "#6e7782"]
GRAYS: list[str] = ["#262626", "#535353", "#808080", "#acacac", "#d9d9d9"]
OKABE_ITO: list[str] = [
    "#e69f00",
    "#56b4e9",
    "#009e73",
    "#f0e442",
    "#0072b2",
    "#d55e00",
    "#cc79a7",
    "#000000",
]

# Ordered subset indices into FIVE/EDITORIAL: 1 primary; 2 +warm accent; 3 +mid; 4 +fourth; 5 +context
_COLORFUL_ORDER = [0, 3, 2, 1, 4]
_EDITORIAL_ORDER = [0, 1, 2, 3, 4]
_GRAY_ORDERS = {
    1: [0],
    2: [0, 3],
    3: [0, 2, 4],
    4: [0, 1, 3, 4],
    5: [0, 1, 2, 3, 4],
}
_MARKERS = ["o", "s", "^", "D", "v"]
_LINESTYLES = ["-", "--", "-.", ":", (0, (3, 1, 1, 1))]
_STROKE_FALLBACKS = {
    "#8be4fd": "#0e7490",
    "#e39e18": "#946200",
    "#d99a1e": "#8f6208",
    "#d9d9d9": "#535353",
    "#acacac": "#535353",
}
_HEX_RE = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")

# Machado, Oliveira & Fernandes (2009) severity 1.0 CVD matrices in linear sRGB
_CVD_MATRICES = {
    "protan": np.array(
        [
            [0.152286, 1.052583, -0.204868],
            [0.114503, 0.786281, 0.099216],
            [-0.003882, -0.048116, 1.051998],
        ]
    ),
    "deutan": np.array(
        [
            [0.367322, 0.860646, -0.227968],
            [0.280085, 0.672501, 0.047413],
            [-0.011820, 0.042940, 0.968881],
        ]
    ),
    "tritan": np.array(
        [
            [1.255528, -0.076749, -0.178779],
            [-0.078411, 0.930809, 0.147602],
            [0.004733, 0.691367, 0.303900],
        ]
    ),
}

_SRGB_TO_XYZ = np.array(
    [
        [0.4124564, 0.3575761, 0.1804375],
        [0.2126729, 0.7151522, 0.0721750],
        [0.0193339, 0.1191920, 0.9503041],
    ]
)
_D65_WHITE = np.array([0.95047, 1.00000, 1.08883])


class TooManySeries(Exception):
    """Raised when more than five series are requested in a palette-limited look."""


@dataclass(frozen=True)
class Ink:
    fill: str
    edge: str
    stroke: str
    marker: str
    linestyle: str | tuple


@dataclass(frozen=True)
class PaletteAudit:
    min_delta_e: float
    min_delta_l: float
    contrast: dict[str, float]
    per_cvd_delta_e: dict[str, float] | None = None


def _hex_to_rgb(hex_color: str) -> np.ndarray:
    s = hex_color.strip()
    if not _HEX_RE.match(s):
        raise ValueError(f"Invalid hex colour '{hex_color}'; expected #RGB or #RRGGBB.")
    h = s[1:]
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return np.array([int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)], dtype=float)


def _srgb_to_linear(rgb: np.ndarray) -> np.ndarray:
    return np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)


def _linear_to_srgb(lin: np.ndarray) -> np.ndarray:
    lin = np.clip(lin, 0.0, 1.0)
    return np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * (lin ** (1.0 / 2.4)) - 0.055)


def _rgb_to_lab(rgb: np.ndarray) -> np.ndarray:
    lin = _srgb_to_linear(np.asarray(rgb, dtype=float))
    xyz = lin @ _SRGB_TO_XYZ.T
    scaled = xyz / _D65_WHITE
    eps = 216.0 / 24389.0
    kappa = 24389.0 / 27.0
    f = np.where(scaled > eps, np.cbrt(scaled), (kappa * scaled + 16.0) / 116.0)
    L = 116.0 * f[..., 1] - 16.0
    a = 500.0 * (f[..., 0] - f[..., 1])
    b = 200.0 * (f[..., 1] - f[..., 2])
    return np.stack([L, a, b], axis=-1)


def _ciede2000(lab1: np.ndarray, lab2: np.ndarray) -> float:
    L1, a1, b1 = float(lab1[0]), float(lab1[1]), float(lab1[2])
    L2, a2, b2 = float(lab2[0]), float(lab2[1]), float(lab2[2])

    C1 = math.hypot(a1, b1)
    C2 = math.hypot(a2, b2)
    C_bar = 0.5 * (C1 + C2)
    C_bar7 = C_bar**7
    G = 0.5 * (1.0 - math.sqrt(C_bar7 / (C_bar7 + 25.0**7)))

    a1p = (1.0 + G) * a1
    a2p = (1.0 + G) * a2
    C1p = math.hypot(a1p, b1)
    C2p = math.hypot(a2p, b2)

    def _hp(x: float, y: float) -> float:
        if x == 0.0 and y == 0.0:
            return 0.0
        ang = math.degrees(math.atan2(y, x))
        return ang + 360.0 if ang < 0.0 else ang

    h1p = _hp(a1p, b1)
    h2p = _hp(a2p, b2)

    dLp = L2 - L1
    dCp = C2p - C1p
    if C1p * C2p == 0.0:
        dhp = 0.0
    else:
        dh = h2p - h1p
        if abs(dh) <= 180.0:
            dhp = dh
        elif dh > 180.0:
            dhp = dh - 360.0
        else:
            dhp = dh + 360.0
    dHp = 2.0 * math.sqrt(C1p * C2p) * math.sin(math.radians(0.5 * dhp))

    Lbp = 0.5 * (L1 + L2)
    Cbp = 0.5 * (C1p + C2p)
    if C1p * C2p == 0.0:
        hbp = h1p + h2p
    elif abs(h1p - h2p) <= 180.0:
        hbp = 0.5 * (h1p + h2p)
    elif (h1p + h2p) < 360.0:
        hbp = 0.5 * (h1p + h2p + 360.0)
    else:
        hbp = 0.5 * (h1p + h2p - 360.0)

    T = (
        1.0
        - 0.17 * math.cos(math.radians(hbp - 30.0))
        + 0.24 * math.cos(math.radians(2.0 * hbp))
        + 0.32 * math.cos(math.radians(3.0 * hbp + 6.0))
        - 0.20 * math.cos(math.radians(4.0 * hbp - 63.0))
    )
    dtheta = 30.0 * math.exp(-(((hbp - 275.0) / 25.0) ** 2))
    Cbp7 = Cbp**7
    RC = 2.0 * math.sqrt(Cbp7 / (Cbp7 + 25.0**7))
    L50_2 = (Lbp - 50.0) ** 2
    SL = 1.0 + (0.015 * L50_2) / math.sqrt(20.0 + L50_2)
    SC = 1.0 + 0.045 * Cbp
    SH = 1.0 + 0.015 * Cbp * T
    RT = -math.sin(math.radians(2.0 * dtheta)) * RC

    tL = dLp / SL
    tC = dCp / SC
    tH = dHp / SH
    return math.sqrt(tL * tL + tC * tC + tH * tH + RT * tC * tH)


def _contrast_on_white(rgb: np.ndarray) -> float:
    lin = _srgb_to_linear(rgb)
    lum = 0.2126 * float(lin[0]) + 0.7152 * float(lin[1]) + 0.0722 * float(lin[2])
    return 1.05 / (lum + 0.05)


def _safe_stroke(fill: str) -> str:
    low = fill.lower()
    if low in _STROKE_FALLBACKS:
        return _STROKE_FALLBACKS[low]
    rgb = _hex_to_rgb(low)
    if _contrast_on_white(rgb) >= 3.0:
        return low
    dark = np.clip(rgb * 0.55, 0.0, 1.0)
    return "#{:02x}{:02x}{:02x}".format(*(int(round(c * 255)) for c in dark))


def simulate_rgb(rgb: np.ndarray, mode: str) -> np.ndarray:
    """Simulate color vision deficiency ('protan'/'deutan'/'tritan') or BT.709 grayscale ('gray') on sRGB [0..1]."""
    arr = np.asarray(rgb, dtype=float)
    lin = _srgb_to_linear(arr)
    if mode == "gray":
        lum = 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]
        return _linear_to_srgb(np.stack([lum, lum, lum], axis=-1))
    if mode not in _CVD_MATRICES:
        raise ValueError(f"Unknown simulation mode '{mode}'; expected 'gray' or {sorted(_CVD_MATRICES)}.")
    return _linear_to_srgb(lin @ _CVD_MATRICES[mode].T)


def simulate_hex(hex_color: str, mode: str) -> str:
    """Simulate a single hex colour under 'protan', 'deutan', 'tritan', or 'gray'."""
    sim = simulate_rgb(_hex_to_rgb(hex_color), mode)
    return "#{:02x}{:02x}{:02x}".format(*(int(round(float(v) * 255)) for v in np.clip(sim, 0.0, 1.0)))


def audit(colors: list[str]) -> PaletteAudit:
    """Measure pairwise CIEDE2000 (normal + CVD), grayscale ΔL*, and white contrast."""
    if not colors:
        return PaletteAudit(min_delta_e=0.0, min_delta_l=0.0, contrast={}, per_cvd_delta_e={})

    rgb = np.array([_hex_to_rgb(c) for c in colors])
    contrast = {c: _contrast_on_white(rgb[i]) for i, c in enumerate(colors)}

    if len(colors) < 2:
        return PaletteAudit(
            min_delta_e=float("inf"),
            min_delta_l=float("inf"),
            contrast=contrast,
            per_cvd_delta_e={k: float("inf") for k in _CVD_MATRICES},
        )

    lab_normal = _rgb_to_lab(rgb)
    min_dl = min(
        abs(float(lab_normal[i, 0]) - float(lab_normal[j, 0]))
        for i in range(len(colors))
        for j in range(i + 1, len(colors))
    )

    per_cvd: dict[str, float] = {}
    for kind in _CVD_MATRICES:
        lab_cvd = _rgb_to_lab(simulate_rgb(rgb, kind))
        per_cvd[kind] = min(
            _ciede2000(lab_cvd[i], lab_cvd[j])
            for i in range(len(colors))
            for j in range(i + 1, len(colors))
        )

    normal_min = min(
        _ciede2000(lab_normal[i], lab_normal[j])
        for i in range(len(colors))
        for j in range(i + 1, len(colors))
    )
    min_de = min([normal_min, *per_cvd.values()])
    return PaletteAudit(min_delta_e=min_de, min_delta_l=min_dl, contrast=contrast, per_cvd_delta_e=per_cvd)


def pick(n: int, look: str = "journal", accent: str | None = None) -> list[Ink]:
    """Return n inks (fill, edge, stroke, marker, linestyle) for the chosen Figurista look."""
    if n < 1:
        raise ValueError("n must be >= 1")
    norm = look.lower()
    if norm == "fierce":
        norm = "editorial"

    if norm == "spotlight":
        focal = accent or FIVE[0]
        _hex_to_rgb(focal)
        inks = [
            Ink(
                fill=focal,
                edge="#262626" if _contrast_on_white(_hex_to_rgb(focal)) < 3.0 else focal,
                stroke=_safe_stroke(focal),
                marker=_MARKERS[0],
                linestyle=_LINESTYLES[0],
            )
        ]
        context_fills = ["#7c848e", "#9aa1aa", "#b2b8c0"]
        for idx in range(1, n):
            cf = context_fills[(idx - 1) % len(context_fills)]
            inks.append(
                Ink(
                    fill=cf,
                    edge="#4a5160",
                    stroke="#535c68",
                    marker=_MARKERS[idx % len(_MARKERS)],
                    linestyle=_LINESTYLES[idx % len(_LINESTYLES)],
                )
            )
        return inks

    if norm not in {"journal", "colorful", "editorial", "monochrome"}:
        raise ValueError(
            f"Unknown look '{look}'. Expected journal, colorful, editorial, monochrome, or spotlight."
        )

    if n > 5:
        raise TooManySeries(
            f"Requested {n} series for '{look}', max is 5. Use small panels, direct labels, or highlight one series."
        )

    if norm == "monochrome":
        fills = [GRAYS[idx] for idx in _GRAY_ORDERS[n]]
    elif norm == "editorial":
        fills = [EDITORIAL[idx] for idx in _EDITORIAL_ORDER[:n]]
    else:
        fills = [FIVE[idx] for idx in _COLORFUL_ORDER[:n]]

    inks: list[Ink] = []
    for i, fill in enumerate(fills):
        edge = "#262626" if _contrast_on_white(_hex_to_rgb(fill)) < 3.0 else fill
        inks.append(
            Ink(
                fill=fill,
                edge=edge,
                stroke=_safe_stroke(fill),
                marker=_MARKERS[i],
                linestyle=_LINESTYLES[i],
            )
        )
    return inks
