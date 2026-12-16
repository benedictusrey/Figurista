import types

import lxml.etree
import pytest
from matplotlib import font_manager

from figurista.profiles import load_profile
from figurista.style import FontMissing, figure, panel_label, resolve_font


def test_width_is_exact(nature_files):
    root = lxml.etree.parse(str(nature_files[".svg"])).getroot()
    assert abs(float(root.get("width").rstrip("pt")) / 72 * 25.4 - 89.0) < 0.05


def test_text_stays_text(nature_files):
    assert "<text" in nature_files[".svg"].read_text("utf-8")
    assert b"/Type3" not in nature_files[".pdf"].read_bytes()


def test_missing_font_stops_loudly(monkeypatch):
    monkeypatch.setattr(font_manager.fontManager, "ttflist", [])
    with pytest.raises(FontMissing, match="NoSuchFont"):
        resolve_font(["NoSuchFont"])


def test_resolve_font_falls_back_to_liberation_sans_and_neutral_dejavu(monkeypatch):
    fake_fonts = [types.SimpleNamespace(name="Liberation Sans"), types.SimpleNamespace(name="DejaVu Sans")]
    monkeypatch.setattr(font_manager.fontManager, "ttflist", fake_fonts)
    with pytest.warns(UserWarning, match="Liberation Sans"):
        assert resolve_font(["Arial", "Helvetica"]) == "Liberation Sans"

    monkeypatch.setattr(font_manager.fontManager, "ttflist", [types.SimpleNamespace(name="DejaVu Sans")])
    with pytest.raises(FontMissing):
        resolve_font(["Arial"], allow_dejavu=False)
    with pytest.warns(UserWarning, match="DejaVu Sans"):
        assert resolve_font(["Arial"], allow_dejavu=True) == "DejaVu Sans"


def test_panel_label_uses_physical_offset_and_rejects_bad_index():
    p = load_profile("nature")
    with figure(p, "double", 60) as fig:
        ax = fig.add_subplot()
        panel_label(ax, 0, p)
        with pytest.raises(ValueError, match="index"):
            panel_label(ax, 26, p)
