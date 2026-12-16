from __future__ import annotations

import contextlib
import os
import warnings
from collections.abc import Iterator
from cycler import cycler
import matplotlib
if matplotlib.get_backend().lower() in {"tkagg", "qt5agg", "qtagg", "macosx", "wxagg"} and not os.environ.get("FIGURISTA_INTERACTIVE"):
    matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.text import Text
from matplotlib.transforms import ScaledTranslation

from figurista.palette import pick
from figurista.profiles import Profile, load_profile

MM_PER_INCH = 25.4

INK_PRIMARY = "#181c24"
INK_MUTED = "#4a5160"
INK_SPINE = "#3a414d"
INK_GRID = "#eceff3"
PAPER_EDITORIAL = "#faf7f2"

# Standard vertical drawing layers (Rougier + Datawrapper stack)
Z_BAND = 0.0
Z_GRID = 0.5
Z_REF = 1.5
Z_CI = 2.0
Z_DATA = 3.0
Z_SUMMARY = 4.5
Z_LABEL = 6.0
Z_INSET = 7.0


class FontMissing(Exception):
    """Raised when none of the requested fonts (or portable fallbacks) are installed."""


def resolve_font(names: list[str], allow_dejavu: bool = False) -> str:
    """Resolve first installed font, falling back to Arimo, Liberation Sans, or neutral DejaVu Sans."""
    installed = {f.name.lower(): f.name for f in font_manager.fontManager.ttflist}
    for name in names:
        hit = installed.get(name.lower())
        if hit:
            return hit

    for fb in ("arimo", "liberation sans"):
        hit = installed.get(fb)
        if hit:
            warnings.warn(
                f"None of {names} are installed; falling back to '{hit}'.",
                UserWarning,
                stacklevel=2,
            )
            return hit

    if allow_dejavu and "dejavu sans" in installed:
        hit = installed["dejavu sans"]
        warnings.warn(
            f"None of {names} are installed; falling back to '{hit}' for neutral profile.",
            UserWarning,
            stacklevel=2,
        )
        return hit

    raise FontMissing(
        f"Missing required font(s): {', '.join(names)} (no Arimo/Liberation Sans fallback installed)."
    )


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
    look: str = "journal",
    mode: str | None = None,
) -> Iterator[matplotlib.figure.Figure]:
    """Create a publication-crafted Matplotlib figure at exact journal dimensions."""
    if height_mm <= 0:
        raise ValueError(f"height_mm must be > 0, got {height_mm}")
    resolved_mode = mode or ("editorial" if look.lower() in {"editorial", "fierce"} else "journal")
    font_name = resolve_font(profile.fonts, allow_dejavu=(profile.name == "neutral"))
    width_mm = resolve_width_mm(profile, width)
    label_pt, tick_pt = _clamp_label_pt(profile.text_pt)
    title_pt = label_pt if profile.text_pt[1] is not None else max(label_pt + 1.0, 9.0)
    inks = pick(5, look)
    min_lw = max(profile.min_line_pt or 0.5, 0.6)

    forbids_grid = any("gridline" in f.lower() for f in profile.forbids)
    use_grid = resolved_mode == "editorial" and not forbids_grid
    paper = PAPER_EDITORIAL if (resolved_mode == "editorial" and profile.name == "neutral") else "white"

    prop_cyc = cycler(color=[i.stroke for i in inks])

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
        "text.color": INK_PRIMARY,
        "axes.labelsize": label_pt,
        "axes.labelcolor": INK_PRIMARY,
        "axes.titlesize": title_pt,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.titlepad": 6.0,
        "xtick.labelsize": tick_pt,
        "ytick.labelsize": tick_pt,
        "xtick.color": INK_MUTED,
        "ytick.color": INK_MUTED,
        "xtick.major.size": 3.0,
        "ytick.major.size": 3.0,
        "xtick.major.pad": 3.5,
        "ytick.major.pad": 3.5,
        "legend.fontsize": tick_pt,
        "legend.frameon": False,
        "axes.grid": use_grid,
        "axes.grid.axis": "y",
        "grid.color": INK_GRID,
        "grid.linestyle": "--",
        "grid.linewidth": min_lw,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": INK_SPINE,
        "axes.linewidth": min_lw,
        "xtick.major.width": min_lw,
        "ytick.major.width": min_lw,
        "lines.linewidth": max(profile.min_line_pt or 0.75, 1.25),
        "lines.solid_capstyle": "round",
        "axes.prop_cycle": prop_cyc,
        "figure.facecolor": paper,
        "axes.facecolor": paper,
    }
    fig = None
    with matplotlib.rc_context(rc):
        fig = plt.figure(
            figsize=(width_mm / MM_PER_INCH, height_mm / MM_PER_INCH),
            layout="constrained",
        )
        fig._figurista_min_pt = float(profile.text_pt[0])
        try:
            yield fig
        finally:
            if fig is not None:
                plt.close(fig)


def panel_label(
    ax,
    index: int,
    profile: Profile,
    x_pt: float = -22.0,
    y_pt: float = 5.0,
) -> Text:
    """Place a journal-styled panel letter (a/A .. z/Z) at a fixed physical offset from top-left."""
    if not 0 <= index < 26:
        raise ValueError(f"panel_label index must be in 0..25, got {index}")
    letter = chr(ord("a") + index)
    pl = profile.panel_label
    if pl is not None:
        text = letter.upper() if pl.case == "upper" else letter.lower()
        pt = pl.pt
        weight = pl.weight
    else:
        text = letter.lower()
        pt = max(8.0, profile.text_pt[0])
        weight = "bold"
    transform = ax.transAxes + ScaledTranslation(x_pt / 72.0, y_pt / 72.0, ax.figure.dpi_scale_trans)
    txt = ax.text(
        0.0,
        1.0,
        text,
        transform=transform,
        fontsize=pt,
        fontweight=weight,
        color=INK_PRIMARY,
        va="bottom",
        ha="left",
    )
    txt._figurista_panel_label = True
    return txt
