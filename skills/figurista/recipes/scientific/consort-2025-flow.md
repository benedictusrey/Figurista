# CONSORT 2025 Flow (Method)

## When
Reporting randomized controlled trial participant flow: screening, randomization, allocation, follow-up, and analysis.

## Not When
Do not use for observational systematic reviews (use PRISMA 2020 flow).

## Data Shape
Structured stage counts: `assessed`, `excluded_reasons` (dict), `randomized`, per-arm `allocated`, `received`, `lost_to_followup` (with reasons), `analyzed`.

## Must Annotate
- Exact `n` at every node and exclusion branch
- Arithmetic balance: `assessed - excluded == randomized`, `allocated == received + not_received`
- Reasons for exclusion, withdrawal, and loss to follow-up by arm

## Mistakes
- Counts across branches failing to sum to the parent node
- Merging loss to follow-up across intervention and control arms
- Using tiny unreadable font inside crowded flow boxes

## Evidence
- [E S7] CONSORT 2025 standard defines required trial flow stages and attrition counts
- [R J4] Exact n and exclusions must be transparent for clinical/behavioural trials
- [T] Align main pathway vertically and branch exclusions cleanly to the right
