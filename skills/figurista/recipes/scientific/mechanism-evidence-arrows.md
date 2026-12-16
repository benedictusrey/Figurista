# Mechanism With Evidence Level Per Arrow (Discussion)

## When
Synthesizing a proposed mechanistic model in Discussion by explicitly distinguishing directly tested links from literature and speculative hypotheses.

## Not When
Do not present unconfirmed speculative pathways with the same solid arrow weight as experimentally demonstrated effects.

## Data Shape
Causal edge table (`source_node`, `target_node`, `direction`, `evidence_tier`: `observed_here` | `prior_literature` | `hypothesized`, `figure_ref_or_doi`).

## Must Annotate
- Legend key explicitly mapping arrow style to evidence tier (solid = measured in this study, dashed = prior literature, dotted = hypothesized)
- Cross-references (`Fig. 2b`, citation) beside each supported link
- Open question / next experiment highlighted cleanly

## Mistakes
- Blending observed results and unverified speculation into uniform solid arrows
- Adding decorative 3D icons or AI-generated illustrations
- Leaving arrows unlabeled as activation (`->`) vs inhibition (`-|`)

## Evidence
- [R J13] Nature AI/integrity standards require clear separation of observation and inference
- [R J5] Clean editable vector diagrams only
- [T] Use solid plum arrows for new findings and muted gray dashed arrows for literature links
