# Volcano Plus Heatmap (Results)

## When
Presenting genome-wide differential expression, proteomics, or metabolomics: global significance vs fold-change alongside top hit patterns across samples.

## Not When
Do not cram unreadable micro-labels onto 200 genes inside one volcano plot.

## Data Shape
Summary table (`feature_id`, `log2fc`, `padj`) paired with sample matrix (`feature_id x sample_id`, `zscore`, `group`).

## Must Annotate
- Dashed significance cutoffs (`padj`, `|log2FC|`) and count of up/down hits in corners
- At most 8–12 named top/focal features directly labeled with non-overlapping leaders
- Diverging colourbar centered at zero (`z = 0`) with explicit metric units and sample group bar

## Mistakes
- Using red-green heatmap or volcano palettes (fails colour-blindness and Science rules)
- Plotting raw `P` values without stating multiple-testing correction (FDR / Benjamini-Hochberg)
- Omitting total tested features (`N`) and sample `n` per group

## Evidence
- [R J5] Science forbids red-with-green palettes
- [E S5] Perceptually uniform diverging colormaps preserve symmetry around zero
- [T] Pair Panel a (volcano overview) with Panel b (clustered top hits heatmap)
