import numpy as np

from figurista.export import export
from figurista.preflight import check, check_figure
from figurista.profiles import load_profile
from figurista.style import figure, panel_label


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


def test_own_svg_export_passes_nature_and_plos(tmp_path):
    for jname, wkey in [("nature", "single"), ("plos", "single"), ("apsr", "single")]:
        p = load_profile(jname)
        with figure(p, wkey, 60) as fig:
            ax = fig.add_subplot()
            ax.plot([0, 1], [0, 1])
            ax.set_xlabel("Time (h)")
            panel_label(ax, 0, p)
            [svg] = export(fig, tmp_path / f"{jname}", p, ["svg"])
        rep = check(svg, p, wkey)
        assert "text.min" in ids(rep, "ok"), f"{jname}: {rep.findings}"
        if p.min_line_pt is not None:
            assert "line.min" in ids(rep, "ok"), f"{jname}: {rep.findings}"
        assert "text.min" not in ids(rep, "fail") and "line.min" not in ids(rep, "fail")


def test_svg_inherited_group_font_and_unstroked_path_ignored(tmp_path):
    p = load_profile("nature")
    svg = tmp_path / "grouped.svg"
    svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="252.28pt" height="170pt" viewBox="0 0 252.28 170">'
        '<path d="M0 0 L10 10" stroke-width="0.05" fill="#000"/>'
        '<g style="font-family: Arial; font-size: 6px"><text x="10" y="20">Group text</text></g>'
        '</svg>',
        encoding="utf-8",
    )
    rep = check(svg, p, "single")
    assert "text.min" in ids(rep, "ok")
    assert "font.family" in ids(rep, "ok")
    assert "line.min" not in ids(rep, "fail")


def test_bold_times_new_roman_pdf_passes_apsr(tmp_path):
    from matplotlib import font_manager

    if not any("times new roman" in f.name.lower() for f in font_manager.fontManager.ttflist):
        return
    p = load_profile("apsr")
    with figure(p, "single", 60) as fig:
        ax = fig.add_subplot()
        ax.set_title("Coefficient summary", fontweight="bold")
        ax.plot([0, 1], [0, 1])
        [pdf] = export(fig, tmp_path / "apsr_bold", p, ["pdf"])
    (tmp_path / "apsr_bold.alt-text.md").write_text("OLS coefficients across 142 countries.\n", encoding="utf-8")
    rep = check(pdf, p, "single")
    assert "font.family" in ids(rep, "ok")


def test_apsr_alt_text_required_enforced_and_tif_jpeg_normalized(tmp_path):
    from PIL import Image

    apsr = load_profile("apsr")
    with figure(apsr, "single", 60) as fig:
        fig.add_subplot().plot([0, 1], [0, 1])
        [pdf] = export(fig, tmp_path / "no_alt", apsr, ["pdf"])
    assert "alt_text.present" in ids(check(pdf, apsr, "single"), "fail")
    (tmp_path / "no_alt.alt-text.md").write_text("Accessible summary.\n", encoding="utf-8")
    assert "alt_text.present" in ids(check(pdf, apsr, "single"), "ok")

    plos = load_profile("plos")
    tif = tmp_path / "img.tif"
    Image.new("RGB", (1559, 600), (255, 255, 255)).save(tif, format="TIFF", dpi=(300, 300))
    assert "format.accepted" in ids(check(tif, plos, "single"), "ok")

    els = load_profile("elsevier")
    jpeg = tmp_path / "img.jpeg"
    w_px = round(90.0 / 25.4 * 500)
    h_px = round(50.0 / 25.4 * 500)
    Image.new("RGB", (w_px, h_px), (255, 255, 255)).save(jpeg, format="JPEG", dpi=(500, 500))
    assert "format.accepted" in ids(check(jpeg, els, "single"), "ok")


