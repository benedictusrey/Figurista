# Data Pipeline (Method)

## When
Documenting multi-stage preprocessing, QC filtering, normalization, train/val/test splits, or bioinformatics workflows.

## Not When
Do not use for simple two-step analyses adequately explained in two sentences of Methods text.

## Data Shape
Ordered pipeline steps (`step_name`, `input_count`, `output_count`, `filter_rule`, `tool_or_param`).

## Must Annotate
- Input and surviving count (`n` samples, cells, reads, or records) after every filter
- Explicit train/validation/held-out split boundary showing zero leakage
- Key threshold criteria and software/algorithm names at decision gates

## Mistakes
- Hiding sample attrition inside generic arrows without counts
- Failing to mark where normalization or feature selection occurs relative to test split
- Cramming full code syntax into diagram boxes

## Evidence
- [E S1] Data choice and preprocessing clarity drive downstream analytical validity
- [R J12] Reproducible workflow provenance required under publisher AI/methods policies
- [T] Encode data reduction visually with count labels at every arrow
