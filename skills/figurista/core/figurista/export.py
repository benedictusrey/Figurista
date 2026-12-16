from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import warnings
from dataclasses import dataclass
from pathlib import Path

from matplotlib.figure import Figure
from PIL import Image

from figurista.profiles import Profile

SUPPORTED_FORMATS = {"pdf", "svg", "eps", "png", "jpg", "jpeg", "tiff", "tif"}


@dataclass(frozen=True)
class TiffResult:
    path: Path
    compression: str


def _is_glyph_warning(msg: str) -> bool:
    low = msg.lower()
    return "missing from font" in low or "glyph " in low


def _to_rgb(im: Image.Image) -> Image.Image:
    if im.mode == "RGB":
        return im
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        rgba = im.convert("RGBA")
        bg = Image.new("RGB", rgba.size, (255, 255, 255))
        bg.paste(rgba, mask=rgba.split()[3])
        return bg
    return im.convert("RGB")


def _lzw_command(src: Path, out: Path, dpi: int) -> list[str]:
    code = (
        "import sys; from PIL import Image; "
        "im = Image.open(sys.argv[1]).convert('RGB'); "
        "d = int(sys.argv[3]); "
        "im.save(sys.argv[2], format='TIFF', compression='tiff_lzw', dpi=(d, d))"
    )
    return [sys.executable, "-c", code, str(src), str(out), str(dpi)]


def write_tiff(image: Path, out: Path, dpi: int) -> TiffResult:
    """Write RGB TIFF trying LZW in a child process and falling back to uncompressed."""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()

    with tempfile.TemporaryDirectory() as tmp:
        flat_png = Path(tmp) / "flat.png"
        with Image.open(image) as src:
            _to_rgb(src).save(flat_png, format="PNG", dpi=(dpi, dpi))

        cmd = _lzw_command(flat_png, out, dpi)
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=60)
        if proc.returncode == 0 and out.exists() and out.stat().st_size > 0:
            try:
                with Image.open(out) as check_im:
                    check_im.load()
                return TiffResult(path=out, compression="lzw")
            except Exception:
                pass

        with Image.open(flat_png) as src:
            _to_rgb(src).save(out, format="TIFF", compression="raw", dpi=(dpi, dpi))
        warnings.warn(
            f"LZW TIFF compression failed (exit {proc.returncode}); wrote uncompressed TIFF at {out}.",
            UserWarning,
            stacklevel=2,
        )
        return TiffResult(path=out, compression="none")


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
    dpi = int(profile.raster_dpi.get("mixed", 300))

    out_paths: list[Path] = []
    glyph_warnings: list[str] = []

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        with tempfile.TemporaryDirectory() as tmp:
            png_cache: Path | None = None
            for fmt in formats:
                ext = fmt.lower().lstrip(".")
                if ext not in SUPPORTED_FORMATS:
                    raise ValueError(f"Unsupported format '{fmt}'. Expected one of {sorted(SUPPORTED_FORMATS)}.")
                out = stem.with_suffix(f".{ext}")
                if ext in {"pdf", "svg", "eps"}:
                    fig.savefig(out, format=ext)
                    out_paths.append(out)
                    continue

                if png_cache is None:
                    png_cache = Path(tmp) / "render.png"
                    fig.savefig(png_cache, format="png", dpi=dpi, facecolor="white")

                with Image.open(png_cache) as im:
                    rgb = _to_rgb(im)
                    if ext == "png":
                        rgb.save(out, format="PNG", dpi=(dpi, dpi))
                    elif ext in {"jpg", "jpeg"}:
                        rgb.save(out, format="JPEG", quality=95, subsampling=0, dpi=(dpi, dpi))
                    else:
                        write_tiff(png_cache, out, dpi)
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