def test_pdf_zero_width_hairline_fails_and_cyclic_xobject_no_crash(tmp_path):
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import ArrayObject, DecodedStreamObject, DictionaryObject, NameObject

    p = load_profile("nature")
    w = PdfWriter()
    page = w.add_blank_page(width=252.28, height=170.0)
    cs = DecodedStreamObject()
    cs.set_data(b"0 w 10 10 m 50 50 l S")
    page[NameObject("/Contents")] = w._add_object(cs)
    zero_pdf = tmp_path / "zero_lw.pdf"
    with zero_pdf.open("wb") as fh:
        w.write(fh)
    assert "line.min" in ids(check(zero_pdf, p, "single"), "fail")

    with figure(p, "single", 60) as fig:
        fig.add_subplot().plot([0, 1], [0, 1])
        [pdf] = export(fig, tmp_path / "base", p, ["pdf"])
    reader = PdfReader(str(pdf))
    writer = PdfWriter()
    page = writer.add_page(reader.pages[0])
    form = DecodedStreamObject()
    form[NameObject("/Type")] = NameObject("/XObject")
    form[NameObject("/Subtype")] = NameObject("/Form")
    form[NameObject("/BBox")] = ArrayObject()
    form.set_data(b"/Self Do")
    form_ref = writer._add_object(form)
    form[NameObject("/Resources")] = DictionaryObject({NameObject("/XObject"): DictionaryObject({NameObject("/Self"): form_ref})})
    res = page["/Resources"].get_object()
    xobjs = res.get("/XObject", DictionaryObject())
    if hasattr(xobjs, "get_object"):
        xobjs = xobjs.get_object()
    xobjs[NameObject("/Self")] = form_ref
    res[NameObject("/XObject")] = xobjs
    cyc = tmp_path / "cyclic.pdf"
    with cyc.open("wb") as fh:
        writer.write(fh)
    # Must not RecursionError
    check(cyc, p, "single")


def test_mixed_dpi_enforced_on_elsevier_and_pnas(tmp_path):
    from PIL import Image

    els = load_profile("elsevier")
    img300 = tmp_path / "fig300.tiff"
    w_px = round(90.0 / 25.4 * 300)
    h_px = round(50.0 / 25.4 * 300)
    Image.new("RGB", (w_px, h_px), (255, 255, 255)).save(img300, format="TIFF", dpi=(300, 300))
    assert "raster.dpi" in ids(check(img300, els, "single", raster_kind="mixed"), "fail")
    assert "raster.dpi" in ids(check(img300, els, "single", raster_kind="photo"), "ok")


def test_check_figure_catches_text_collision_and_ascii_leaks():
    p = load_profile("nature")
    with figure(p, "single", 60) as fig:
        ax = fig.add_subplot()
        ax.plot([0, 1], [0, 1])
        ax.text(0.5, 0.5, "Adelie", fontsize=7)
        ax.text(0.51, 0.5, "Chinstrap", fontsize=7)
        ax.set_xlabel("Size (um2) -> -log10(FDR)")
        findings = {f.id: f for f in check_figure(fig, p)}
        assert findings["layout.collision"].level == "fail"
        assert findings["text.ascii_leak"].level == "fail"

    # Tick-label overlap (X and Y), canvas clip, and tick ASCII leak must all trigger
    with figure(p, "single", 60) as tick_fig:
        ax = tick_fig.add_subplot()
        ax.plot([0, 1], [0, 1])
        ax.set_xticks([0.0, 0.05, 0.1], ["OverlapA", "OverlapB", "OverlapC"])
        ax.set_yticks([0.5, 0.51], ["RowAlpha", "RowBeta"])
        ax.text(-0.5, 0.5, "OffCanvas", transform=ax.transAxes, fontsize=7)
        findings_tick = {f.id: f for f in check_figure(tick_fig, p)}
        assert findings_tick["layout.collision"].level == "fail"
        measured_col = " ".join(findings_tick["layout.collision"].measured)
        assert "OverlapA" in measured_col and "RowAlpha" in measured_col
        assert "clipped:'OffCanvas'" in measured_col

    with figure(p, "single", 60) as tick_ascii_fig:
        ax = tick_ascii_fig.add_subplot()
        ax.plot([0, 1], [0, 1])
        ax.set_xticks([0.0, 1.0], ["0", "10 um2"])
        findings_ascii = {f.id: f for f in check_figure(tick_ascii_fig, p)}
        assert findings_ascii["text.ascii_leak"].level == "fail"

    with figure(p, "single", 60) as clean_fig:
        ax = clean_fig.add_subplot()
        ax.plot([0, 1], [0, 1])
        ax.set_xlabel("Area (\u00b5m\u00b2)")
        findings_ok = {f.id: f for f in check_figure(clean_fig, p)}
        assert findings_ok["layout.collision"].level == "ok"
        assert findings_ok["text.ascii_leak"].level == "ok"


