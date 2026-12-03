# Run 3 scripts (final annotation)

Run order. Each script finds its paths from its own location; the only data outside git is `data-annotation-02-12/` (next to this repo), which holds the samples to annotate and the human annotation sheets.

| Step | Script | Does |
|---|---|---|
| 1 | `validate_chunk.py <chunk> <labels>` | Checks one agent's label file: same ids and order, valid codes only |
| 2 | `merge_results.py` | Merges the 50 label files in `results/run3/labels/` into the two samples, validates, writes `results/run3/annotated/` and `results/run3/tables/` |
| 3 | `manual_agreement.py [exclude=<rater>]` | Agreement between the five human annotators and the AI on the 100-review set (reads `data-annotation-02-12/manual/`) |
| 4 | `manual_matrix.py` | Pairwise agreement matrix and per-rater summary |

Requires pandas, openpyxl and matplotlib. Figures are written to `report_material/` next to the repo (report only, not in git).
