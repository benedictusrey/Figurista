from __future__ import annotations

import json
import warnings
from pathlib import Path

from matplotlib.figure import Figure

from figurista.profiles import Profile


def _is_glyph_warning(msg: str) -> bool:
    low = msg.lower()
    return "missing from font" in low or "glyph " in low


def export(
    fig: Figure,
    stem: Path,
    profile: Profile,
    formats: list[str],
) -> list[Path]:
    """Export fig at exact size (never bbox_inches='tight') and record glyph warnings."""
    stem = Path(stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    warnings_path = stem.parent / f"{stem.name}.warnings.json"

    out_paths: list[Path] = []
    glyph_warnings: list[str] = []

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        for fmt in formats:
            ext = fmt.lower().lstrip(".")
            out = stem.with_suffix(f".{ext}")
            fig.savefig(out, format=ext)
            out_paths.append(out)

    for w in caught:
        text = str(w.message)
        if _is_glyph_warning(text):
            glyph_warnings.append(text)
        else:
            warnings.warn(w.message, w.category, stacklevel=2)

    if glyph_warnings:
        warnings_path.write_text(json.dumps(glyph_warnings, indent=2), encoding="utf-8")
    elif warnings_path.exists():
        warnings_path.unlink()

    return out_paths
