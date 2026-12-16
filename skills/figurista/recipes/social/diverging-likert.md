# Diverging Likert (Social Results)

## When
Comparing ordered agreement, satisfaction, or trust distributions across survey items or demographic subgroups.

## Not When
Do not drop `"Don't know"`, `"Refused"`, or `"Not applicable"` responses to force remaining categories to sum to 100%.

## Data Shape
Item summary table (`item`, `strongly_disagree`, `disagree`, `neutral`, `agree`, `strongly_agree`, `dont_know_or_missing`, `n`, `weighted_flag`, `ref_category`).

## Must Annotate
- Explicit separate bar or column on the right for `"Don't know / No answer (%)"` alongside total `n`
- Survey weight status, SE/CI clustering if subgroup differences are tested, and neutral/midpoint reference line
- Exact percentage labels on outer/major segments

## Mistakes
- Dropping 10–15% `"Don't know"` responses and rescaling remaining responses to 100%
- Using saturated diverging red-green fills that fail CVD and grayscale checks
- Sorting items arbitrarily rather than by net agreement or thematic group

## Evidence
- [E S4] Diverging bars aligned at a common midpoint ease net-balance comparison while separate DK bars preserve truth
- [R J5] Never use red-green diverging encodings
- [T] Place `"Don't know (%)"` in a dedicated neutral-gray aligned sub-column to the right
