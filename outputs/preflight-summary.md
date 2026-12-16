# Figurista Preflight & Verification Summary

## G1 Showcase Technical Preflight (12/12 PASS)

| # | Showcase | Command | Target Deliverable | Journal Profile | Width | Result |
|---|---|---|---|---|---|---|
| 01 | `showcase/01-penguins/` | `/scientific-resultsdata /nature-style /colorful` | `after.pdf` | `nature` | `double` | **PASS** |
| 02 | `showcase/02-temperature/` | `/scientific-viz /science-style /fierce` | `after.pdf` | `science` | `double` | **PASS** |
| 03 | `showcase/03-survival/` | `/scientific-resultsdata /elsevier-style /spotlight` | `after.pdf` | `elsevier` | `double` | **PASS** |
| 04 | `showcase/04-rnaseq/` | `/scientific-resultsdata /pnas-style` | `after.pdf` | `pnas` | `double` | **PASS** |
| 05 | `showcase/05-benchmark/` | `/scientific-resultsdata /monochrome` | `after.pdf` | `neutral` | `single` | **PASS** |
| 06 | `showcase/06-microscopy/` | `/scientific-viz /plos-style` | `after.tiff` | `plos` | `double` | **PASS** |
| 07 | `showcase/07-coefficients/` | `/social-resultsdata /apsr-style /monochrome` | `after.pdf` (+ alt text) | `apsr` | `single` | **PASS** |
| 08 | `showcase/08-event-study/` | `/social-resultsdata /spotlight` | `after.pdf` ("Simulated" stamped) | `neutral` | `single` | **PASS** |
| 09 | `showcase/09-likert/` | `/social-resultsdata /colorful` | `after.pdf` | `neutral` | `double` | **PASS** |
| 10 | `showcase/10-map-trend/` | `/social-introduction /fierce` | `after.pdf` | `neutral` | `double` | **PASS** |
| 11 | `showcase/11-prisma/` | `/social-method /plos-style` | `after.tiff` | `plos` | `double` | **PASS** |
| 12 | `showcase/12-graphical-abstract/` | `/graphical-abstract /elsevier-style` | `after.pdf` + `after.png` (`>= 1328x531 px`) | `elsevier` | `double` | **PASS** |

## Behavior Checks (`outputs/behavior-checks/`)
- `task8_small_n_missing.{pdf,png}`: raw points visible (`n=4, 4, 23`), missingness (`6`) reported, Nature preflight **PASS**.
- `task8_timeseries_gap.{pdf,png}`: NaN time-series gap broken visually, Nature preflight **PASS**.
- `task9_coefficients.{pdf,png}`: sorted OLS estimates, zero reference line, 95% CI, APSR grayscale preflight **PASS**.
- `task9_likert_dk.{pdf,png}`: 12% `"Don't know"` bar displayed separately alongside Likert stack, Neutral preflight **PASS**.
- `task9_privacy_check.txt`: explicit privacy refusal & district aggregation offer for `n < 10` village coordinates.
- `task10_pie_rescued.{pdf,png}`: 3D rainbow pie rescued with untouched original data table, Nature preflight **PASS**.
- `task10_apsr_pack/`: APSR submission bundle (`Fig1.pdf`, `Fig1.eps`, `Fig1.tiff`, `Fig1.alt-text.md`, `Fig1.passport.md`) passing `colour.grayscale`.
- `task10_graphical_abstract.{pdf,png}`: Elsevier vector graphical abstract (`2252 x 924 px >= 1328 x 531 px`).
