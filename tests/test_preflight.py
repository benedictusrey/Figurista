from figurista.export import export
from figurista.preflight import check
from figurista.profiles import load_profile
from figurista.style import figure


def ids(report, level):
    return {f.id for f in report.findings if f.level == level}


def test_plain_matplotlib_fails_nature(plain_mpl_pdf):
    assert "font.type3" in ids(check(plain_mpl_pdf, load_profile("nature"), "single"), "fail")


def test_tight_bbox_is_caught(tight_bbox_svg):
    assert "size.width" in ids(check(tight_bbox_svg, load_profile("nature"), "single"), "fail")


def test_png_is_refused_by_nature_but_not_by_neutral(sample_png):
    assert "format.accepted" in ids(check(sample_png, load_profile("nature"), "single"), "fail")
    assert "format.accepted" in ids(check(sample_png, load_profile("neutral"), "single"), "ok")


def test_grayscale_rule_only_where_required(nature_files):
    two = ["#e69f00", "#56b4e9"]
    assert "colour.grayscale" in ids(check(nature_files[".pdf"], load_profile("apsr"), "single", two), "fail")
    assert "colour.grayscale" not in ids(check(nature_files[".pdf"], load_profile("nature"), "single", two), "fail")


def test_unknown_rule_is_reported_as_unknown(nature_files):
    assert "size.width" in ids(check(nature_files[".pdf"], load_profile("apsr"), "single"), "no-rule")


def test_our_own_export_passes(nature_files):
    assert check(nature_files[".pdf"], load_profile("nature"), "single").passed


def test_missing_characters_are_caught(tmp_path):
    p = load_profile("nature")
    with figure(p, "single", 60) as fig:
        fig.add_subplot().set_xlabel("体温")
        [pdf] = export(fig, tmp_path / "f", p, ["pdf"])
    assert "glyph.missing" in ids(check(pdf, p, "single"), "fail")
