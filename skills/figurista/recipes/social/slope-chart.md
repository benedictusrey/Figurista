# Slope Chart (Social Results)

## When
Comparing paired before/after or two-wave measurements across 3–8 units, countries, or cohorts.

## Not When
Do not plot > 10 crossing lines in one panel (split into small panels or spotlight 1–2 focal trajectories).

## Data Shape
Paired table (`unit`, `period_1_val`, `period_2_val`, `weights_note`, `se_1`, `se_2`).

## Must Annotate
- Direct unit labels and exact values on left and right endpoints
- Explicit survey weight or administrative source note and reference benchmark if relevant
- Visual emphasis (plum/bold) on the focal trajectories vs muted gray for background units

## Mistakes
- Using disconnected grouped bar charts when direct pairing of slopes tells the shift clearly
- Allowing endpoint text labels to overlap without vertical nudging
- Extending slopes across unequal time intervals without labeling exact years

## Evidence
- [E S4] Connecting lines make rank reversals and direction of change immediate
- [R J1] Remove interior gridlines and detached legends via direct endpoint labels
- [T] Use `/spotlight` whenever highlighting 1–2 focal units among 4–8 comparators
