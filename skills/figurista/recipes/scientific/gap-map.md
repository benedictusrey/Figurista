# Gap Map (Introduction)

## When
Showing where prior measurements exist across parameter space, taxa, regions, or conditions, and where evidence is missing.

## Not When
Do not use when continuous bivariate correlation is the actual finding (use a scatter or dose-response plot).

## Data Shape
Tidy table of `x_category`, `y_category`, `study_count` (integer >= 0), and optional `median_effect`.

## Must Annotate
- Zero cells visibly distinct (empty or pale border, never omitted)
- Exact count of studies (`k`) inside cells or in colourbar legend
- Highlighted target gap cell(s) matching the paper's central question

## Mistakes
- Using a rainbow colour scale for study counts instead of sequential single-hue luminance
- Leaving empty combinations out of the grid so missingness disappears
- Encoding two unrelated metrics in the same cell without a clear key

## Evidence
- [E S5] Sequential single-hue palettes avoid artificial perceptual edges
- [E S4] Aligned matrix positions support rapid lookup across two factors
- [T] Outline the study's target gap cells with a dark border to anchor the claim
