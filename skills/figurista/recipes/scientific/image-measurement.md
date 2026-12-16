# Image Plus Measurement (Results)

## When
Showing microscopy, histology, gel/blot, or materials micrographs paired with quantitative measurements extracted from multiple fields/replicates.

## Not When
Do not present a single cherry-picked image as quantitative proof without accompanying replicate distributions.

## Data Shape
Raw image file (`.tif`/`.png`, uncompressed/lossless, uncropped or crop-boxed) paired with tidy replicate measurements (`image_id`, `group`, `metric`).

## Must Annotate
- High-contrast physical scale bar with exact unit (`um`, `nm`, `mm`) directly on the micrograph
- Channel colour labels inside the panel using colour-blind-safe hues (magenta/cyan, never red/green)
- Paired quantitative panel (`n` cells/fields and `n` biological replicates) showing the imaged sample

## Mistakes
- Showing red-green dual fluorescence overlays that fail deuteranopia/protanopia checks
- Writing microscopic scale bar values in tiny unreadable font or omitting scale bars
- Adjusting brightness/contrast nonlinearly or omitting how many biological replicates the image represents

## Evidence
- [R J5] No red-with-green encodings; minimum 300 dpi for photographic panels
- [E S2] Pair representative images with raw replicate quantitative plots
- [T] Place white scale bar with dark backing strip in bottom-right corner
