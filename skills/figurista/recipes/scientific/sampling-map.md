# Sampling Map (Method)

## When
Showing geographic sampling sites, environmental stations, ecological transects, or multi-centre recruitment locations.

## Not When
Do not plot exact residential coordinates of human participants or sensitive endangered species nests (privacy/conservation risk).

## Data Shape
Site table (`site_id`, `lat`, `lon` or region code, `n_samples`, `stratum_or_habitat`, `period`).

## Must Annotate
- Scale bar (km), north orientation or lat/lon ticks, and coordinate reference/projection
- Marker size or label showing `n` per site and stratum cue (shape + colour)
- Inset locator map if study area is zoomed in

## Mistakes
- Plotting dense overlapping points at identical coordinates without jitter or count labels
- Using a saturated full-colour satellite base map that hides data symbols
- Exposing exact coordinates when cell counts are small (`n < 10`) for human subjects

## Evidence
- [E S5] Low-saturation neutral land/water base keeps data markers readable in grayscale
- [R J1] Clear legible typography and no decorative borders
- [T] Encode site `n` and stratum with both shape and colour
