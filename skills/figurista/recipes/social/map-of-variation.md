# Map of Variation (Social Introduction)

## When
Showing spatial variation in institutions, voting, income, or demographic outcomes across countries or administrative districts.

## Not When
Do not plot individual villages or respondents if small cell sizes (`n < 10`) allow re-identification; aggregate to larger regions and warn the user.

## Data Shape
Geographic identifier (`iso3` or `region_id`, `n_respondents`), continuous or binned metric, and survey weight note.

## Must Annotate
- Equal-area or distortion-noted projection, scale/source, and explicit bin thresholds
- Aggregated geographic unit (country/state/municipality) and privacy check confirming no person/place can be identified
- Exact treatment of missing territories (hatched or neutral light gray, distinct from zero)

## Mistakes
- Plotting GPS coordinates of small villages (`n < 10` interviews) instead of aggregating to district level
- Encoding raw counts instead of population rates on uneven administrative areas
- Using rainbow colour ramps that fail in grayscale print

## Evidence
- [E S5] Sequential single-hue ramps remain monotonic in grayscale
- [R J11] Cambridge artwork rules require clear tint separation and grayscale legibility
- [T] Warn and offer regional aggregation whenever site `n` risks respondent identification
