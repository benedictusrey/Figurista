import lxml.etree
import pytest

from figurista.style import FontMissing, resolve_font


def test_width_is_exact(nature_files):
    root = lxml.etree.parse(str(nature_files[".svg"])).getroot()
    assert abs(float(root.get("width").rstrip("pt")) / 72 * 25.4 - 89.0) < 0.05


def test_text_stays_text(nature_files):
    assert "<text" in nature_files[".svg"].read_text("utf-8")
    assert b"/Type3" not in nature_files[".pdf"].read_bytes()


def test_missing_font_stops_loudly():
    with pytest.raises(FontMissing, match="NoSuchFont"):
        resolve_font(["NoSuchFont"])
