# Choropleth Map (Social Results)

## When
Visualizing geographic disparities in survey outcomes, election shares, or administrative indicators across well-populated polygons.

## Not When
Do not plot individual village GPS points or small-cell polygons (`n < 10` interviews) where respondents or communities can be identified; warn and aggregate to larger districts.

## Data Shape
Area table (`region_id`, `value`, `n_respondents`, `survey_weight_flag`, `se_or_moe`).

## Must Annotate
- Minimum cell count (`min n`) and aggregation level confirming privacy preservation (no identifiable villages/individuals)
- Survey weight note, missing-data category, and sequential/diverging scale with clear bin cutoffs
- Companion bar/dot summary or inset when tiny high-density areas (cities) vanish on a large map

## Mistakes
- Plotting GPS pins of small villages with 3–5 interviews (severe re-identification risk)
- Using raw totals rather than per-capita rates or weighted survey estimates
- Using non-monotonic rainbow scales that break in grayscale print

## Evidence
- [E S5] Perceptually uniform sequential/diverging palettes maintain rank in grayscale
- [R J10] APSR requires grayscale contrast and ethical transparency
- [T] Trigger a privacy warning and aggregate upward whenever any geographic cell has `n < 10`
