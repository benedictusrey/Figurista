# Benchmark With Seeds (Results)

## When
Reporting machine learning, simulation, or optimization accuracy/latency across competing methods evaluated over multiple random seeds or folds.

## Not When
Do not report single-seed runs as deterministic superiority or hide variance across runs.

## Data Shape
Tidy run table (`method`, `seed`, `dataset_or_task`, `score`, `runtime_s`).

## Must Annotate
- Mean/median summary mark plus all individual seed dots and dispersion (SD or 95% bootstrap CI)
- Exact number of seeds (`s`) and tasks/folds (`k`) evaluated
- Horizontal or vertical baseline reference (naive/human/oracle) and direction ("Higher is better")

## Mistakes
- Comparing methods with bar charts starting at 80% accuracy so 1% gaps look huge
- Averaging across datasets without showing per-task or per-seed spread
- Omitting compute budget or failure/timeout runs from the denominator

## Evidence
- [E S1] Task-level and run-level transparency prevents misleading aggregate claims
- [E S4] Cleveland dot-plot with raw seeds yields rapid ordered ranking
- [T F6 F10] Sort methods by median score and mark the focal method with `/spotlight` or plum ink without rainbow encodings
