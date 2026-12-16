# PRISMA 2020 Flow (Social Method)

## When
Reporting identification, screening, eligibility, and inclusion counts in a systematic review or meta-analysis.

## Not When
Do not use for randomized controlled trial participant flow (use CONSORT 2025 flow).

## Data Shape
PRISMA 2020 counts: `records_identified` (databases vs registers), `duplicates_removed`, `screened`, `excluded_screening`, `sought_retrieval`, `not_retrieved`, `assessed_eligibility`, `excluded_reasons` (dict), `included_studies`.

## Must Annotate
- Exact `n` at every stage and arithmetic balance across all vertical and right-hand exclusion branches
- Full breakdown of exclusion reasons at full-text eligibility
- Explicit note stating database search cutoff date and deduplication rule

## Mistakes
- Numbers in exclusion boxes failing to sum to `screened - sought` or `assessed - included`
- Collapsing records (reports) and unique studies without labeling which unit `n` counts
- Tiny compressed labels inside narrow portrait boxes

## Evidence
- [E S7] PRISMA 2020 standard specifies mandatory flow boxes and exclusion tracking
- [R J9] PLOS ONE requires crisp high-resolution vector/TIFF typography without clipping
- [T] Align main funnel vertically on the left and right-hand exclusion boxes on a strict grid
