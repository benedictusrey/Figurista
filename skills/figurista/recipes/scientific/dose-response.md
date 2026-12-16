# Dose Response (Results)

## When
Measuring response across concentrations, doses, times, or intensities with fitted Hill/sigmoid or spline curves.

## Not When
Do not connect discrete unordered categories with curves or interpolate across missing time intervals silently.

## Data Shape
Table of `dose_or_time`, `response`, `condition`, `replicate`, with explicit `NaN` rows where readings failed or dropped out.

## Must Annotate
- Individual replicate points or error bars (named SD/95% CI) at every tested dose
- Log base clearly marked on dose axis (e.g. `Concentration (log10 uM)`) plus vehicle (`0`) break if included
- EC50 / IC50 or slope estimate with uncertainty interval and `n` per curve; visibly broken line at missing intervals

## Mistakes
- Bridging a missing timepoint with a continuous line segment instead of leaving a gap
- Plotting `0` concentration directly on a log axis at an arbitrary fake decade without a break mark
- Showing smoothed fitted curves without the underlying measured dose points

## Evidence
- [E S4] Aligned curves with shared reference markers support direct potency comparison
- [R J1] Axis units in parentheses, zero background gridlines
- [T] Keep missing intervals broken (`NaN` split) and mark EC50 with a subtle vertical drop-line
