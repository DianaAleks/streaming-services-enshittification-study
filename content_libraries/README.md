# content_libraries

Empty on purpose. The data is not in git (size and licensing); the analysis scripts and notebooks expect it here. To reproduce the work, fetch the data as described in the report and place it as below.

| Path | What | How it was obtained | Used by |
|---|---|---|---|
| `reviews/<service>_reviews.csv` | Scraped Google Play reviews (Netflix, Prime Video) | `annotation/scripts/run1/collect_reviews.py` | `annotation/scripts/run1/create_samples.py` |
| `annotation_samples/` | Run 1 stratified samples, chunks and merged labels | `create_samples.py`, `merge_annotations.py` (output) | `annotation/scripts/run1/`, `annotation/scripts/run2/` |
| `netflix_2022/`, `netflix_2023/`, `amazon_2022/`, `amazon_2023/` | Catalogue snapshots (titles, credits) | See the report, data collection | `notebooks/` |
| `title_diff_2022_2023.csv`, `titles.csv`, `credits.csv` | Derived and combined catalogue tables | Built from the snapshots by the notebooks | `notebooks/` |
| `Current catalog of streaming services/` | Current catalogue download | See the report | `notebooks/` |
| `prices/`, `title.basics.tsv.gz` | Price tables and IMDb basics | See the report | `notebooks/price_analysis/`, `notebooks/imdb_analysis.ipynb` |

Everything in this folder except this file is gitignored.
