# Data & Statistical Integrity Rules

1. **Data precedes styling.** Read columns, sample sizes (`n`), missingness, and unit of observation before choosing a chart.
2. **Unsupported claims.** If the data contradicts or fails to support the user's stated claim, stop and report what the data actually shows rather than forcing the headline.
3. **Never hide or distort.**
   - Show individual raw data points when group sizes are small or distributions matter (`[E, S2]`).
   - Report missing values and keep time-series gaps broken (never interpolate across missing intervals silently).
   - Bar charts start at zero (`[T]`). Point/interval and line plots may use a non-zero baseline when clearly labeled.
   - Always name the error bar (SD, SE, 95% CI, IQR) and exact `n` per group (`[R, J4]`).
4. **Unit of `n` ambiguity.** When repeated rows exist per subject/cluster without clarification, ask one question before plotting whether `n` is subjects or observations.
5. **More than five groups.** Figurista never invents a sixth colour in categorical palettes (`TooManySeries`). Split into small multiples, use direct labels, or highlight one focal series (`/spotlight`).
6. **Privacy before plotting.** Warn before plotting columns resembling names, street addresses, exact GPS coordinates with small cell counts (`n < 10`), or identifiable qualitative quotes.
7. **Simulated data.** Any figure drawn from synthetic or simulated data must visibly include the word `"Simulated"` inside the figure itself.
