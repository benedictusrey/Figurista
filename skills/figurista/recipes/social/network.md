# Network (Social Results)

## When
Showing relational structure (co-authorship, trade, roll-call cosponsorship, diffusion ties) where topology or cluster bridges carry the claim.

## Not When
Do not draw a dense hairball network (> 60 nodes) when an adjacency matrix, degree distribution, or summary centrality plot communicates clearly.

## Data Shape
Edge list (`source`, `target`, `weight`, `directed`) plus node attributes (`node_id`, `group`, `anonymized_flag`).

## Must Annotate
- Tie definition, threshold cutoff (if weighted edges are filtered), and node/edge counts (`V`, `E`)
- Privacy/anonymization status if nodes represent individuals or organizations
- Deterministic fixed layout seed (`seed`) and legend for edge weight / node size

## Mistakes
- Plotting an unreadable 500-node spring-layout hairball
- Exposing identifiable individuals in small organizational networks without anonymization
- Encoding node degree in arbitrary unscaled circle areas without a size key

## Evidence
- [E S4] Structured matrices or community-bundled layouts beat random spring hairballs
- [R J11] Distinct shapes/tints remain readable in monochrome
- [T] Keep visible node labels only for key bridge/hub nodes (<= 10 labels)
