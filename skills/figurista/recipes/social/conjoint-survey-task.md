# Conjoint or Survey Task (Social Method)

## When
Showing respondents exactly how a forced-choice vignette, conjoint profile pair, or survey experiment prompt appeared.

## Not When
Do not invent fake participant PII or real names inside illustrative vignette mockups.

## Data Shape
Structured attribute-level table (`attribute`, `levels_list`, `randomization_constraint`, `sample_profile_a`, `sample_profile_b`).

## Must Annotate
- Attributes, randomized levels (highlighting the reference category), and choice prompt wording
- Randomization constraints (e.g. restricted combinations) and weighting/clustering design
- Clear `"Illustrative example profile"` label so readers do not mistake it for one respondent's data

## Mistakes
- Showing an illustrative profile with realistic personal names that risk looking like real leaked respondent data
- Omitting which attribute level served as the baseline reference category
- Using tiny low-contrast screenshot crops instead of clean crisp vector typography

## Evidence
- [R J10] APSR requires clear disclosure and crisp print-legible typography
- [E S4] Tabular two-column layout mirrors the actual respondent cognitive task
- [T] Mark randomized attribute values cleanly and note clustering at respondent level
