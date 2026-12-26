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

    # Constant image must never crash or divide by zero
    flat = np.full((40, 40), 5.0)
    norm_flat, lo_f, hi_f = normalize_contrast(flat)
    assert np.all(norm_flat == 0.0) and lo_f == hi_f == 5.0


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
        ax.imshow(ch1 + 0.5 * ch2, cmap="viridis", extent=[0, 20, 0, 20])
        ax_in = add_zoom_inset(ax, ch1 + 0.5 * ch2, (5.0, 5.0, 6.0, 6.0), extent=(0.0, 20.0, 0.0, 20.0))
        assert getattr(ax_in, "_figurista_inset", False) is True
        fmap = {f.id: f for f in check_figure(fig, nat)}
        assert fmap["layout.geometry"].level == "ok", fmap["layout.geometry"]
