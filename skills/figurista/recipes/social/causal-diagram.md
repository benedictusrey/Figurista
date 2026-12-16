# Causal Diagram / DAG (Social Method)

## When
Making explicit identifying assumptions, confounders, mediators, colliders, or instrumental variables before regression estimation.

## Not When
Do not present a post-hoc regression correlation network as a causal DAG.

## Data Shape
Directed acyclic edge list (`from`, `to`, `role`: `treatment` | `outcome` | `confounder` | `collider` | `instrument`, `observed`: bool).

## Must Annotate
- Distinct node styling for observed vs unobserved/latent variables (solid vs dashed border)
- Exposure (`D`) and outcome (`Y`) highlighted cleanly, with backdoor/instrument paths labeled
- Editable vector parts list and journal AI disclosure check

## Mistakes
- Drawing bidirectional arrows or cycles inside a DAG
- Omitting latent/unmeasured confounders with dashed outlines
- Using dense overlapping curved arrows that hide identification paths

## Evidence
- [R J5] Editable clean vector diagrams only
- [E S4] Left-to-right causal ordering clarifies front-door vs backdoor paths
- [T] Highlight treatment-to-outcome path in focal plum and confounders in neutral gray
