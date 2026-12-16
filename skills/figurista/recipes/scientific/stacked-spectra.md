# Stacked Spectra (Results)

## When
Comparing XRD, NMR, FTIR, UV-Vis, mass spectra, or electrophysiological traces sharing a common x-axis across conditions or time.

## Not When
Do not use arbitrary y-offsets without showing a scale bar or baseline markers when peak amplitudes matter.

## Data Shape
Long or wide spectral table (`x_axis`, `intensity`, `sample_label`, `condition`).

## Must Annotate
- Physical x-axis units in parentheses (`2theta (deg)`, `Chemical shift (ppm)`, `Wavenumber (cm-1)`)
- Vertical intensity scale bar or y-tick baseline offsets per trace
- Direct trace labels on the left/right margin plus dashed vertical markers on diagnostic peaks

## Mistakes
- Plotting 6 overlapping unstacked spectra on one baseline so peaks obscure one another
- Failing to indicate whether traces are normalized or raw intensity
- Inverting NMR/FTIR x-axis conventions unexpectedly without clear tick labeling

## Evidence
- [R J1] Axis units in parentheses, clean white background without interior grids
- [E S4] Vertical small-multiple stacking preserves horizontal peak alignment
- [T] Alternate or spotlight key diagnostic peaks with vertical dashed guides
