# Figurista Gold Corpus Codebook (v1.0)

## Selection Protocol (Pre-registered Rule)
- **Permitted sources:** OpenAlex OA metadata (`is_oa:true`, `license:cc-by`), NCBI E-utilities `efetch.fcgi` (`db=pmc`, permitted under `[S6]`), and publisher open-access figure CDNs (PLOS, eLife, Springer Nature Open). Zero bulk scraping outside permitted APIs.
- **Years:** `2022` to `2026`.
- **Target journals:** *PLOS ONE*, *PLOS Biology*, *PLOS Medicine*, *PLOS Computational Biology*, *eLife*, *Nature Communications*, *Science Advances*, *Nature Human Behaviour*, *Humanities and Social Sciences Communications*, *Royal Society Open Science*.
- **Sampling order:** Deterministic shuffle using fixed RNG seed `20261216` over returned OpenAlex OA results per field, taking at most **2 figures per DOI**, until **24 figures per field** across all **10 fields** (`240` figures total: 6 scientific + 4 social).
- **Licences:** Every included image stored in `inputs/corpus-figures/` must carry an explicit `CC BY` or `CC0` licence verified from OpenAlex / NCBI E-utilities JATS XML metadata and attributed in `inputs/corpus-figures/ATTRIBUTION.csv`.
- **Splits (grouped strictly by DOI):** `build = 144`, `tune = 48`, `heldout = 48` (no DOI appears in two splits). Held-out figures stay uncoded in `annotations.csv` during recipe development.

## The 18 Coded Items (+ Quality Score 1–5)

| # | Column | Allowed Values | Example |
|---|---|---|---|
| 1 | `field` | One of the 10 corpus fields | `ecology_climate` |
| 2 | `paper_section` | `intro`, `method`, `results`, `discussion`, `unknown` | `results` |
| 3 | `question_type` | `comparison`, `trend`, `relationship`, `distribution`, `workflow`, `spatial`, `composition` | `comparison` |
| 4 | `chart_form` | `points_interval`, `line`, `bar`, `heatmap_matrix`, `scatter`, `flow_diagram`, `map`, `image_panel`, `multi_form` | `points_interval` |
| 5 | `num_panels` | Integer >= 1 | `4` |
| 6 | `width_class` | `single`, `onehalf`, `double`, `full_page` | `double` |
| 7 | `hero_panel` | `yes`, `no` | `yes` |
| 8 | `num_colours` | Integer >= 1 (1 = monochrome) | `3` |
| 9 | `palette_type` | `categorical`, `sequential`, `diverging`, `monochrome`, `rainbow`, `mixed` | `categorical` |
| 10 | `raw_data_visible` | `yes`, `no`, `na` | `yes` |
| 11 | `uncertainty_named` | `yes`, `no`, `na` | `yes` |
| 12 | `n_stated` | `yes`, `no`, `na` | `yes` |
| 13 | `label_mode` | `direct`, `legend`, `both`, `none` | `direct` |
| 14 | `gridlines` | `none`, `subtle`, `heavy` | `none` |
| 15 | `smallest_text` | `readable`, `cramped`, `unknown` | `readable` |
| 16 | `alignment` | `aligned`, `unaligned`, `single_panel` | `aligned` |
| 17 | `claim_annotated` | `yes`, `no` | `yes` |
| 18 | `integrity_problem` | `none`, `missing_n`, `unnamed_error`, `bar_small_n`, `rainbow_palette`, `red_green` | `none` |
| 19 | `quality_score` | Integer `1`..`5` (1 = poor, 4–5 = strong) | `4` |
