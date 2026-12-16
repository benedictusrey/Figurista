# Forest Plot of Earlier Estimates (Social Discussion)

## When
Synthesizing the current study's estimate alongside prior empirical papers in political science, economics, psychology, or sociology.

## Not When
Do not pool estimates computed with incompatible estimands (e.g. ATE vs ATT vs standardized beta) without converting or separating panels.

## Data Shape
Meta-comparison table (`study`, `year`, `country_or_context`, `estimate`, `ci_low`, `ci_high`, `n`, `weights_used`, `se_cluster`, `ref_category`).

## Must Annotate
- Harmonized estimand and reference category, SE clustering differences, and survey weight usage across studies
- Sample size (`n`) column aligned next to each study label
- Zero null line and clear visual highlight for the current paper's estimate

## Mistakes
- Mixing unclustered and clustered intervals or different reference categories silently
- Dropping studies with null or opposing findings from the literature comparison
- Using random-size marker squares without noting whether size reflects `n` or inverse-variance weight

## Evidence
- [E S4] Tabular-aligned forest rows support rapid cross-study precision comparison
- [R J10] Monochrome/grayscale-compatible contrast for APSR and social journals
- [T] Annotate estimand, weights, and clustering differences directly in a slim right column
