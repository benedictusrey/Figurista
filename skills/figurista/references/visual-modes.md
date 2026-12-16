# Visual Modes & Publication Grammar

Choose the mode that matches the publication venue and communicative goal.

| Mode | Best For | Paper & Ink System | Grid & Frame | Signature Devices |
|---|---|---|---|---|
| **`journal`** *(default for Nature/Science/PNAS/eLife/PLOS)* | Strict peer-reviewed journals | Pure `#FFFFFF` ground; `#181c24` primary ink, `#4a5160` ticks, `#3a414d` spines; `FIVE` palette (`ΔE2000 = 20.62`, `ΔL* = 15.96`) | Minimal L-spines (`0.6 pt`), optional `range_frame`, zero gridlines where forbidden (`nature`) | Shared cross-panel semantic palette, white-haloed rainclouds, `sig_bracket`, `panel_label` physical offset |
| **`editorial`** *(Economist / OWID / Pudding)* | Working papers, preprints, decks, reports, `neutral` high-impact figures | Warm newsprint `#FAF7F2` on `neutral` (or `#FFFFFF` when profile sets white); `EDITORIAL` palette (`#133c55`, `#b83a2d`, `#d99a1e`, `#5c8ead`, `#6e7782`) | Ultra-light dashed Y-gridlines (`#ECEFF3`), `editorial_header` with accent rule, `source_footer` | Declarative claim headline + deck, `regime_band`, `direct_labels`, `inline_top_unit`, dotted Pudding row rails |
| **`spotlight`** *(Distill / Science highlight)* | 1 treatment/country/finding vs many context curves | White ground; single focal ink (`#5c0d43` or custom accent) vs 3 stepped neutral slate context inks (`#7c848e`..`#b2b8c0`) | Clean L-spines, optional ghost baseline curve in faceted panels | Foreground `zorder=10` curve + bold focal tick label (`S9`, `S13`), all comparators visually pushed back |
| **`monochrome`** *(APSR / Print plates)* | Print-strict social science (`apsr`) & grayscale-safe plates | Pure `#FFFFFF` ground; calibrated `GRAYS` (`ΔL* >= 15.9`), varied `linestyle` + marker shapes, high-contrast `#181c24` rules | Hairline category dividers, aligned right-hand numeric estimate columns | Orthogonal hatch (`///`) or marker shape separation, crisp white halos on overlapping points |

## Analytical Intent Routing (FT Visual Vocabulary `S15`)

- **Distribution / Small-n comparison (`n <= 30` or continuous):** `raincloud` (half-KDE + deterministic beeswarm + interval) or stacked ridgelines (`S10`).
- **Change over time / Policy:** Slopegraph (2 time points), multi-series line with `direct_labels` + sparsity/CI encoding (`S14`), or `regime_band` event study.
- **Clinical time-to-event:** Full `0.0–1.0` Kaplan-Meier + 95% CI ribbons + censoring ticks + aligned `Number at risk` table (`S12`).
- **Deviation / Benchmark ranking:** Diverging bar with directional headers (`← Less | Same | More →`) and internal `%` labels, or lollipop track with shaded fail zone and right numeric readout (`S13`).
- **High-dimensional contrast:** Volcano with repelled `callout_label` leaders paired with grouped heatmap + top sample cohort track (`S10`, `S11`).
- **Workflows & Abstracts:** Asymmetric `flow_box` + `flow_arrow` rail paired with live mini data/proof visuals (`S7`, `S12`, `S16`).
