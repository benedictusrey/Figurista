# Figurista Craft Floor (Anti-Slop + Publication Non-Negotiables)

A compliant figure is not finished until it looks art-directed. These rules bind every figure produced by Figurista.

## 1. Hard Floor (Zero Waivers)

- **Zero collisions or clips:** Run `check_figure(fig, profile)` before closing the figure. Any text overlap, tick crash (`M9M10M11`), wall-piercing arrow, or canvas clip is a hard fail.
- **Zero raw ASCII/code leaks:** Always run labels through `craft.typo(...)` or emit true Unicode / mathtext: `µm`, `µm²`, `$-\mathrm{log}_{10}$`, `$\mathrm{log}_{10}$`, `→`, `×`, ASCII `'` (Arial lacks Unicode `₁₀`, `⁻`, and `′` — use Matplotlib mathtext for log subscripts), and true Unicode minus `−` on axes/annotations. Strip `Probe_` or `df_` prefixes from published axis labels.
- **Exact journal dimensions & fonts:** Never pass `bbox_inches="tight"`. Use `figurista.style.figure(...)` and `figurista.export.export(...)`. Type 3 fonts and rasterized text in vector files fail immediately.
- **Honest encodings:** Bars start at zero (`[T]`). Survival curves start at `0.0` unless showing an explicitly marked axis break `[E, S12]`. Never invent noise or fake replicates. Label synthetic data `"Simulated"` inside the figure.
- **Journal overrides beat visual style:** If a journal forbids gridlines or colored text (`nature`), disable gridlines and use dark `#181c24` direct labels paired with small color swatch dots (`colored_text=False`).

## 2. Reflex Bans (Reject the "Default Matplotlib / AI" Look)

1. **No dynamite bars for small/continuous groups (`n <= 30`):** Replace bar+SE with `craft.raincloud` (half-KDE + deterministic beeswarm + white-haloed interval + mean/median diamond).
2. **No uniform random confetti scatter:** Use deterministic density-sorted beeswarms (`craft.raincloud`) and consistent white or darkened marker strokes (`0.4 pt`) across *every* group—never outline half the groups in black and leave others borderless.
3. **No detached legend boxes when space permits direct labels:** Use `craft.direct_labels` (OWID 3-segment elbow push-apart) or inline title/row swatches (`S14`, `S16`).
4. **No duplicate shared axes or empty >15% gutters:** Share Y or X axes (`sharey=True` / `sharex=True`), drop repeated tick labels on interior panels, and reserve whitespace intentionally.
5. **No "everything loud at once":** Keep 80% of marks muted (`#7c848e` or `alpha=0.22`), highlight the focal series/bar/region, and bold only focal tick labels (`S9`, `S13`).
6. **No ungrouped heatmaps or silent clinical plots:** Cluster or sort heatmap rows/columns by biological/policy block with a top cohort color track (`S10`); clinical KM curves include 95% CI bands, censoring ticks, log-rank *P*, and an aligned `Number at risk` table (`S12`).
7. **No wall-piercing or bloated diagram boxes:** Always build flowcharts and graphical abstracts with `craft.flow_box` + `craft.flow_arrow` (`pad=0.0`, `shrinkA=0, shrinkB=0`), left phase rails, asymmetric box weights, and live visual proof strips (`S12`, `S16`).
8. **No empty "Missing = 0%" side panels:** If missingness is `0%`, drop the empty axes and record `"Missing / Don't know: 0%"` cleanly in the footer.
