# Annotation scripts

| Folder | Content |
|---|---|
| `gemini_prototype/` | The first annotation test with Gemini and few-shot examples (`automatic_annotation.ipynb`) |
| `run1/` | Run 1: `collect_reviews.py` (scrape Google Play), `create_samples.py` (stratified samples and 200-review chunks), `merge_annotations.py` (merge, validate, summarise) |
| `run2/` | Run 2: `merge_word_length_results.py` (word-length cuts: merge, validate, summarise, compare with run 1) |
| `run3/` | Run 3, final: validation, merge and human agreement scripts. See its README for the run order |

The scripts of runs 1 and 2 read from `content_libraries/` and the `word_lenght/` folder, which are not in git.
