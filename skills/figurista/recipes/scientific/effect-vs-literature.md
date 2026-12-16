# Effect Compared With Literature (Discussion)

## When
Placing the new study's measured effect size and uncertainty directly alongside earlier published estimates.

## Not When
Do not mix incompatible effect-size scales (e.g. raw difference with standardized Cohen's d) on one axis without conversion.

## Data Shape
Table of `study_label`, `year`, `estimate`, `ci_low`, `ci_high`, `n`, `is_current_study`.

## Must Annotate
- Effect metric name and zero/null reference line (`0` for differences, `1` for ratios)
- Exact `n` and uncertainty interval (95% CI) for every study
- Visual distinction highlighting the current study row at bottom or top

## Mistakes
- Plotting prior point estimates without their uncertainty intervals
- Omitting how prior estimates were converted or filtered
- Mixing subgroup estimates with overall pooled estimates without separation

## Evidence
- [E S4] Aligned forest-style dot-and-interval rows maximize precision of comparison
- [R J4] Name uncertainty intervals and sample sizes explicitly
- [T] Highlight current study in focal plum bold while keeping prior studies dark gray
