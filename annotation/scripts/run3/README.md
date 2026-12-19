# Run 3 scripts (final annotation)

Run order. Each script finds its paths from its own location; the human annotation sheets are in `annotation/data/human_annotation/` (comment column removed), so steps 3, 4 and 5 run from a clean clone. Step 2 (`merge_results.py`) still needs the samples to annotate, which are in `data-annotation-02-12/` next to this repo and not in git; its results are already in `results/run3/annotated/`.

| Step | Script | Does |
|---|---|---|
| 1 | `validate_chunk.py <chunk> <labels>` | Checks one agent's label file: same ids and order, valid codes only |
| 2 | `merge_results.py` | Merges the 50 label files in `results/run3/labels/` into the two samples, validates, writes `results/run3/annotated/` and `results/run3/tables/` |
| 3 | `manual_agreement.py` | Agreement between the five human annotators and the AI on the 100-review set (reads `annotation/data/human_annotation/`) |
| 4 | `manual_matrix.py` | Pairwise agreement matrix and per-rater summary |
| 5 | `make_summary_table.py` | Topic and sentiment table per app and year (Fig. 11 of the report) |

Requires pandas, openpyxl and matplotlib. Figures are written to `report_material/` next to the repo (report only, not in git).
