# Run 3 results (final annotation)

10,000 reviews (5,000 per app, 10+ words) annotated by Claude Sonnet with the team codebook (`annotation/codebooks/run3_codebook.pdf`), plus a 100-review human validation set. The annotations are the model's output as produced; no labels were changed afterwards.

| Path | Content |
|---|---|
| `annotated/{netflix,prime}_run3_annotated.csv` | Reviews with their original columns plus `annotation` |
| `labels/` | The 50 raw label files from the annotating agents (`sample_id,annotation`, 200 reviews each) |
| `tables/` | Topic and sentiment shares per app and per app and year, and each chunk's topic mix (`chunk_check.csv`, to spot agents that drifted). `run3_tables.xlsx` has one sheet per table |
| `manual_validation/` | Agreement of the five human annotators and the AI on 100 reviews (pairwise, matrix, per topic, majority, label clean-up log), the human annotations side by side (`labels_by_rater.csv`) and the AI's blind annotations |
| `manual_validation_without_dvh/` | The same agreement tables without one annotator |

Annotation format: topic `c` catalogue, `p` pricing, `a` app, `o` other; sentiment `+`, `0`, `-`; e.g. `p0 c+`. `o` stands alone without sentiment.

Known issues in the codebook are listed in `annotation/codebooks/README.md`.
