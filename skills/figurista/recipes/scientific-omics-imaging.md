# Scientific Omics, Heatmaps, Micrographs & Synchronized Views

Covers volcano plots, clustered differential expression heatmaps, quantitative microscopy with line profiles, and Distill/eLife multi-view triptychs (`[E, S9, S10, S11, S16]`).

## Design Directives

- **Volcano + Heatmap pairing:** Group columns strictly by biological cohort (`Leukemia` | white split | `Melanoma`) with a top cohort color track bar (`S10`), split rows into Up/Down blocks with a clean gap, keep 2-char column labels (`L1`, `M1`) unrotated at `0°`, match colorbar top/bottom to the heatmap via GridSpec, and **bold + color-dot** the volcano-called probe IDs on the heatmap y-axis so panels converse (`[S18, S20]`).
- **Volcano typography & callouts:** Format `$-\mathrm{log}_{10}(\mathrm{FDR})$` with `fontsize >= 1.5 * text_min` so subscripts pass `text.min`; place count strips clear of dots; draw cutoffs strictly within plot limits via `craft.ref_line`; route extreme probe hits cleanly via `craft.place_callouts`.
- **Microscopy + quantification:** Crop tightly around the segmented cell centroid so it fills the frame (avoiding >70% empty background noise), attach a height-matched colorbar directly next to the image via `craft.attach_colorbar(ax_img, im)` (`pad <= 0.06`, never stranded across wide gutters `[S11]`), match side-by-side plot-box top/bottom heights, annotate diameter bands cleanly (`Ø µm`), and place optical callouts (`Phase halo`, `Background`) in open baseline air with ZERO primary-curve crossing.
- **Matrix diagonals & networks:** Mask identity diagonals in distinct charcoal (`#2B2B2B`) outside the sequential colormap (`S11`), or link bipartite categories via curved cubic-Bezier paths (`S16`).

## Idiom: Grouped Heatmap Track + Grounded Micrograph Profile

```python
from figurista.craft import align_panel_labels, attach_colorbar, place_callouts, range_frame, ref_line, typo
from figurista.preflight import check_figure
from figurista.profiles import load_profile
from figurista.style import figure

prof = load_profile("plos")
with figure(prof, "double", 88, look="journal") as fig:
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.35], wspace=0.22)
    ax_img = fig.add_subplot(gs[0])
    im = ax_img.imshow(cell_qpi, cmap="viridis", extent=[0, width_um, 0, height_um])
    attach_colorbar(ax_img, im, label="Phase intensity (8-bit)")
    ax_prof = fig.add_subplot(gs[1])
    ax_prof.fill_between(dist_um, 0.0, profile_vals, color="#5c0d43", alpha=0.14)
    ax_prof.plot(dist_um, profile_vals, color="#5c0d43", lw=1.6)
    ref_line(ax_prof, bg_level, axis="y", span=(0.0, float(dist_um.max())))
    ax_prof.set_xlabel(typo("Lateral distance A -> A' (um)"))
    place_callouts(ax_prof, [(peak_x, peak_y, typo("Peak / 134.5 um2"), "#5c0d43")], fontsize=8.0)
    range_frame(ax_prof, (0, float(dist_um.max())), (0, float(profile_vals.max()) * 1.15))
    align_panel_labels(fig, [ax_img, ax_prof], prof)
    extra = check_figure(fig, prof)
```

## Mistakes

- Interleaving heatmap sample columns or leaving `probe_1234` / `um2` / `-log10(FDR)` ASCII leaks in print labels (`[T]`).
- Filling `fill_between(x, y, y.min())` so area shading hovers awkwardly above `y = 0`, or omitting the micrograph intensity colorbar (`[E, S11]`).
- Colliding volcano labels onto points/spines instead of offsetting via `callout_label` + `check_figure`.
