# Streaming services and enshittification: Netflix and Amazon Prime Video, 2022–2026

Code, annotations and documentation for our *Data in the Wild* project report (IT University of Copenhagen, KSDWWVD1KU, autumn 2026).

**Question.** Do Netflix and Amazon Prime Video in the US show patterns consistent with enshittification between 2022 and 2026, as reflected in subscription prices, content availability and quality, and customer reviews?

**Authors.** Aron Örn Arnarson, Daniel Vikkelsø Held-Hansen, Diana Borisova, Kamelija Aleksovska, Silvia Sanguinazzi.

The findings are *patterns consistent with* the concept, not proof of it. See the report for the method and its limitations.

## What is here

| Folder / file | Content |
|---|---|
| `notebooks/streaming_analysis/` | Catalogue analysis. `comparison_2022_2023_2026.ipynb` compares the three snapshots (turnover, genres, IMDb quality). `netflix_prime_analysis_{2022,2023,2026}.ipynb` are the per-year analyses |
| `notebooks/price_analysis/` | Subscription prices, inflation adjustment, and content versus price (value for money) |
| `notebooks/imdb_analysis.ipynb` | IMDb ratings and votes |
| `notebooks/titles_loader.py` | Loads the 2022, 2023 and 2026 catalogues into one normalised table |
| `notebooks/notes/comparison_data_issues.md` | **Read before quoting a number.** Every mapping and data caveat of the catalogue comparison |
| `inflated_prices.py` | CPI adjustment of the subscription prices |
| `datasets_reviews/fetch_reviews.ipynb` | Google Play review scraping |
| `datasets_reviews/data_cleaning_{netflix,prime}_reasoning.ipynb` | Review cleaning: language filter, gibberish removal, year filter, length cut |
| `annotations_analysis.ipynb` | Choosing the minimum review length (annotation experiment, run 2) |
| `annotation/` | Codebooks, scripts and results of the three annotation runs (see below) |
| `content_libraries/` | Empty slot for the data, which is not in git. Its README says what goes where |

## Data

The data is **not in git**. `content_libraries/README.md` lists every file, where it comes from and which notebook uses it.

