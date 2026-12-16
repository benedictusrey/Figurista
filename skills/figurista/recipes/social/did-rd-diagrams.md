# Difference-in-Differences & Regression Discontinuity Diagrams (Social Method)

## When
Illustrating identification logic (parallel trends + counterfactual gap for DiD; forcing-variable cutoff, bandwidth, and jump for RD).

## Not When
Do not label an illustrative conceptual identification diagram as real empirical estimates (or mark clearly `"Simulated"` if synthetic).

## Data Shape
Grid or empirical bin means (`running_or_time`, `group`, `outcome_mean`, `ci`, `cutoff_or_treat_time`).

## Must Annotate
- Explicit treatment cutoff / adoption date vertical dashed line and counterfactual reference trajectory
- Bandwidth / clustering / fixed-effect specification note and `"Simulated"` label if synthetic
- Exact reference group (never-treated / below-cutoff) and treatment contrast arrow

## Mistakes
- Showing a smooth schematic counterfactual without marking it as conceptual or simulated
- Ignoring local bandwidth boundaries or donut-hole exclusions in RD illustrations
- Using colour alone without dashed vs solid line styles for counterfactual vs observed

## Evidence
- [E S4] Direct gap bracket turns counterfactual difference into immediate length reading
- [R J11] Solid vs dashed lines remain clear in monochrome print
- [T] Annotate `"Simulated"` inside any synthetic identification illustration
