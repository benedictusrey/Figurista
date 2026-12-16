# Earlier Results in Small Panels (Introduction)

## When
Comparing published baselines, prior curves, or competing methods side by side on a shared scale to motivate the new study.

## Not When
Do not combine incompatible units onto a single unnormalized axis or hide sample sizes from prior papers.

## Data Shape
Long table with `study_label`, `x`, `y`, optional `ci_low`, `ci_high`, and `n`.

## Must Annotate
- Identical axis limits and scale across all small multiples
- Direct study label and `n` inside each mini-panel (no multi-colour legend hunting)
- Reference baseline or threshold line repeated across every panel

## Mistakes
- Letting Matplotlib auto-scale each panel differently so slopes cannot be compared
- Putting 8 overlapping lines in one panel instead of faceting
- Dropping study citations and year labels from panel titles

## Evidence
- [E S4] Shared scales across small multiples enable accurate visual comparison
- [R J1] Remove interior gridlines and redundant legends
- [T] Highlight the focal gap or benchmark failure with `/spotlight`
