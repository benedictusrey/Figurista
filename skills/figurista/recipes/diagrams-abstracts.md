# Flow Diagrams, PRISMA/CONSORT & Graphical Abstracts

Covers PRISMA 2020 systematic-review screening flows, CONSORT 2025 trial diagrams, and visual/graphical abstracts (`[R, J8, J12, J13; S7, S12, S16]`).

## Design Directives

- **Exact border-flush geometry:** Never invent pad offsets on `FancyBboxPatch` manually. Always draw nodes with `craft.flow_box(...)` (`pad=0.0`) and connect returned `(x0, y0, x1, y1)` anchors with `craft.flow_arrow(...)` (`shrinkA=0, shrinkB=0`) so arrows NEVER pierce box walls.
- **PRISMA / CONSORT hierarchy (`[S7]`):** Add a vertical left phase rail (`Identification`, `Screening`, `Included`), give the primary inclusion spine bolder left accent bars and formatted counts (`1,850` -> `240`), keep excluded boxes narrower and lighter (`#F8F9FA`) with explicit attrition percentages (`−84.5%`), and mark conceptual workflows `"Illustrative"` when counts are illustrative.
- **NEJM / Cell Graphical Abstracts (`[R, J8; S12]`):** Replace empty text-only boxes with a 3-stage narrative visual pipeline: (1) compact visual input table/cohort block, (2) live code-drawn mini data figure framed by technical dimension markers, and (3) verification proof scorecard + embedded Normal/CVD/Grayscale swatch strip! Ensure Elsevier GA exports meet pixel floors (`>= 1328×531 px` via `500 dpi` export).

## Idiom: Zero-Overlap PRISMA Flow Spine

```python
from figurista.craft import flow_arrow, flow_box, typo
from figurista.export import export
from figurista.preflight import check, check_figure
from figurista.profiles import load_profile
from figurista.style import figure

prof = load_profile("plos")
with figure(prof, "double", 88, look="journal") as fig:
    ax = fig.add_subplot()
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")
    b1 = flow_box(ax, 4.0, 4.8, 3.6, 1.3, "Records identified", "1,850 candidates", accent="#5c0d43")
    b2 = flow_box(ax, 4.0, 2.8, 3.6, 1.3, "Full-text screened", "1,545 eligible", accent="#5c0d43")
    ex = flow_box(ax, 9.2, 2.8, 3.4, 1.1, "Excluded at screen", "1,305 (−84.5%)")
    flow_arrow(ax, (4.0, b1[1]), (4.0, b2[3]))
    flow_arrow(ax, (b2[2], 2.8), (ex[0], 2.8))
    extra = check_figure(fig, prof)
```

## Mistakes

- Letting `FancyBboxPatch` pad inflate box walls past arrow endpoints so every arrow stabs through borders (`[T]`).
- Building graphical abstracts out of giant solid boxes full of centered boilerplate instead of showing actual data, dimension proofs, and CVD strips (`[S12]`).
- Using raw ASCII `->` or `x` instead of `craft.typo` Unicode `→` and `×`, or falling below Elsevier GA pixel floors (`[R, J8]`).
