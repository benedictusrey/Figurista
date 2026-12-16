from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import uuid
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
    """Write RGB TIFF trying LZW in a child process and falling back to uncompressed atomically."""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp_out = out.with_name(f".{out.stem}.{os.getpid()}.{uuid.uuid4().hex[:8]}.tmp.tiff")
    if tmp_out.exists():
        tmp_out.unlink()

    try:
        with tempfile.TemporaryDirectory() as tmp:
            with Image.open(image) as src_im:
                if image.suffix.lower() == ".png" and src_im.mode == "RGB":
                    flat_png = image
                else:
                    flat_png = Path(tmp) / "flat.png"
                    _to_rgb(src_im).save(flat_png, format="PNG", dpi=(dpi, dpi))

            cmd = _lzw_command(flat_png, tmp_out, dpi)
            exit_code: int | str = -1
            try:
                proc = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=60)
                exit_code = proc.returncode
            except subprocess.TimeoutExpired:
                exit_code = "timeout"

            lzw_ok = False
            if exit_code == 0 and tmp_out.exists() and tmp_out.stat().st_size > 0:
                try:
                    with Image.open(tmp_out) as check_im:
                        check_im.load()
                    lzw_ok = True
                except Exception as exc:
                    warnings.warn(f"LZW TIFF verification failed ({exc}); falling back to uncompressed.", UserWarning, stacklevel=2)

            if lzw_ok:
                os.replace(tmp_out, out)
                return TiffResult(path=out, compression="lzw")

            with Image.open(flat_png) as src:
                _to_rgb(src).save(tmp_out, format="TIFF", compression="raw", dpi=(dpi, dpi))
            os.replace(tmp_out, out)
            warnings.warn(
                f"LZW TIFF compression failed (exit {exit_code}); wrote uncompressed TIFF at {out}.",
                UserWarning,
                stacklevel=2,
            )
            return TiffResult(path=out, compression="none")
    finally:
        if tmp_out.exists():
            tmp_out.unlink()


def export(
    fig: Figure,
    stem: Path,
    profile: Profile,
    formats: list[str],
    raster_kind: str = "mixed",
) -> list[Path]:
    """Export fig at exact size (never bbox_inches='tight') and record glyph warnings sidecar."""
    stem = Path(stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    warnings_path = Path(f"{stem}.warnings.json")
    if warnings_path.exists():
        warnings_path.unlink()

    dpi = int(profile.raster_dpi.get(raster_kind) or profile.raster_dpi.get("mixed") or profile.raster_dpi.get("photo") or 300)
    if any("resolution above" in f.lower() for f in profile.forbids):
        dpi = min(dpi, int(profile.raster_dpi.get("photo", 300)))

    out_paths: list[Path] = []
    glyph_warnings: list[str] = []
    saw_vector = False

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        with tempfile.TemporaryDirectory() as tmp:
            png_cache: Path | None = None
            rgb_cache: Path | None = None
            for fmt in formats:
                ext = fmt.lower().lstrip(".")
                if ext not in SUPPORTED_FORMATS:
                    raise ValueError(f"Unsupported format '{fmt}'. Expected one of {sorted(SUPPORTED_FORMATS)}.")
                out = Path(f"{stem}.{ext}")
                if ext in {"pdf", "svg", "eps"}:
                    saw_vector = True
                    fig.savefig(out, format=ext)
                    out_paths.append(out)
                    continue

                if png_cache is None:
                    png_cache = Path(tmp) / "render.png"
                    fig.savefig(png_cache, format="png", dpi=dpi, facecolor=fig.get_facecolor())

                if rgb_cache is None:
                    rgb_cache = Path(tmp) / "render_rgb.png"
                    with Image.open(png_cache) as im:
                        _to_rgb(im).save(rgb_cache, format="PNG", dpi=(dpi, dpi))

                with Image.open(rgb_cache) as rgb:
                    if ext in {"png", "jpg", "jpeg"}:
                        tmp_ext = "png" if ext == "png" else "jpg"
                        tmp_r = out.with_name(f".{out.stem}.{os.getpid()}.{uuid.uuid4().hex[:8]}.tmp.{tmp_ext}")
                        try:
                            if ext == "png":
                                rgb.save(tmp_r, format="PNG", dpi=(dpi, dpi))
                            else:
                                rgb.save(tmp_r, format="JPEG", quality=95, subsampling=0, dpi=(dpi, dpi))
                            os.replace(tmp_r, out)
                        finally:
                            if tmp_r.exists():
                                tmp_r.unlink()
                    else:
                        write_tiff(rgb_cache, out, dpi)
                out_paths.append(out)

    for w in caught:
        text = str(w.message)
        if _is_glyph_warning(text):
            glyph_warnings.append(text)
        else:
            warnings.warn(w.message, w.category, stacklevel=2)

    if saw_vector or glyph_warnings:
        warnings_path.write_text(json.dumps(glyph_warnings, indent=2), encoding="utf-8")

    return out_paths
