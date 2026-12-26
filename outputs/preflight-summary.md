# Figurista Preflight & Verification Summary

## G1 Showcase Technical + Visual Preflight (12/12 PASS)

Every showcase figure passes journal format, dimensions, vector fonts, stroke weights, Machado (2009) CVD/grayscale checks, `figure.text_min`/`max`/`forbids`, `layout.collision`, `layout.geometry`, `layout.label_bloat`, `layout.gutter_balance`, `layout.axis_integrity`, `layout.occlusion`, `layout.box_pad`, `layout.engine`, `layout.detached_ticks`, `layout.alignment`, `layout.dead_space`, `text.ascii_leak`, and `glyph.missing` with **0 FAIL / 0 WARN** across all 12 `report.txt` logs (`124` passing `pytest` tests; `12/12` `ship` at `9.99/10` offline 8-axis critic mean vs `6.98/10` broken suite; `5/5` upgraded flagship PNGs + hero scoring `9.6–9.7/10`, `9.62/10` mean under fresh High-IF visual review; `85.1%` mean revision token reduction via `figurista diagnose`).

| # | Showcase | Command | Target Deliverable | Journal Profile | Width | Result |
|---|---|---|---|---|---|---|
| 01 | `showcase/01-penguins/` | `/figurista nature journal double penguins.csv` | `after.pdf` | `nature` | `double` | **PASS** |
| 02 | `showcase/02-temperature/` | `/figurista science journal double GLB+NH+SH.csv` | `after.pdf` | `science` | `double` | **PASS** |
| 03 | `showcase/03-survival/` | `/figurista elsevier spotlight double colon.csv` | `after.pdf` | `elsevier` | `double` | **PASS** |
| 04 | `showcase/04-rnaseq/` | `/figurista pnas journal double nci60_de.csv` | `after.pdf` | `pnas` | `double` | **PASS** |
| 05 | `showcase/05-benchmark/` | `/figurista neutral editorial double palette_benchmark.csv` | `after.pdf` | `neutral` | `double` | **PASS** |
| 06 | `showcase/06-microscopy/` | `/figurista plos journal double cell_qpi.npy` | `after.tiff` | `plos` | `double` | **PASS** |
| 07 | `showcase/07-coefficients/` | `/figurista apsr monochrome double gapminder.csv` | `after.pdf` (+ alt text) | `apsr` | `double` | **PASS** |
| 08 | `showcase/08-event-study/` | `/figurista neutral editorial spotlight double event_study.csv` | `after.pdf` ("Simulated" stamped) | `neutral` | `double` | **PASS** |
| 09 | `showcase/09-likert/` | `/figurista neutral editorial double wvs_survey.csv` | `after.pdf` | `neutral` | `double` | **PASS** |
| 10 | `showcase/10-map-trend/` | `/figurista neutral editorial double gapminder.csv` | `after.pdf` | `neutral` | `double` | **PASS** |
| 11 | `showcase/11-prisma/` | `/figurista plos abstract double prisma_counts.csv` | `after.tiff` | `plos` | `double` | **PASS** |
| 12 | `showcase/12-graphical-abstract/` | `/figurista elsevier abstract graphical_abstract penguins.csv` | `after.pdf` (`double`) + `after.jpg` (`graphical_abstract`, `3740x1496 px >= 1328x531 px`, `500 DPI`) | `elsevier` | `double + GA` | **PASS** |
