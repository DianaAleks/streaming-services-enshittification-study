"""Merge the AI labels for the 10+ word sample, validate them and summarise.

Reads  <DATA_DIR>/sample_to_automatically_annotate/<app>_sample_to_annotate.csv and results/run3/labels/<app>_<NN>.csv
Writes results/run3/annotated/<app>_run3_annotated.csv   (original columns + annotation)
       tables/summary_by_app.csv, tables/summary_by_app_and_year.csv
       tables/chunk_check.csv                        (label mix per chunk, to spot annotators that drifted)
Run from anywhere: python merge_results.py
"""
import glob
import re
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[3]
RESULTS = REPO / "annotation" / "results" / "run3"
# Team data that is not in git (samples to annotate, human annotation sheets). Fetched from here:
DATA_DIR = REPO.parent / "data-annotation-02-12"
SAMPLES = DATA_DIR / "sample_to_automatically_annotate"
VALID_CODE = re.compile(r"^[cpa][+0-]$")
TOPICS = {"c": "catalogue", "p": "pricing", "a": "app", "o": "other"}


def is_valid(label):
    if label.strip() == "o":
        return True
    tokens = label.split()
    topics = [token[0] for token in tokens]
    return bool(tokens) and all(VALID_CODE.match(token) for token in tokens) and len(set(topics)) == len(topics)


problems = []
frames = []
chunk_rows = []
for app in ("netflix", "prime"):
    reviews = pd.read_csv(SAMPLES / f"{app}_sample_to_annotate.csv", keep_default_na=False)
    shuffled = reviews.sample(frac=1, random_state=42).reset_index(drop=True)
    label_files = sorted(glob.glob(str(RESULTS / "labels" / f"{app}_*.csv")))
    labels = pd.concat([pd.read_csv(path, dtype=str, keep_default_na=False) for path in label_files])
    if labels.sample_id.duplicated().any():
        problems.append(f"{app}: duplicate ids in labels")
    merged = shuffled.merge(labels.rename(columns={"sample_id": "reviewId"}), on="reviewId", how="left")
    merged["annotation"] = merged["annotation"].fillna("").str.strip()
    missing = (merged.annotation == "").sum()
    invalid = [label for label in merged.annotation if label and not is_valid(label)]
    if missing:
        problems.append(f"{app}: {missing} reviews without label")
    if invalid:
        problems.append(f"{app}: {len(invalid)} invalid labels, e.g. {invalid[:3]}")
    if len(merged) != len(reviews):
        problems.append(f"{app}: {len(merged)} merged rows, expected {len(reviews)}")
    merged["chunk"] = [f"{app}_{index // 200:02d}" for index in range(len(merged))]
    frames.append(merged)

print("PROBLEMS:", problems or "none")
everything = pd.concat(frames, ignore_index=True)

(RESULTS / "annotated").mkdir(parents=True, exist_ok=True)
(RESULTS / "tables").mkdir(parents=True, exist_ok=True)
for app in ("netflix", "prime"):
    part = everything[everything.app == app].drop(columns=["chunk"])
    part.to_csv(RESULTS / "annotated" / f"{app}_run3_annotated.csv", index=False)

rows = []
for review in everything.itertuples():
    for token in review.annotation.split():
        topic = TOPICS[token[0]]
        sentiment = token[1] if len(token) > 1 else ""
        rows.append((review.app, review.year, review.chunk, review.reviewId, topic, sentiment))
codes = pd.DataFrame(rows, columns=["app", "year", "chunk", "reviewId", "topic", "sentiment"])


def summarise(keys):
    total = everything.groupby(keys).size().rename("n_reviews")
    used = codes.groupby(keys + ["topic"]).reviewId.nunique().unstack("topic").fillna(0).div(total, axis=0)
    result = [total, used]
    for sentiment, name in (("-", "negative"), ("0", "neutral"), ("+", "positive")):
        part = codes[codes.sentiment == sentiment].groupby(keys + ["topic"]).reviewId.nunique()
        result.append(part.unstack("topic").fillna(0).div(total, axis=0).add_suffix(f"_{name}"))
    return pd.concat(result, axis=1).fillna(0).round(3)


by_app = summarise(["app"])
by_app_year = summarise(["app", "year"])
by_app.to_csv(RESULTS / "tables" / "summary_by_app.csv")
by_app_year.to_csv(RESULTS / "tables" / "summary_by_app_and_year.csv")
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 30)
print(by_app.to_string())
print(by_app_year.to_string())

chunk_total = everything.groupby("chunk").size().rename("n_reviews")
chunk_mix = codes.groupby(["chunk", "topic"]).reviewId.nunique().unstack("topic").fillna(0).div(chunk_total, axis=0)
chunk_mix.insert(0, "n_reviews", chunk_total)
chunk_mix.round(3).to_csv(RESULTS / "tables" / "chunk_check.csv")

with pd.ExcelWriter(RESULTS / "tables" / "run3_tables.xlsx", engine="openpyxl") as writer:
    by_app.to_excel(writer, sheet_name="summary_by_app")
    by_app_year.to_excel(writer, sheet_name="summary_by_app_and_year")
    chunk_mix.round(3).to_excel(writer, sheet_name="chunk_check")
