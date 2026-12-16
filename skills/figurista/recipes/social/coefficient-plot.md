# Coefficient Plot (Social Results)

## When
Presenting regression estimates, marginal effects, or subgroup treatment effects with confidence intervals across predictors or models.

## Not When
Do not omit the reference category or mix unstandardized coefficients across incompatible unit scales without standardizing or labeling units.

## Data Shape
Regression table (`term`, `estimate`, `ci_low`, `ci_high`, optional `ci90_low`/`ci90_high`, `model`, `n`, `weights`, `se_cluster`, `ref_category`).

## Must Annotate
- Vertical zero/null dashed line (`0` for linear/log-odds, `1` for odds ratios)
- Exact CI level (e.g. `95% CI`), SE clustering level, survey weight status, and sample `n`
- Reference category named explicitly (e.g. `Ref: Non-voters` or `0 = Ref` marker row)

## Mistakes
- Sorting coefficients arbitrarily alphabetically instead of by effect magnitude or theoretical group
- Leaving standard error clustering and survey weights unstated
- Omitting the omitted reference baseline category from axis labels or legend

## Evidence
- [E S4] Horizontal dot-and-whisker alignment lets readers scan sign and magnitude cleanly
- [R J4] Name uncertainty bounds, sample size n, and statistical specification
- [T F3 F10] Sort coefficients by effect size within logical blocks, bold the focal estimate, and state exact n
