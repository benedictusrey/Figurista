from __future__ import annotations

import contextlib
import warnings
from collections.abc import Iterator
from cycler import cycler
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

from figurista.palette import pick
from figurista.profiles import Profile, load_profile

MM_PER_INCH = 25.4


class FontMissing(Exception):
    """Raised when none of the requested fonts (nor Arimo fallback) are installed."""


def resolve_font(names: list[str]) -> str:
    """Resolve the first installed font from names, falling back to Arimo with warning or raising."""
    installed = {f.name.lower(): f.name for f in font_manager.fontManager.ttflist}
    for name in names:
        hit = installed.get(name.lower())
        if hit:
            return hit

    arimo = installed.get("arimo")
    if arimo:
        warnings.warn(
            f"None of {names} are installed; falling back to '{arimo}'.",
            UserWarning,
            stacklevel=2,
        )
        return arimo

    raise FontMissing(f"Missing required font(s): {', '.join(names)} (and fallback 'Arimo' not installed).")


def _clamp_label_pt(text_pt: tuple[float, float | None]) -> tuple[float, float]:
    lo, hi = text_pt
    label_pt = max(lo, 8.0)
    if hi is not None:
        label_pt = min(label_pt, hi)
    tick_pt = max(lo, label_pt - 1.0)
    return label_pt, tick_pt


def resolve_width_mm(profile: Profile, width: str) -> float:
    """Resolve figure width in mm from profile, falling back to neutral with a warning if empty."""
    widths = profile.widths_mm
    if not widths:
        neutral = load_profile("neutral")
        warnings.warn(
            f"Profile '{profile.name}' defines no column widths; using neutral widths.",
            UserWarning,
            stacklevel=3,
        )
        widths = neutral.widths_mm
    if width not in widths:
        raise ValueError(f"Width '{width}' not in {sorted(widths)} for profile '{profile.name}'.")
    return widths[width]


@contextlib.contextmanager
def figure(
    profile: Profile,
    width: str,
    height_mm: float,
    look: str = "colorful",
) -> Iterator[matplotlib.figure.Figure]:
    """Create a publication-styled Matplotlib figure at exact journal dimensions."""
    font_name = resolve_font(profile.fonts)
    width_mm = resolve_width_mm(profile, width)
    label_pt, tick_pt = _clamp_label_pt(profile.text_pt)
    inks = pick(5, look)
    min_lw = max(profile.min_line_pt or 0.5, 0.6)

    rc = {
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        "font.family": font_name,
        "font.sans-serif": [font_name],
        "mathtext.fontset": "custom",
        "mathtext.rm": font_name,
        "mathtext.it": f"{font_name}:italic",
        "mathtext.bf": f"{font_name}:bold",
        "font.size": label_pt,
        "axes.labelsize": label_pt,
        "axes.titlesize": label_pt,
        "xtick.labelsize": tick_pt,
        "ytick.labelsize": tick_pt,
        "legend.fontsize": tick_pt,
        "axes.grid": False,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": min_lw,
        "xtick.major.width": min_lw,
        "ytick.major.width": min_lw,
        "lines.linewidth": max(profile.min_line_pt or 0.75, 1.0),
        "axes.prop_cycle": cycler(color=[i.fill for i in inks]),
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    }
    fig = None
    with matplotlib.rc_context(rc):
        fig = plt.figure(
            figsize=(width_mm / MM_PER_INCH, height_mm / MM_PER_INCH),
            layout="constrained",
        )
        try:
            yield fig
        finally:
            if fig is not None:
                plt.close(fig)


def panel_label(ax, index: int, profile: Profile) -> None:
    """Place a journal-styled panel letter (a/A, b/B, ...) in the top-left of ax."""
    letter = chr(ord("a") + index)
    pl = profile.panel_label
    if pl is not None:
        text = letter.upper() if pl.case == "upper" else letter.lower()
        pt = pl.pt
        weight = pl.weight
    else:
        text = letter.lower()
        pt = 8.0
        weight = "bold"
    ax.text(
        -0.12,
        1.06,
        text,
        transform=ax.transAxes,
        fontsize=pt,
        fontweight=weight,
        va="bottom",
        ha="left",
    )