def test_check_figure_enforces_profile_detached_ticks_dead_space_and_occlusion():
    from matplotlib.patches import FancyBboxPatch

    plos = load_profile("plos")
    with figure(plos, "single", 60) as fig_plos:
        ax = fig_plos.add_subplot()
        ax.plot([0, 1], [0, 1])
        ax.text(0.5, 0.5, "Tiny PLOS text", fontsize=6.2)
        fmap = {f.id: f for f in check_figure(fig_plos, plos)}
        assert fmap["figure.text_min"].level == "fail"

    nat = load_profile("nature")
    with figure(nat, "single", 60) as fig_nat:
        ax = fig_nat.add_subplot()
        ax.plot([0, 1], [0, 1])
        ax.grid(True, axis="y")
        ax.text(0.2, 0.8, "Loud red text", color="#d62728", fontsize=6.5)
        fmap_nat = {f.id: f for f in check_figure(fig_nat, nat)}
        assert fmap_nat["figure.forbids"].level == "fail"
        msg = fmap_nat["figure.forbids"].message.lower()
        assert "grid" in msg and "color" in msg

    with figure(nat, "single", 60) as fig_det:
        ax = fig_det.add_subplot()
        ax.plot([0, 10], [0, 10])
        ax.set_xticks([0, 5, 10, 12])
        ax.spines["bottom"].set_bounds(0.0, 10.0)
        fmap_det = {f.id: f for f in check_figure(fig_det, nat)}
        assert fmap_det["layout.detached_ticks"].level == "fail"

    with figure(plos, "single", 60) as fig_empty:
        gs = fig_empty.add_gridspec(1, 2)
        ax1 = fig_empty.add_subplot(gs[0])
        ax1.plot([0, 1], [0, 1])
        _ax_empty = fig_empty.add_subplot(gs[1])
        fmap_empty = {f.id: f for f in check_figure(fig_empty, plos)}
        assert fmap_empty["layout.dead_space"].level == "warn"

    with figure(plos, "single", 60) as fig_box:
        ax = fig_box.add_subplot()
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 5)
        ax.axis("off")
        box = FancyBboxPatch((4.0, 2.0), 1.2, 1.0, boxstyle="round,pad=0.0,rounding_size=0.08")
        ax.add_patch(box)
        tx = ax.text(4.6, 2.5, "Way Too Wide Overflow Label", ha="center", va="center", fontsize=8.0)
        tx._figurista_box_patch = box
        fmap_box = {f.id: f for f in check_figure(fig_box, plos)}
        assert fmap_box["layout.collision"].level == "fail"


