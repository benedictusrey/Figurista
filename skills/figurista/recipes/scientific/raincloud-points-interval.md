# Raincloud or Points Plus Interval (Results)

## When
Comparing continuous measurements across 2–5 groups (especially when `n <= 30`, skewed, or bimodal).

## Not When
Do not summarize small continuous samples with bar charts + dynamite error bars.

## Data Shape
Tidy observations (`group`, `value`, optional `replicate_id`), one row per experimental unit.

## Must Annotate
- Individual raw data points with jitter/beeswarm alongside median/mean and named interval (SD, 95% CI, or IQR)
- Exact `n` beneath every group label and count of missing (`NaN`) rows
- Statistical comparison brackets only where pre-specified, naming the exact test and `P` value

## Mistakes
- Hiding raw observations behind bar charts or plain boxplots for small `n`
- Plotting technical replicates as independent biological `n`
- Truncating a bar baseline above zero when bars are used

## Evidence
- [E S2] Weissgerber et al. showed bar graphs obscure distributions in 85.6% of physiology papers
- [R J4] Nature Human Behaviour requires centre, error bar definition, n, test, and P values
- [T F3 F5] Show raw points at ~0.65 alpha behind bold black/dark summary markers, state exact n, and omit gridlines
