# Scale Context (Introduction)

## When
Orienting readers across physical scales (nanometres to metres, milliseconds to decades) or comparing magnitude relative to a known reference.

## Not When
Do not use log-compressed bar charts starting at arbitrary values when raw differences matter.

## Data Shape
Table of `entity`, `scale_value`, `unit`, `category`, and `reference_flag`.

## Must Annotate
- Explicit log or linear axis ticks with physical units in parentheses
- Clear reference benchmark(s) directly labeled on the scale
- Exact value or range span for the study target

## Mistakes
- Using a bar chart on a log scale (bar length implies linear zero ratios)
- Omitting units in parentheses on the axis label
- Mixing orders of magnitude without clear tick subdivisions

## Evidence
- [R J1] Axis units appear in parentheses in Nature specifications
- [E S4] Position along a common scale is decoded more accurately than area or radius
- [T] Use dot/range markers rather than bars on log axes
