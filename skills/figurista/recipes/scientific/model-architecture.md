# Model Architecture (Method)

## When
Explaining neural network blocks, mechanistic ODE compartments, or multi-modal fusion models where tensor shapes or interactions matter.

## Not When
Do not draw standard off-the-shelf architectures (e.g. vanilla ResNet/MLP) without novel modifications.

## Data Shape
Module graph (`block_id`, `operation`, `input_shape`, `output_shape`, `loss_or_constraint`).

## Must Annotate
- Input/output tensor dimensions or compartment state variables
- Novel vs frozen/standard blocks distinguished visually (solid fill vs outline)
- Directional data flow (left-to-right or top-to-bottom) and training objectives

## Mistakes
- Using inconsistent box sizes unrelated to hierarchy or module role
- Drawing crossing skip-connection arrows through text labels
- Leaving activation shapes or loss terms unlabelled

## Evidence
- [R J5] Vector primitives only; no AI-generated architecture art
- [E S4] Consistent left-to-right reading flow reduces cognitive load
- [T] Highlight only the novel architectural contribution with the focal accent colour
