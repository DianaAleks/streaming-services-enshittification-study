# Annotation scripts

| Folder | Content |
|---|---|
| `gemini_prototype/` | The first annotation test with Gemini and few-shot examples (`automatic_annotation.ipynb`) |
| `run1/` | Run 1: `collect_reviews.py` (scrape Google Play), `create_samples.py` (stratified samples and 200-review chunks), `merge_annotations.py` (merge, validate, summarise) |
| `run2/` | Run 2: `merge_word_length_results.py` (word-length cuts: merge, validate, summarise, compare with run 1) |
| `run3/` | Run 3, final: validation, merge and human agreement scripts. See its README for the run order |

The scripts of runs 1 and 2 read from `content_libraries/` (in the repo root; empty, see its README for what goes where and how it was fetched) and from the team's `word_lenght/` folder (run 2 input). Neither contains data in git; insert your own data to re-run.