def test_pdf_cropbox_svg_defs_tspan_tiff_cm_and_match_ga(tmp_path):
    from PIL import Image
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import RectangleObject
    from figurista.preflight import match

    nat = load_profile("nature")
    with figure(nat, "single", 60) as fig:
        fig.add_subplot().plot([0, 1], [0, 1])
        [pdf] = export(fig, tmp_path / "crop_src", nat, ["pdf"])
    rd = PdfReader(str(pdf))
    wr = PdfWriter()
    page = wr.add_page(rd.pages[0])
    crop = RectangleObject((0, 0, float(page.mediabox.width), float(page.mediabox.height)))
    page.mediabox = RectangleObject((0, 0, 595.0, 842.0))
    page.cropbox = crop
    cropped_pdf = tmp_path / "cropped.pdf"
    with cropped_pdf.open("wb") as fh:
        wr.write(fh)
    assert "size.width" in ids(check(cropped_pdf, nat, "single"), "ok")

    svg = tmp_path / "defs_tspan.svg"
    svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="89mm" height="50mm" viewBox="0 0 252.28 141.73">'
        '<defs><path d="M0 0 L10 10" style="stroke:#000;stroke-width:0.05pt"/><text font-size="2pt">X</text></defs>'
        '<path d="M0 0 L10 10" style="stroke:#000;stroke-width:1pt;stroke-opacity:0"/>'
        '<path d="M0 10 L50 10" style="stroke:#000;stroke-width:0.8pt"/>'
        '<text x="10" y="20" style="font-family:Arial;font-size:7pt"><tspan style="font-size:6.5pt">Hello</tspan></text>'
        "</svg>",
        encoding="utf-8",
    )
    rep_svg = {f.id: f for f in check(svg, nat, "single").findings}
    assert rep_svg["text.min"].level == "ok" and rep_svg["line.min"].level == "ok"

    # TIFF with ResolutionUnit=3 (cm): 118.11 px/cm == 300 dpi
    from PIL.TiffImagePlugin import IFDRational

    plos = load_profile("plos")
    tiff_cm = tmp_path / "cm300.tiff"
    im = Image.new("RGB", (1559, 600), (255, 255, 255))
    im.save(tiff_cm, format="TIFF", tiffinfo={296: 3, 282: IFDRational(11811, 100), 283: IFDRational(11811, 100)})
    rep_cm = {f.id: f for f in check(tiff_cm, plos, "single").findings}
    assert rep_cm["raster.dpi"].level == "ok"

    # Match evaluates graphical_abstract pixels separately under 'elsevier (GA)'
    els_ga = tmp_path / "ga.jpg"
    Image.new("RGB", (1328, 531), (255, 255, 255)).save(els_ga, format="JPEG", dpi=(500, 500))
    matches = match(els_ga)
    assert matches["elsevier (GA)"].passed is True

    # Wrong-width 120x80 mm raster at 500 dpi must NOT pass main 'elsevier' column check
    bad_els = tmp_path / "bad_width.tiff"
    Image.new("RGB", (2362, 1575), (255, 255, 255)).save(bad_els, format="TIFF", dpi=(500, 500))
    m_bad = match(bad_els)
    assert m_bad["elsevier"].passed is False


def test_svg_inherited_stroke_width_empty_text_and_polar_axes(tmp_path):
    nat = load_profile("nature")
    svg = tmp_path / "inherited_empty.svg"
    svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="89mm" height="50mm" viewBox="0 0 252.28 141.73">'
        '<g style="stroke-width:0.1pt"><path d="M0 10 L50 10" stroke="#000"/></g>'
        "<text></text>"
        "</svg>",
        encoding="utf-8",
    )
    rep = {f.id: f for f in check(svg, nat, "single").findings}
    assert rep["line.min"].level == "fail"
    assert rep["text.editable"].level == "fail"

    with figure(nat, "single", 60) as fig:
        ax = fig.add_subplot(projection="polar")
        ax.plot([0, 1], [0.2, 0.8])
        ax.set_yticklabels([])
        fmap = {f.id: f for f in check_figure(fig, nat)}
        assert "layout.collision" in fmap


