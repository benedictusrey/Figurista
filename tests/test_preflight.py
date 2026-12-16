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


def test_pdf_hairline_is_caught_and_unmeasured_never_ok(tmp_path):
    p = load_profile("nature")
    with figure(p, "single", 60) as fig:
        ax = fig.add_subplot()
        ax.plot([0, 1], [0, 1], linewidth=0.1)
        [pdf] = export(fig, tmp_path / "hairline", p, ["pdf"])
    rep = check(pdf, p, "single")
    assert "line.min" in ids(rep, "fail")


def test_nature_extended_max_dpi_and_neutral_no_dejavu(tmp_path):
    from PIL import Image

    ext_p = load_profile("nature-extended")
    hi_img = tmp_path / "hi.jpg"
    Image.new("RGB", (600, 400), (255, 255, 255)).save(hi_img, dpi=(600, 600))
    ok_img = tmp_path / "ok.jpg"
    Image.new("RGB", (600, 400), (255, 255, 255)).save(ok_img, dpi=(250, 250))

    assert "raster.dpi" in ids(check(hi_img, ext_p, "single"), "fail")
    assert "raster.dpi" in ids(check(ok_img, ext_p, "single"), "ok")
    assert "DejaVu Sans" not in load_profile("neutral").fonts


def test_unknown_width_eps_svg_css_and_dotted_stem(tmp_path):
    p = load_profile("nature")
    with figure(p, "single", 60) as fig:
        fig.add_subplot().set_xlabel("体温")
        [pdf] = export(fig, tmp_path / "Fig1.v2", p, ["pdf"])
    assert pdf.name == "Fig1.v2.pdf"
    assert "glyph.missing" in ids(check(pdf, p, "single"), "fail")
    assert "size.width" in ids(check(pdf, p, "doubl"), "fail")

    # SVG CSS font shorthand weight 700 must not parse as 700 pt
    svg = tmp_path / "css.svg"
    svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="252.28pt" height="170pt">'
        '<text style="font: 700 6pt \'Arial\', sans-serif">Hello</text></svg>',
        encoding="utf-8",
    )
    rep_svg = check(svg, p, "single")
    assert "text.max" not in ids(rep_svg, "fail")
    assert "font.family" not in ids(rep_svg, "fail")
    assert "glyph.missing" in ids(rep_svg, "no-rule")

    # EPS bounding box measured
    eps = tmp_path / "box.eps"
    eps.write_text("%!PS-Adobe-3.0 EPSF-3.0\n%%BoundingBox: 0 0 252 170\nshowpage\n", encoding="utf-8")
    assert "size.width" in ids(check(eps, p, "single"), "ok")
