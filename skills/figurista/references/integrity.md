# Data Integrity & AI Disclosure Rules

1. **Data precedes styling.** Inspect columns, sample sizes (`n`), missingness, and unit of observation before writing plotting code.
2. **Contradictory data:** If data fails to support the claimed effect, stop and report what the data shows instead of forcing a headline.
3. **Zero hidden distortion:**
   - Show raw points (`craft.raincloud` / beeswarm) alongside summaries for small or skewed groups (`[E, S2]`).
   - State exact `n`, center metric, uncertainty metric (`SD`, `SE`, `95% CI`, `IQR`), missing count, and kept time-series gaps (`[R, J4]`).
   - Start bars at zero (`[T]`) and clinical survival curves at `0.0` unless explicitly marked (`[E, S12]`).
   - If repeated observations exist per participant without clarity on unit of `n`, ask one clarifying question first.
4. **Max five categorical colors:** Never invent a 6th hue (`TooManySeries`). Switch to small multiples, direct labels, or `spotlight`.
5. **Privacy & PII gate:** Warn before plotting identifiers, street addresses, small-cell GPS (`n < 10`), or identifiable quotes.
6. **Zero generative AI images & transparent provenance:**
   - All figures are drawn deterministically from real data (`[R, J12, J13]`). Even vector schematics/abstracts must be logged accurately.
   - Always emit `<stem>.passport.md` via `figurista.passport.write_passport` recording SHA-256 data hashes, package versions, and author-gated `[AUTHOR: confirm you checked this figure]` disclosure drafts.
   - Synthetic/simulated figures must visibly include `"Simulated"` inside the figure; conceptual workflows must visibly note `"Illustrative"` when counts are illustrative.
