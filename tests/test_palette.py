import numpy as np
import pytest
from skimage.color import deltaE_ciede2000, rgb2lab

from figurista.palette import (
    EDITORIAL,
    FIVE,
    GRAYS,
    OKABE_ITO,
    TooManySeries,
    _ciede2000,
    _hex_to_rgb,
    _rgb_to_lab,
    audit,
    pick,
)


def test_five_is_safe_both_ways():
    a = audit(FIVE)
    assert a.min_delta_e >= 20 and a.min_delta_l >= 15.5


def test_okabe_ito_fails_grayscale():
    assert audit(OKABE_ITO).min_delta_l < 1


def test_grays_are_separable():
    assert audit(GRAYS).min_delta_l >= 15


def test_light_inks_get_a_dark_edge():
    for ink in pick(5, "colorful"):
        if audit([ink.fill, "#ffffff"]).contrast[ink.fill] < 3:
            assert ink.edge == "#262626"


def test_every_series_has_a_second_cue():
    inks = pick(5, "colorful")
    assert len({i.marker for i in inks}) == 5


def test_sixth_group_is_refused_with_advice():
    with pytest.raises(TooManySeries, match="small panels|direct labels|highlight"):
        pick(6, "colorful")


def test_ciede2000_matches_skimage_on_random_pairs():
    rng = np.random.default_rng(42)
    rgb = rng.uniform(0.0, 1.0, size=(200, 2, 3))
    lab_ours = _rgb_to_lab(rgb.reshape(-1, 3)).reshape(200, 2, 3)
    lab_ref = rgb2lab(rgb.reshape(-1, 1, 3)).reshape(200, 2, 3)
    for i in range(200):
        d_ours = _ciede2000(lab_ours[i, 0], lab_ours[i, 1])
        d_ref = float(deltaE_ciede2000(lab_ref[i, 0], lab_ref[i, 1]))
        assert abs(d_ours - d_ref) < 0.01


def test_editorial_palette_cvd_safe_and_stroke_contrast_ge_3():
    assert audit(EDITORIAL).min_delta_e >= 10.0
    for look_name in ("colorful", "editorial", "spotlight", "monochrome"):
        for ink in pick(5, look_name):
            assert audit([ink.stroke, "#ffffff"]).contrast[ink.stroke] >= 3.0
    assert [i.fill for i in pick(3, "spotlight")] != [i.fill for i in pick(3, "colorful")]
    with pytest.raises(ValueError, match="hex"):
        _hex_to_rgb("red")


def test_public_simulate_helpers_and_per_cvd_delta_e():
    from figurista.palette import simulate_hex, simulate_rgb

    pa = audit(FIVE)
    assert pa.per_cvd_delta_e is not None
    assert set(pa.per_cvd_delta_e) == {"protan", "deutan", "tritan"}
    assert min(pa.per_cvd_delta_e.values()) >= pa.min_delta_e
    gray_hex = simulate_hex("#5c0d43", "gray")
    assert gray_hex[1:3] == gray_hex[3:5] == gray_hex[5:7]
    sim = simulate_rgb(np.array([0.8, 0.2, 0.2]), "deutan")
    assert sim.shape == (3,) and np.all((sim >= 0.0) & (sim <= 1.0))
