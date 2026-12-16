# Experiment Timeline (Method)

## When
Illustrating experimental schedules, dosing intervals, washout windows, imaging timepoints, or longitudinal cohorts.

## Not When
Do not use for branching participant exclusions (use CONSORT 2025 flow).

## Data Shape
Event table: `track_or_arm`, `start_time`, `end_time`, `time_unit`, `event_label`, `sample_n`.

## Must Annotate
- Proportional time axis with explicit units (hours, days, weeks) unless broken intentionally
- Exact timing of interventions, measurements, and endpoint collection
- Sample size (`n`) per arm at start and finish

## Mistakes
- Drawing equal spacing between unequal intervals (e.g. day 1, day 7, day 90) without a break mark
- Leaving treatment durations ambiguous between point events and intervals
- Relying on colour alone to distinguish arms instead of horizontal tracks + direct labels

## Evidence
- [R J4] Require reporting of n and experimental design details
- [E S4] Proportional horizontal timelines preserve temporal magnitude
- [T] Align arms as stacked horizontal tracks sharing one bottom time axis
