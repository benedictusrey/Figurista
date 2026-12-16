# Event Study (Social Results)

## When
Evaluating dynamic Difference-in-Differences leads and lags around treatment adoption to inspect pre-trends and dynamic treatment paths.

## Not When
Do not pool staggered cohorts via naive TWFE without noting estimator (e.g. Sun-Abraham, Callaway-Sant'Anna) and reference period.

## Data Shape
Relative-time table (`rel_time`, `estimate`, `ci_low`, `ci_high`, `n_units`, `weights_note`, `se_cluster`).

## Must Annotate
- Reference period explicitly plotted at zero (`t = -1`, labeled `Ref`) and horizontal zero line
- Vertical dashed adoption boundary between pre-periods and post-periods
- SE clustering unit, sample weights (if any), estimator name, and `"Simulated"` label if synthetic

## Mistakes
- Connecting `t = -1` and `t = 0` without marking the omitted reference base period
- Dropping far pre- or post-leads/lags silently when cohort composition changes (`bin endpoints`)
- Omitting SE clustering level (e.g. state-clustered vs unit-clustered)

## Evidence
- [E S4] Aligned pre-period points around zero visually test the parallel-trends assumption
- [R J10] APSR requires grayscale readability and transparent specifications
- [T] Plot pre-periods in muted gray and post-treatment estimates in focal plum
