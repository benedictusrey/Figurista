# Motivating Trend (Social Introduction)

## When
Opening with a historical macro, survey, or administrative time trend that frames the empirical puzzle.

## Not When
Do not cherry-pick start/end years to manufacture a steep slope or conceal seasonal breaks.

## Data Shape
Tidy time series (`year_or_date`, `group`, `value`, `weighted_flag`, `se_or_ci`).

## Must Annotate
- Direct series labels at line ends, survey weighting status, and exact `n` or source universe
- Policy shock or structural break lines labeled directly above the panel
- Reference baseline or pre-period context; identify whether units are real, inflation-adjusted, or weighted

## Mistakes
- Dual y-axes with unrelated scales that visually force fake crossovers
- Dropping survey weights or splicing incompatible survey waves without a break mark
- Truncating a bar-chart baseline above zero on aggregate trend bars

## Evidence
- [E S4] Direct endpoint labels beat detached colour legends
- [R J10] APSR requires clear disclosure and readable grayscale/tint contrast
- [T] Keep focus trend in plum/bold and comparator trends in dark gray
