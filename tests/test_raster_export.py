import sys

import pytest
from PIL import Image

import figurista.export as export_module
from figurista.export import export, write_tiff
from figurista.profiles import load_profile
from figurista.style import figure


def test_png_has_exact_pixels(tmp_path):
    p = load_profile("plos")
    with figure(p, "double", 100) as fig:
        fig.add_subplot().plot([0, 1])
        [png] = export(fig, tmp_path / "f", p, ["png"])
    im = Image.open(png)
    assert im.width == pytest.approx(190.5 / 25.4 * 300, abs=1)
    assert im.info["dpi"][0] == pytest.approx(300, abs=0.1)


def test_tiff_survives_a_crashing_compressor(tmp_path, monkeypatch, sample_png):
    monkeypatch.setattr(
        export_module,
        "_lzw_command",
        lambda src, out, dpi: [sys.executable, "-c", "import os; os.abort()"],
    )
    r = write_tiff(sample_png, tmp_path / "f.tiff", 300)
    assert r.compression == "none"
    assert Image.open(r.path).size == Image.open(sample_png).size


def test_raster_has_no_transparency(tmp_path, sample_png):
    r = write_tiff(sample_png, tmp_path / "f.tiff", 300)
    assert r.compression == "lzw"
    assert Image.open(r.path).mode == "RGB"


def test_write_tiff_propagates_os_replace_permission_error(tmp_path, monkeypatch, sample_png):
    def _deny(src, dst):
        raise PermissionError("locked target")

    monkeypatch.setattr(export_module.os, "replace", _deny)
    with pytest.raises(PermissionError, match="locked target"):
        write_tiff(sample_png, tmp_path / "locked.tiff", 300)
