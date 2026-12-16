# Survival With Risk Table (Results)

## When
Presenting Kaplan-Meier or cumulative incidence time-to-event outcomes across 2–5 cohorts.

## Not When
Do not plot final survival percentages as bar charts when censoring or follow-up duration varies.

## Data Shape
Individual time-to-event data (`time`, `event` 0/1, `group`) or pre-computed KM steps (`time`, `surv`, `ci_low`, `ci_high`, `n_risk`).

## Must Annotate
- Step function (never linear diagonals between event times) with 95% CI bands and censoring tick marks
- Aligned number-at-risk table directly beneath the x-axis at regular time ticks
- Hazard ratio (95% CI), log-rank `P` value, and exact starting `n` per arm

## Mistakes
- Omitting the number-at-risk table so late tail steps look statistically reliable at `n = 2`
- Drawing smooth straight lines between survival steps instead of right-continuous steps
- Dropping censoring ticks when dropout rates differ between arms

## Evidence
- [E S4] Vertically aligned number-at-risk table shares the exact time coordinate with the curves
- [R J4] Report sample size, uncertainty bands, and exact statistical test
- [T] Label curves directly at the right edge to remove eye-jumping to a legend
