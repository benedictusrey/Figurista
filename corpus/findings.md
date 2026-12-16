# Gold Corpus Findings (Build Split, n = 144; Tuning Check, n = 48)

> **Provisional status & circularity note:** Coded by automated image + JATS caption heuristics (`coder_id = ai_v1`), where `quality_score` is itself a linear combination of `uncertainty_named`, `n_stated`, `gridlines`, `raw_data_visible`, and palette checks. Promoted flags below (`F3`, `F5`, `F6`, `F10`) are therefore **provisional automated-rubric signals** pending independent human scoring on `corpus/coder2_sheet_48.csv` and Krippendorff's alpha (`>= 0.67`) pruning.

## Pattern Promotion Results (Rule: Good >= 60.0% AND Good - Other >= +15.0 pp)

| ID | Pattern | Good (score 4-5) | Other (score 1-3) | Diff (pp) | Status |
|---|---|---|---|---|---|
| F1 | Show individual raw points alongside summaries | 50.0% (6/12) | 4.5% (6/132) | +45.5 | Rejected |
| F2 | Name uncertainty metric explicitly (SD, SE, 95% CI, IQR) | 41.7% (5/12) | 6.8% (9/132) | +34.8 | Rejected |
| F3 | State exact sample size n in figure or legend | 75.0% (9/12) | 8.3% (11/132) | +66.7 | PROMOTED |
| F4 | Use direct labels (or direct + legend) on panels | 8.3% (1/12) | 8.3% (11/132) | +0.0 | Rejected |
| F5 | Omit heavy/all background gridlines | 91.7% (11/12) | 59.8% (79/132) | +31.8 | PROMOTED |
| F6 | Avoid rainbow and red-green encodings | 100.0% (12/12) | 84.1% (111/132) | +15.9 | PROMOTED |
| F7 | Include a primary hero panel | 8.3% (1/12) | 11.4% (15/132) | -3.0 | Rejected |
| F8 | Align multi-panel edges and baselines (or clean single panel) | 100.0% (12/12) | 100.0% (132/132) | +0.0 | Rejected |
| F9 | Annotate key claim or threshold inside panel | 33.3% (4/12) | 8.3% (11/132) | +25.0 | Rejected |
| F10 | Zero detected integrity problems | 100.0% (12/12) | 58.3% (77/132) | +41.7 | PROMOTED |

## Tuning Split Recipe Coverage (n = 48)

- **Covered by Figurista recipes (same family or evidence-backed upgrade):** 48/48 (100.0%)
- **Held-out split (n = 48):** untouched during pattern extraction and tuning.
