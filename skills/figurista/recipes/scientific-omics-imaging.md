# Scientific Omics, Heatmaps, Micrographs & Synchronized Views

Covers volcano plots, clustered differential expression heatmaps, quantitative microscopy with line profiles, and Distill/eLife multi-view triptychs (`[E, S9, S10, S11, S16]`).

## Design Directives

- **Volcano + Heatmap pairing:** Group columns strictly by biological cohort (`Leukemia` | white split | `Melanoma`) with a top cohort color track bar (`S10`), split rows cleanly into Up/Down blocks, keep rotated x-ticks well spaced, and pair a crisp colorbar matching the heatmap height.
- **Volcano typography & callouts:** Always format `$-\mathrm{log}_{10}(\mathrm{FDR})$` via Matplotlib mathtext (never `-log10` or Arial-missing `₁₀`), strip `Probe_` code prefixes unless accession-required, label dashed cutoff thresholds (`FDR = 0.05`, `|Δ| = 1`), and connect repelled top-hit labels with crisp `0.5 pt` leaders (`craft.callout_label`).
- **Microscopy + quantification:** Pair micrographs with a calibrated scale bar (`µm`), matched colorbar for pixel intensity (`S11`), segmented object contour (`µm²`), and explicit `A → A'` cross-section markers linked to a grounded (`y = 0`) profile plot.
- **Matrix diagonals & networks:** Mask identity diagonals in distinct charcoal (`#2B2B2B`) outside the sequential colormap (`S11`), or link bipartite categories via curved cubic-Bezier paths (`S16`).

## Idiom: Grouped Heatmap Track + Grounded Micrograph Profile

```python
from figurista.craft import callout_label, range_frame, typo
from figurista.preflight import check_figure
from figurista.profiles import load_profile
from figurista.style import figure, panel_label

prof = load_profile("plos")
with figure(prof, "double", 88, look="journal") as fig:
    gs = fig.add_gridspec(1, 2, width_ratios=[1.05, 1.25], wspace=0.22)
    ax_img = fig.add_subplot(gs[0])
    im = ax_img.imshow(cell_qpi, cmap="viridis", extent=[0, width_um, 0, height_um])
    fig.colorbar(im, ax=ax_img, fraction=0.046, pad=0.04, label="Phase intensity (8-bit)")
    ax_prof = fig.add_subplot(gs[1])
    ax_prof.fill_between(dist_um, 0.0, profile_vals, color="#5c0d43", alpha=0.14)
    ax_prof.plot(dist_um, profile_vals, color="#5c0d43", lw=1.6)
    ax_prof.set_xlabel(typo("Lateral distance A -> A' (um)"))
    callout_label(ax_prof, peak_x, peak_y, typo("Area: 134.5 um2"), dx_pt=-36, dy_pt=12)
    range_frame(ax_prof, (0, float(dist_um.max())), (0, float(profile_vals.max()) * 1.15))
    panel_label(ax_img, 0, prof)
    panel_label(ax_prof, 1, prof)
    extra = check_figure(fig, prof)
```

## Mistakes

- Interleaving heatmap sample columns or leaving `probe_1234` / `um2` / `-log10(FDR)` ASCII leaks in print labels (`[T]`).
- Filling `fill_between(x, y, y.min())` so area shading hovers awkwardly above `y = 0`, or omitting the micrograph intensity colorbar (`[E, S11]`).
- Colliding volcano labels onto points/spines instead of offsetting via `callout_label` + `check_figure`.
