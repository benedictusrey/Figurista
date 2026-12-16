# Predicted Probabilities (Social Results)

## When
Interpreting logit, probit, multinomial, or interaction models on the substantive probability scale across key covariate values.

## Not When
Do not plot raw log-odds interactions without translating into predicted probabilities or average marginal effects.

## Data Shape
Prediction grid (`x_value`, `group`, `pred_prob`, `ci_low`, `ci_high`, `observed_rug_flag`, `weights_note`, `cluster_note`).

## Must Annotate
- Reference category / held-at values for remaining covariates (e.g. "Observed-value margins" or "Median covariates")
- Survey weighting, SE clustering method, and exact confidence interval level (`95% CI`)
- Range of empirical data support (rug plot or density strip) to flag extrapolation

## Mistakes
- Plotting predictions outside observed covariate support without warning or rug marks
- Failing to specify whether covariates were held at means vs observed-value averaged
- Using overlapping semi-transparent bands that turn muddy in grayscale print

## Evidence
- [E S4] Probability scale supports direct substantive comparison across groups
- [R J11] Distinct line styles and marker shapes preserve clarity in monochrome print
- [T] Add a subtle bottom rug or density strip showing actual respondent density
