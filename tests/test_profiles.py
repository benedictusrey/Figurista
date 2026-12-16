import pytest

from figurista.profiles import UnverifiedJournal, list_profiles, load_profile


def test_nature_matches_its_published_guide():
    p = load_profile("nature")
    assert p.widths_mm == {"single": 89.0, "onehalf": 136.0, "double": 183.0}
    assert p.max_height_mm == 170.0
    assert p.text_pt == (5.0, 7.0)
    assert (p.panel_label.case, p.panel_label.pt, p.panel_label.weight) == ("lower", 8.0, "bold")
    assert {"png", "jpg", "tiff"} <= set(p.rejected_formats)


def test_science_differs_from_nature():
    p = load_profile("science")
    assert p.widths_mm == {"single": 90.0, "onehalf": 144.0, "double": 184.0}
    assert (p.panel_label.case, p.panel_label.pt) == ("upper", 9.0)
    assert p.text_pt == (6.0, None)


def test_apsr_needs_grayscale_and_alt_text():
    p = load_profile("apsr")
    assert p.grayscale_required and p.alt_text_required


def test_unknown_journal_is_refused_not_guessed():
    with pytest.raises(UnverifiedJournal, match="no verified profile"):
        load_profile("qje")


@pytest.mark.parametrize("name", list_profiles())
def test_every_profile_has_a_dated_source(name):
    for s in load_profile(name).sources:
        assert s.url.startswith("https://") and s.read_on and s.status in {"read", "extract"}
