# Attrition Flow (Social Method)

## When
Tracking survey panel waves, field experiment compliance, or administrative record linkage losses across stages.

## Not When
Do not hide differential attrition across treatment arms inside pooled overall totals.

## Data Shape
Stage counts by arm (`stage`, `arm`, `n_retained`, `n_lost`, `reason`, `survey_weighted_share`).

## Must Annotate
- Retention rate (`%`) and exact `n` per arm at baseline and final analytical sample
- Differential attrition test or balance note comparing treatment vs control dropout
- Whether follow-up weights or inverse-probability weights are applied

## Mistakes
- Reporting only final analytic `n` without showing baseline recruitment and wave dropout
- Pooling attrition across arms when control dropout differs from treatment
- Dropping non-response / "don't know" exclusions without recording their count

## Evidence
- [R J4] Transparent sample retention and exclusion counts required for empirical credibility
- [E S4] Side-by-side retention bars or parallel Sankey tracks highlight differential attrition
- [T] Show unweighted raw `n` alongside weighted retention percentages
