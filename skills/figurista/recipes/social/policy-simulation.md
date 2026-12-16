# Policy Simulation (Social Discussion)

## When
Projecting counterfactual policy outcomes or welfare distributions under specified parameter scenarios derived from the paper's structural/reduced-form estimates.

## Not When
Do not display model projections as observed historical facts; mark `"Simulated"` clearly inside the figure.

## Data Shape
Scenario table (`scenario`, `outcome`, `point_estimate`, `band_low`, `band_high`, `baseline_ref`, `weights_note`).

## Must Annotate
- Prominent `"Simulated"` / `"Counterfactual projection"` label inside the plot area
- Status-quo reference scenario (`Ref`) and propagated parameter uncertainty (not just point lines)
- Key structural/equilibrium assumptions, survey weights, and SE clustering of underlying parameters

## Mistakes
- Omitting parameter uncertainty so counterfactual lines look exact
- Leaving status-quo baseline unplotted so net policy gain cannot be read
- Failing to mark simulated projections visibly inside the image

## Evidence
- [R J13] Honest separation of empirical estimates from model simulations
- [E S4] Direct difference bars or anchored range bands communicate scenario shifts accurately
- [T] Stamp `"Simulated"` cleanly inside the figure and anchor every scenario to status-quo zero/baseline
