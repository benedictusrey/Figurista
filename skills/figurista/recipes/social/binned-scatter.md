# Binned Scatter (Social Results)

## When
Visualizing the relationship between two continuous variables across thousands or millions of observations without overplotting.

## Not When
Do not use for small datasets (`n < 150`) where raw individual points fit cleanly without binning.

## Data Shape
Individual microdata (`x`, `y`, optional `controls`, `weight`, `cluster_id`) or pre-binned quantiles (`bin_x`, `bin_mean_y`, `ci_low`, `ci_high`, `n_per_bin`).

## Must Annotate
- Number of equal-count bins (e.g. `20 quantile bins`), whether residualized on controls, and survey weights
- Fitted slope + SE clustered at the design unit (`cluster_id`) and exact microdata `N`
- Spread indicator (bin SE/CI or quantile ribbon) so variance is not hidden behind bin means

## Mistakes
- Showing bin means alone without stating `N` or showing conditional dispersion
- Residualizing axes without mentioning what fixed effects or covariates were partialled out
- Failing to apply survey weights when constructing quantile bins

## Evidence
- [E S2] Show underlying uncertainty alongside summary bin points
- [E S4] Linear slope over aligned bin centroids makes functional form immediately testable
- [T] Overlay crisp quantile bins + 95% CI bars with subtle fitted regression line