def test_svg_comments_pdf_xobject_lw_size_height_file_size_and_apsr_colors_warn(tmp_path):
    from PIL import Image
    from pypdf import PdfWriter
    from pypdf.generic import ArrayObject, DecodedStreamObject, DictionaryObject, NameObject

    nat = load_profile("nature")
    svg = tmp_path / "comments_pi.svg"
    svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="89mm" height="50mm" viewBox="0 0 252.28 141.73">'
        "<!-- Inkscape export comment --><?xml-stylesheet type='text/css'?>"
        '<path d="M0 10 L50 10" stroke="#000" stroke-width="0.6pt"/>'
        '<text x="10" y="20" style="font-family:Arial;font-size:6pt">OK</text>'
        "</svg>",
        encoding="utf-8",
    )
    rep_svg = {f.id: f for f in check(svg, nat, "single").findings}
    assert rep_svg["line.min"].level == "ok" and rep_svg["text.min"].level == "ok"

    # PDF Form XObject inheriting 0.1 w hairline from parent stream must fail line.min
    w = PdfWriter()
    page = w.add_blank_page(width=252.28, height=141.73)
    form = DecodedStreamObject()
    form[NameObject("/Type")] = NameObject("/XObject")
    form[NameObject("/Subtype")] = NameObject("/Form")
    form[NameObject("/BBox")] = ArrayObject()
    form.set_data(b"10 10 m 50 50 l S")
    form_ref = w._add_object(form)
    page[NameObject("/Resources")] = DictionaryObject({NameObject("/XObject"): DictionaryObject({NameObject("/F1"): form_ref})})
    cs = DecodedStreamObject()
    cs.set_data(b"0.1 w /F1 Do")
    page[NameObject("/Contents")] = w._add_object(cs)
    inh_pdf = tmp_path / "xobj_hairline.pdf"
    with inh_pdf.open("wb") as fh:
        w.write(fh)
    assert "line.min" in ids(check(inh_pdf, nat, "single"), "fail")

    # size.height fail on Nature > 170mm + apsr omitted colors warn
    with figure(nat, "single", 190) as tall_fig:
        tall_fig.add_subplot().plot([0, 1], [0, 1])
        [tall_pdf] = export(tall_fig, tmp_path / "tall", nat, ["pdf"])
    assert "size.height" in ids(check(tall_pdf, nat, "single"), "fail")
    apsr = load_profile("apsr")
    assert {f.id: f for f in check(tall_pdf, apsr, "single", colors=None).findings}["colour.grayscale"].level == "warn"

    # file.size fail when exceeding plos 10 MB limit
    big = tmp_path / "big.tiff"
    arr = np.random.default_rng(0).integers(0, 256, size=(2400, 2200, 3), dtype=np.uint8)
    Image.fromarray(arr).save(big, format="TIFF", compression="raw", dpi=(300, 300))
    assert "file.size" in ids(check(big, load_profile("plos"), "single"), "fail")


