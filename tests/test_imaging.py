from __future__ import annotations

import numpy as np
import pytest

from figurista.preflight import check_figure
from figurista.profiles import load_profile
from figurista.style import figure


def test_normalize_contrast_and_smart_crop_roi():
    from figurista.imaging import normalize_contrast, smart_crop_roi

    # Dark 200x200 frame with bright circular cell centered at (110, 95)
    yy, xx = np.ogrid[:200, :200]
    img = np.full((200, 200), 20.0, dtype=float)
    img[(xx - 110) ** 2 + (yy - 95) ** 2 <= 25**2] = 220.0
    img[5, 5] = 400.0  # hot pixel outlier

    norm, vmin, vmax = normalize_contrast(img, p_low=1.0, p_high=99.5)
    assert norm.min() >= 0.0 and norm.max() <= 1.0
    assert vmin <= 20.0 and vmax <= 250.0

    cropped, (r0, r1, c0, c1) = smart_crop_roi(img, pad_frac=0.20, square=True)
    assert cropped.shape[0] == cropped.shape[1]
    assert cropped.shape[0] < 130  # trimmed dead background cleanly
    assert r0 <= 70 and r1 >= 120 and c0 <= 85 and c1 >= 135

    # Constant image, NaN pixels, and 1D arrays must never crash or leave NaNs
    flat = np.full((40, 40), 5.0)
    norm_flat, lo_f, hi_f = normalize_contrast(flat)
    assert np.all(norm_flat == 0.0) and lo_f == hi_f == 5.0
    img_nan = img.copy()
    img_nan[0, 0] = np.nan
    norm_nan, _, _ = normalize_contrast(img_nan)
    assert np.all(np.isfinite(norm_nan))
    c_nan, _ = smart_crop_roi(img_nan)
    assert c_nan.shape[0] < 130
    arr1d = np.zeros(10)
    c1d, box1d = smart_crop_roi(arr1d)
    assert c1d.shape == (10,) and box1d == (0, 10, 0, 0)


def test_smart_scale_bar_auto_corner_and_contrast():
    from figurista.imaging import smart_scale_bar

    # Put busy bright texture in bottom-right, dark uniform corner in bottom-left
    img = np.full((120, 160), 15.0, dtype=float)
    rng = np.random.default_rng(42)
    img[75:, 100:] = rng.uniform(50.0, 250.0, size=(45, 60))

    plos = load_profile("plos")
    with figure(plos, "single", 70, look="journal") as fig:
        ax = fig.add_subplot()
        ax.imshow(img, cmap="viridis", extent=[0.0, 32.0, 0.0, 24.0])
        ax.axis("off")
        info = smart_scale_bar(ax, img, pixel_size_um=0.2, corner="auto")
        assert info["corner"] != "bottom-right"
        assert info["bar_um"] in {1.0, 2.0, 5.0, 10.0, 20.0, 50.0}
        assert info["color"] in {"#ffffff", "#181c24"}
        fmap = {f.id: f for f in check_figure(fig, plos)}
        assert fmap["figure.text_min"].level == "ok"

    # Exact physical scale bar length (never clamped/falsified), rounding, validation, and origin='lower'
    with figure(plos, "single", 70, look="journal") as fig2:
        ax2 = fig2.add_subplot()
        ax2.imshow(img, cmap="viridis", extent=[0.0, 25.0, 25.0, 0.0])
        info_exact = smart_scale_bar(ax2, img, pixel_size_um=25.0 / 160.0, bar_um=1.0, corner="bottom-left")
        drawn_len = abs(float(ax2.lines[-1].get_xdata()[1]) - float(ax2.lines[-1].get_xdata()[0]))
        assert drawn_len == pytest.approx(1.0, rel=1e-4)
        assert info_exact["label"] == "1 \u00b5m"
        info_rnd = smart_scale_bar(ax2, img, pixel_size_um=25.0 / 160.0, bar_um=4.9999999, corner="top-left")
        assert info_rnd["label"] == "5 \u00b5m"
        with pytest.raises(ValueError):
            smart_scale_bar(ax2, img, pixel_size_um=0.0)
        with pytest.raises(ValueError):
            smart_scale_bar(ax2, img, pixel_size_um=0.2, bar_um=500.0)


def test_composite_fluorescence_cvd_safe_and_zoom_inset_passes_preflight():
    from figurista.imaging import add_zoom_inset, composite_fluorescence
    from figurista.palette import audit

    ch1 = np.zeros((80, 80), dtype=float)
    ch1[20:50, 20:50] = 1.0
    ch2 = np.zeros((80, 80), dtype=float)
    ch2[35:65, 35:65] = 1.0
    rgb, cmap_dict = composite_fluorescence({"Nuclei": ch1, "Actin": ch2})
    assert rgb.shape == (80, 80, 3) and rgb.dtype == np.uint8
    assert set(cmap_dict) == {"Nuclei", "Actin"}
    assert audit(list(cmap_dict.values())).min_delta_e >= 10.0

    nat = load_profile("nature")
    with figure(nat, "single", 75, look="journal") as fig:
        ax = fig.add_subplot()
        ax.imshow(ch1 + 0.5 * ch2, cmap="viridis")  # default origin='upper' -> inverted y (79.5, -0.5)
        ax_in = add_zoom_inset(ax, ch1 + 0.5 * ch2, (20.0, 20.0, 30.0, 30.0))
        assert getattr(ax_in, "_figurista_inset", False) is True
        in_y0, in_y1 = ax_in.get_ylim()
        assert in_y0 > in_y1, f"Zoom inset flipped default origin='upper' micrograph: {(in_y0, in_y1)}"
        fmap = {f.id: f for f in check_figure(fig, nat)}
        assert fmap["layout.geometry"].level == "ok", fmap["layout.geometry"]
    with pytest.raises(ValueError):
        composite_fluorescence({"A": ch1}, palette="jet")
    with pytest.raises(ValueError):
        composite_fluorescence({"A": np.zeros((10, 10, 3))})