| Data | Source |
|---|---|
| Catalogue 2022, 2023 (US) | Kaggle: [Netflix 2022](https://www.kaggle.com/datasets/victorsoeiro/netflix-tv-shows-and-movies/data), [Prime 2022](https://www.kaggle.com/datasets/victorsoeiro/amazon-prime-tv-shows-and-movies), [Netflix 2023](https://www.kaggle.com/datasets/dgoenrique/netflix-movies-and-tv-shows), [Prime 2023](https://www.kaggle.com/datasets/dgoenrique/amazon-prime-movies-and-tv-shows/data?select=titles.csv) |
| Catalogue 2026 (US) | [Movie of the Night API](https://www.movieofthenight.com/about/api) (needs your own API token; the snapshot is from September 2026) |
| IMDb ratings and votes | [IMDb datasets](https://datasets.imdbws.com) (`Title_ratings.tsv`, `Title_basics.tsv`) |
| Subscription prices | [cabletv.com](https://www.cabletv.com/news/streaming-service-price-increases) |
| Inflation | [BLS CPI-U](https://download.bls.gov/pub/time.series/cu/cu.data.0.Current) |
| Google Play reviews | Scraped with `google-play-scraper` (`datasets_reviews/fetch_reviews.ipynb`), English, US |

The raw reviews are not shared. The annotated 10,000-review sample, including review text, is in `annotation/results/run3/annotated/`.

## Annotation

Reviews were annotated for topic (catalogue, pricing, app functionality, other) and sentiment by Claude, following a codebook. Three runs, each documented in its own folder:

| Run | Purpose | Codebook | Results |
|---|---|---|---|
| 1 | First test, 6,000 reviews | `annotation/codebooks/run1_codebook.md` | `annotation/results/run1/` |
| 2 | Minimum review length experiment, 10,000 reviews | `run2_codebook.md` | `run2/` |
| 3 | **Final**, 10,000 reviews of 10+ words | `run3_codebook.pdf` | `run3/` |

`run3/manual_validation/` has the agreement between five human annotators and the model on 100 reviews (Cohen's κ per topic). Run order and requirements for the scripts: `annotation/scripts/run3/README.md`. Known issues in the final codebook: `annotation/codebooks/README.md`.

## Reproducing the results

1. Install Python 3 and the packages: `pandas`, `numpy`, `matplotlib`, `seaborn`, `scipy`, `openpyxl`, `nltk`, `fast-langdetect`, `google-play-scraper`. The Gemini prototype also needs `python-dotenv` and the Google GenAI SDK. No versions are pinned.
2. Fetch the data into `content_libraries/` as described in its README. Put the IMDb `.tsv` files and `all_titles_2026.csv` in the repo root, where `titles_loader.py` looks for them.
3. Run the notebooks from their own folder (`notebooks/...`), since paths are relative.
4. The annotation results in `annotation/results/run3/` are included. The human agreement analysis (Table 3, Fig. 5, Fig. 11) can be re-run from a clean clone: the human annotation sheets are in `annotation/data/human_annotation/` (comments removed) and the scripts are in `annotation/scripts/run3/` (see its README). Figures are written to a `report_material/` folder next to the repo.

## Where each figure and table in the report comes from

Figure and table numbers are those of the report. Notebook figures are shown inline and not saved to disk, so re-run the cell to regenerate them.

| Report | Produced by |
|---|---|
| Table 1 (catalogue sizes) | `coverage` table from `titles_loader.load_titles()`, shown in `comparison_2022_2023_2026.ipynb` |
| Table 5 (average stars per year) | `ratings_per_year` in `datasets_reviews/data_cleaning_{netflix,prime}_reasoning.ipynb` |
| Fig. 1 (review cleaning, counts) | Step-by-step counts in `datasets_reviews/data_cleaning_{netflix,prime}_reasoning.ipynb`; the flowchart itself is drawn by hand |
| Fig. 2 (annotation flowchart) | Drawn by hand |
| Fig. 3, 4 (minimum review length) | `annotations_analysis.ipynb` ("Choosing the length cut"), from the run 2 results in `annotation/results/run2/` |
| Fig. 5 (agreement matrix) | `annotation/scripts/run3/manual_matrix.py` |
| Table 3 (Cohen's κ per topic) | `annotation/scripts/run3/manual_agreement.py`, output `agreement_summary.csv` |
| Fig. 6 (titles added and removed) | `comparison_2022_2023_2026.ipynb`, churn cells |
| Fig. 7 (genres) | `comparison_2022_2023_2026.ipynb`, genre share cell |
| Fig. 8 and Table 4 (IMDb mean, share rated 7+, removed/kept/added) | `comparison_2022_2023_2026.ipynb`, quality cells |
| Fig. 9 (prices) | `notebooks/price_analysis/analysis_prices_2022_2023_2026.ipynb`, with `inflated_prices.py` |
| Fig. 10 (titles rated 7+ per dollar) | `notebooks/price_analysis/analysis_content_vs_price.ipynb` |
| Fig. 11 (topics and sentiment per app and year) | `annotation/scripts/run3/make_summary_table.py` |

## Known gaps

- `notebooks/streaming_analysis/netflix_prime_analysis_2026.ipynb` and the two `datasets_reviews/data_cleaning_*` notebooks contain **absolute paths from one team member's computer**. Change them before running.
- How `netflix2022.csv`, `prime2022.csv` and the similar files used by the price notebooks were built from the Kaggle data is not documented.
- The Movie of the Night API export and the review scrape are not in git, so the 2026 and review results cannot be reproduced without fetching them again. A new scrape or a new API call will not return the same data.
- Model output is not deterministic. Re-annotating the reviews will give slightly different labels (see the report, section 5.7).
