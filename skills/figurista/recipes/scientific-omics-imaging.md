# Scientific Omics, Heatmaps, Micrographs & Synchronized Views

Covers volcano plots, clustered differential expression heatmaps, quantitative microscopy with line profiles, and Distill/eLife multi-view triptychs (`[E, S9, S10, S11, S16]`).

## Design Directives

- **Volcano + Heatmap pairing:** Group columns strictly by biological cohort (`Leukemia` | white split | `Melanoma`) with a top cohort color track bar (`S10`), split rows into Up/Down blocks with a clean gap, keep 2-char column labels (`L1`, `M1`) unrotated at `0°`, match colorbar top/bottom to the heatmap via GridSpec, and **bold + color-dot** the volcano-called probe IDs on the heatmap y-axis so panels converse (`[S18, S20]`).
- **Volcano typography & callouts:** Format `$-\mathrm{log}_{10}(\mathrm{FDR})$` with `typography.ensure_mathtext_floor(pt, prof, label)` so subscripts pass `text.min` without exceeding `text.max`; place count strips clear of dots via `spatial.auto_headroom`; draw cutoffs strictly within plot limits via `craft.ref_line`; route extreme probe hits with zero leader crossings via `spatial.smart_annotate(..., bounds_data=quadrant_bounds, prefer=side)`.
- **Microscopy + quantification:** Calibrate contrast with `imaging.normalize_contrast`, crop dead background with `imaging.smart_crop_roi`, place exact calibrated scale bars with `imaging.smart_scale_bar`, composite fluorescence channels CVD-safely via `imaging.composite_fluorescence` (magenta/cyan/amber), add orientation-safe zoomed insets via `imaging.add_zoom_inset`, attach a height-matched colorbar via `craft.attach_colorbar(ax_img, im)` (`pad <= 0.06`, never stranded across wide gutters `[S11]`), normalize labels with `typography.smart_typo`, and keep optical callouts in open baseline air with ZERO primary-curve crossing.
- **Matrix diagonals & networks:** Mask identity diagonals in distinct charcoal (`#2B2B2B`) outside the sequential colormap (`S11`), or link bipartite categories via curved cubic-Bezier paths (`S16`).

## Idiom: Grouped Heatmap Track + Grounded Micrograph Profile

```python
from figurista.craft import align_panel_labels, attach_colorbar, range_frame, ref_line
from figurista.imaging import smart_scale_bar
from figurista.preflight import check_figure
from figurista.profiles import load_profile
from figurista.spatial import smart_annotate
from figurista.style import figure
from figurista.typography import smart_typo

prof = load_profile("plos")
with figure(prof, "double", 88, look="journal") as fig:
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.35], wspace=0.22)
    ax_img = fig.add_subplot(gs[0])
    im = ax_img.imshow(cell_qpi, cmap="viridis", extent=[0, width_um, height_um, 0])
    smart_scale_bar(ax_img, cell_qpi, px_um, bar_um=5.0, corner="auto")
    attach_colorbar(ax_img, im, label="Phase intensity (8-bit)")
    ax_prof = fig.add_subplot(gs[1])
    ax_prof.fill_between(dist_um, 0.0, profile_vals, color="#5c0d43", alpha=0.14)
    ax_prof.plot(dist_um, profile_vals, color="#5c0d43", lw=1.6)
    ref_line(ax_prof, bg_level, axis="y", span=(0.0, float(dist_um.max())))
    ax_prof.set_xlabel(smart_typo("Lateral distance A -> A\u2032 (um)"))
    smart_annotate(ax_prof, (peak_x, peak_y), smart_typo("Peak / 134.5 um2"), fontsize=8.0)
    range_frame(ax_prof, (0, float(dist_um.max())), (0, float(profile_vals.max()) * 1.15))
    align_panel_labels(fig, [ax_img, ax_prof], prof)
    extra = check_figure(fig, prof)
```

## Mistakes

- Interleaving heatmap sample columns or leaving `probe_1234` / `um2` / `-log10(FDR)` ASCII leaks in print labels (`[T]`).
- Filling `fill_between(x, y, y.min())` so area shading hovers awkwardly above `y = 0`, or omitting the micrograph intensity colorbar (`[E, S11]`).
- Colliding volcano labels onto points/spines instead of offsetting via `callout_label` + `check_figure`.
