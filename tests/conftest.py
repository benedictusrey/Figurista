from __future__ import annotations

import pytest


@pytest.fixture
def nature_files(tmp_path):
    from figurista.export import export
    from figurista.profiles import load_profile
    from figurista.style import figure, panel_label

    p = load_profile("nature")
    with figure(p, "single", 60) as fig:
        ax = fig.add_subplot()
        ax.plot([0, 1, 2], [0, 1, 4])
        ax.set_xlabel("Time (h)")
        panel_label(ax, 0, p)
        return {f.suffix: f for f in export(fig, tmp_path / "fig1", p, ["pdf", "svg"])}


@pytest.fixture
def sample_png(tmp_path):
    from PIL import Image, ImageDraw

    path = tmp_path / "sample.png"
    im = Image.new("RGBA", (600, 400), (255, 255, 255, 255))
    draw = ImageDraw.Draw(im)
    draw.line([(40, 340), (560, 40)], fill=(92, 13, 67, 255), width=3)
    im.save(path, dpi=(300, 300))
    return path


@pytest.fixture
def plain_mpl_pdf(tmp_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    path = tmp_path / "plain.pdf"
    with matplotlib.rc_context({"pdf.fonttype": 3}):
        fig = plt.figure(figsize=(89.0 / 25.4, 60.0 / 25.4))
        ax = fig.add_subplot()
        ax.plot([0, 1, 2], [0, 1, 4])
        ax.set_xlabel("Time (h)")
        fig.savefig(path, format="pdf")
        plt.close(fig)
    return path


@pytest.fixture
def tight_bbox_svg(tmp_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    path = tmp_path / "tight.svg"
    with matplotlib.rc_context({"svg.fonttype": "none"}):
        fig = plt.figure(figsize=(89.0 / 25.4, 60.0 / 25.4))
        ax = fig.add_subplot()
        ax.plot([0, 1, 2], [0, 1, 4])
        ax.set_xlabel("Time (h)")
        fig.savefig(path, format="svg", bbox_inches="tight")
        plt.close(fig)
    return path

