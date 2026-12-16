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

