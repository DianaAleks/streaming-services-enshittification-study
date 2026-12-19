# content_libraries

Empty on purpose. The data is not in git; the scripts and notebooks expect it here. To reproduce the work, fetch the data as described in the report and place it as below.

"Source" says where the data was fetched or how it was produced.

| Path | Used by | Source |
|---|---|---|
| `reviews/<service>_reviews.csv` | `annotation/scripts/run1/` | Google Play scrape, `collect_reviews.py` |
| `annotation_samples/` | `annotation/scripts/run1/`, `run2/` | Output of `create_samples.py` and `merge_annotations.py` |
| `netflix_2022/`, `amazon_2022/` (`*_titles_2022.csv`, `*_credits_2022.csv`) | `netflix_prime_analysis_2022.ipynb` | Kaggle: [Netflix](https://www.kaggle.com/datasets/victorsoeiro/netflix-tv-shows-and-movies/data), [Prime Video](https://www.kaggle.com/datasets/victorsoeiro/amazon-prime-tv-shows-and-movies) (victorsoeiro) |
| `netflix_2023/`, `amazon_2023/` (`*_titles_2023.csv`, `*_credits_2023.csv`) | `netflix_prime_analysis_2023.ipynb`, `titles_loader.py` | Kaggle: [Netflix](https://www.kaggle.com/datasets/dgoenrique/netflix-movies-and-tv-shows), [Prime Video](https://www.kaggle.com/datasets/dgoenrique/amazon-prime-movies-and-tv-shows/data?select=titles.csv) (dgoenrique) |
| `title_diff_2022_2023.csv` | written by `netflix_prime_analysis_2023.ipynb` (section 8.5) | Derived |
| `netflix2022.csv`, `netflix2023.csv`, `netflix2026.csv`, `prime2022.csv`, `prime2023.csv`, `prime2026.csv` | `notebooks/price_analysis/analysis_content_vs_price.ipynb`, `notebooks/imdb_analysis.ipynb` | 2026 data: [Movie of the Night API](https://www.movieofthenight.com/about/api). How the 2022/2023 files were built from the Kaggle data: not documented |
| `prices/cpi_data.csv`, `prices/streaming_prices.csv` | `inflated_prices.py`, price notebooks | Streaming prices from [cabletv.com](https://www.cabletv.com/news/streaming-service-price-increases). CPI from: [cu.data.0.Current](https://download.bls.gov/pub/time.series/cu/cu.data.0.Current) |
| `prices/inflation_adjusted_price.csv` | `analysis_content_vs_price.ipynb` | Output of `inflated_prices.py` (the script writes `streaming_prices_adjusted.csv`, presumably renamed). Prices converted to today's money with the CPI series |

Everything in this folder except this file is gitignored.