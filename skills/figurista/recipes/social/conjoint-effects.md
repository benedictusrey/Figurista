# Conjoint Effects (Social Results)

## When
Presenting Average Marginal Component Effects (AMCEs) or Marginal Means from multi-attribute conjoint survey experiments.

## Not When
Do not report AMCEs alone without warning when subgroup differences depend on reference-category baseline levels (show Marginal Means too).

## Data Shape
Conjoint estimates (`attribute`, `level`, `amce_or_mm`, `ci_low`, `ci_high`, `is_reference`, `n_respondents`, `n_tasks`, `se_cluster`).

## Must Annotate
- Reference baseline level clearly marked at `0.0` (e.g. open circle on the zero line labeled `(Ref)`)
- Respondent-clustered standard errors (`se_cluster = respondent_id`), `n` respondents vs total profile tasks, and weights
- Explicit metric label (`AMCE` vs `Marginal Mean`, with `0.5` null line for forced-choice MM)

## Mistakes
- Comparing subgroup AMCEs across groups without checking Marginal Means (reference category shift artefact)
- Treating profile tasks as independent instead of clustering SEs at the respondent level
- Omitting the reference level row so readers cannot tell what the contrast is against

## Evidence
- [E S4] Grouped horizontal forest layout preserves attribute hierarchy cleanly
- [R J4] Name exact n (respondents and tasks) and clustering
- [T] Plot reference levels explicitly as open circles on the zero reference line
