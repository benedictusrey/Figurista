# Gold Corpus Findings (Build Split, n = 144; Tuning Check, n = 48)

> **Provisional status & circularity note:** Coded by automated image + JATS caption heuristics (`coder_id = ai_v1`), where `quality_score` is itself a linear combination of `uncertainty_named`, `n_stated`, `gridlines`, `raw_data_visible`, and palette checks. Promoted flags below (`F3`, `F5`, `F6`, `F10`) are therefore **provisional automated-rubric signals** pending independent human scoring on `corpus/coder2_sheet_48.csv` and Krippendorff's alpha (`>= 0.67`) pruning.

## Pattern Promotion Results (Rule: Good >= 60.0% AND Good - Other >= +15.0 pp)

| ID | Pattern | Good (score 4-5) | Other (score 1-3) | Diff (pp) | Status |
|---|---|---|---|---|---|
| F1 | Show individual raw points alongside summaries | 55.6% (5/9) | 3.0% (4/135) | +52.6 | Rejected |
| F2 | Name uncertainty metric explicitly (SD, SE, 95% CI, IQR) | 11.1% (1/9) | 1.5% (2/135) | +9.6 | Rejected |
| F3 | State exact sample size n in figure or legend | 88.9% (8/9) | 8.9% (12/135) | +80.0 | PROMOTED |
| F4 | Use direct labels (or direct + legend) on panels | 11.1% (1/9) | 8.9% (12/135) | +2.2 | Rejected |
| F5 | Omit heavy/all background gridlines | 88.9% (8/9) | 60.7% (82/135) | +28.1 | PROMOTED |
| F6 | Avoid rainbow and red-green encodings | 100.0% (9/9) | 84.4% (114/135) | +15.6 | PROMOTED |
| F7 | Include a primary hero panel | 11.1% (1/9) | 10.4% (14/135) | +0.7 | Rejected |
| F8 | Align multi-panel edges and baselines (or clean single panel) | 100.0% (9/9) | 100.0% (135/135) | +0.0 | Rejected |
| F9 | Annotate key claim or threshold inside panel | 33.3% (3/9) | 8.9% (12/135) | +24.4 | Rejected |
| F10 | Zero detected integrity problems | 88.9% (8/9) | 63.0% (85/135) | +25.9 | PROMOTED |

## Tuning Split Recipe Coverage (n = 48)

- **Covered by Figurista recipes (same family or evidence-backed upgrade):** 48/48 (100.0%)
- **Held-out split (n = 48):** untouched during pattern extraction and tuning.