def test_high_if_spatial_gates_geometry_label_bloat_gutter_occlusion_axis_and_box_pad():
    from matplotlib.patches import FancyBboxPatch
    from figurista.craft import editorial_header, range_frame

    sci = load_profile("science")
    with figure(sci, "double", 70, look="journal") as fig_sci:
        fig_sci.add_subplot().plot([0, 1], [0, 1])
        editorial_header(fig_sci, "Forbidden Title Inside Science")
        assert {f.id: f for f in check_figure(fig_sci, sci)}["figure.forbids"].level == "fail"

    nat = load_profile("nature")
    with figure(nat, "double", 70, look="journal") as fig_geom:
        fig_geom.set_layout_engine(None)
        ax_squished = fig_geom.add_axes([0.1, 0.5, 0.8, 0.04])  # ~2.8 mm tall (< 6 mm fail)
        ax_squished.plot([0, 1], [0, 1])
        ax_a = fig_geom.add_axes([0.1, 0.1, 0.4, 0.35])
        ax_b = fig_geom.add_axes([0.3, 0.15, 0.4, 0.35])  # ~50% overlap fail
        ax_a.plot([0, 1], [0, 1])
        ax_b.plot([0, 1], [0, 1])
        fgeom = {f.id: f for f in check_figure(fig_geom, nat)}
        assert fgeom["layout.geometry"].level == "fail"

    with figure(nat, "double", 80, look="journal") as fig_hi:
        fig_hi.set_layout_engine(None)
        ax = fig_hi.add_axes([0.35, 0.18, 0.35, 0.68])
        x = np.linspace(0, 10, 80)
        ax.plot(x, 2 * x, lw=1.8)
        ax.scatter(np.full(15, 5.0), np.full(15, 10.0), s=10)
        # Centered text stamped directly over 15 scatter points + primary solid line
        ax.text(5.0, 10.0, "Curve Chew", ha="center", va="center", fontsize=6.5, fontweight="bold")
        ax.set_yticks([0, 10])
        ax.set_yticklabels(["Log GDP/cap (base 10, +1 SD)", "Short"], fontsize=6.5)
        ax.set_xticks([0, 4, 8, 9])  # Non-uniform (4, 4, 1)
        range_frame(ax, (0.0, 7.0), (0.0, 20.0), clip_ticks=False)  # Data extends to 10 > 7 overhang
        cax = fig_hi.add_axes([0.82, 0.18, 0.02, 0.68], label="<colorbar>")
        cax.set_yticks([])

        box = FancyBboxPatch((0.5, 12.0), 3.2, 0.95, boxstyle="round,pad=0.0,rounding_size=0.05")
        ax.add_patch(box)
        tb = ax.text(2.1, 12.475, "CRAMP", ha="center", va="center", fontsize=6.5)
        tb._figurista_box_patch = box

        fhi = {f.id: f for f in check_figure(fig_hi, nat)}
        assert fhi["layout.label_bloat"].level == "warn"
        assert fhi["layout.gutter_balance"].level == "warn"
        assert fhi["layout.occlusion"].level == "warn"
        assert any("crosses primary curve" in m for m in fhi["layout.occlusion"].measured)
        assert fhi["layout.axis_integrity"].level == "warn"
        assert fhi["layout.box_pad"].level == "warn"

    # Annotation whose leader arrow points to a curve must NOT trigger layout.occlusion when its text is clear
    with figure(nat, "single", 70, look="journal") as fig_ann:
        ax_ann = fig_ann.add_subplot()
        xa = np.linspace(0, 10, 40)
        ax_ann.plot(xa, 20.0 * np.exp(-0.4 * xa), lw=1.6)
        ax_ann.annotate(
            "Clear pocket",
            xy=(2.0, float(20.0 * np.exp(-0.8))),
            xytext=(7.0, 17.0),
            fontsize=6.5,
            arrowprops={"arrowstyle": "-", "lw": 0.6},
        )
        fann = {f.id: f for f in check_figure(fig_ann, nat)}
        assert fann["layout.occlusion"].level == "ok"

    # Categorical & datetime Line2D must never crash check_figure or place_callouts; also test layout.geometry warn + layout.engine fail
    import datetime as dt
    from figurista.craft import place_callouts

    with figure(nat, "single", 70, look="journal") as fig_cat:
        ax_cat = fig_cat.add_subplot()
        cats = ["Alpha", "Beta", "Gamma", "Delta", "Epsilon"]
        ax_cat.plot(cats, [1.0, 3.0, 2.0, 5.0, 4.0], lw=1.5)
        range_frame(ax_cat, (0.0, 4.0), None)
        place_callouts(ax_cat, [(2.0, 2.0, "Mid")])
        fcat = {f.id: f for f in check_figure(fig_cat, nat)}
        assert fcat["layout.occlusion"].level == "ok"

    with figure(nat, "single", 70, look="journal") as fig_dt:
        ax_dt = fig_dt.add_subplot()
        dates = [dt.date(2025, 1, d) for d in range(1, 7)]
        ax_dt.plot(dates, [2.0, 4.0, 3.0, 6.0, 5.0, 7.0], lw=1.5)
        fdt = {f.id: f for f in check_figure(fig_dt, nat)}
        assert "layout.occlusion" in fdt

    with figure(nat, "double", 80, look="journal") as fig_gw:
        fig_gw.set_layout_engine(None)
        fig_gw.add_axes([0.15, 0.4, 0.7, 0.11]).plot([0, 1], [0, 1])  # 8.8 mm (< 12 mm warn, >= 6 mm)
        assert {f.id: f for f in check_figure(fig_gw, nat)}["layout.geometry"].level == "warn"

    with figure(nat, "single", 28, look="journal") as fig_eng:
        for _ in range(5):
            ax_e = fig_eng.add_subplot(5, 1, _ + 1)
            ax_e.plot([0, 1], [0, 1])
            ax_e.set_xlabel("X label")
        assert {f.id: f for f in check_figure(fig_eng, nat)}["layout.engine"].level == "fail"
