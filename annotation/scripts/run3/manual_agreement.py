"""Agreement between five human annotators and the AI on the 100-review validation set (run 3 codebook).

Reads  ../manual/*.xlsx                       (4 annotators x 2 apps with 50 reviews each, plus Aron with all 100)
       manual_ai/labels_manual_100.csv         (AI labels, annotated blind, no ads recode)
Writes manual_validation/*.csv                 (';' separated tables)
       manual_validation/manual_validation_tables.xlsx
       ../../streaming-services-enshittification-study/annotation/figures/fig_agreement_run3.{pdf,png}
Label clean-up (format only, nothing else is changed):
  'o+' -> 'o'            (Other carries no sentiment)
  'a- o' -> 'a-'         (Other only when no other topic)
  'p-c-' -> 'p- c-', 'a+p-' -> 'a+ p-'   (missing space)
  'c', 'a', 'p c' ...    (topic without sentiment) -> sentiment '?'; counts as a topic, never as agreeing on sentiment
"""
import itertools
import math
import re
import sys
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REPO = Path(__file__).resolve().parents[3]
RESULTS = REPO / "annotation" / "results" / "run3"
# Team data that is not in git (samples to annotate, human annotation sheets). Fetched from here:
DATA_DIR = REPO.parent / "data-annotation-02-12"
MANUAL = DATA_DIR / "manual"
OUT = RESULTS / "manual_validation"
FIGURES = REPO.parent / "report_material" / "annotation_figures"  # report only, outside the repo
TOPICS = ["a", "p", "c", "o"]
TOPIC_NAMES = {"a": "App", "p": "Pricing", "c": "Catalogue", "o": "Other"}
CODE = re.compile(r"^[cpa][+0-]$")

ANNOTATORS = {
    "diana": ("netflix_human_annotation_diana", "prime_human_annotation_diana"),
    "dvh": ("netflix_human_annotation_dvh", "prime_human_annotation_dvh"),
    "kam": ("netflix_human_annotation_kam", "prime_human_annotation_kam"),
    "mark": ("netflix_human_annotation_mark", "prime_human_annotation_mark"),
}


def clean_label(raw):
    """Return (clean_label, note). Only format fixes; topic-without-sentiment gets '?'."""
    text = (raw or "").strip()
    note = ""
    spaced = re.sub(r"(?<=[+0\-])(?=[cpa])", " ", text)
    tokens = spaced.split()
    if "o" in tokens and len(tokens) > 1:
        tokens = [token for token in tokens if token != "o"]
        note = "dropped o"
    if tokens and tokens[0].startswith("o") and len(tokens) == 1:
        if tokens[0] != "o":
            note = "o sentiment removed"
        tokens = ["o"]
    fixed = []
    for token in tokens:
        if token == "o":
            fixed.append(token)
        elif CODE.match(token):
            fixed.append(token)
        elif re.match(r"^[cpa]$", token):
            fixed.append(token + "?")
            note = "missing sentiment"
        else:
            raise ValueError(f"cannot clean {raw!r}")
    if spaced != text and not note:
        note = "added space"
    return " ".join(fixed), note


def load_humans():
    raters = {}
    notes = []
    for name, (netflix_file, prime_file) in ANNOTATORS.items():
        frame = pd.concat([pd.read_excel(MANUAL / f"{netflix_file}.xlsx", dtype=str),
                           pd.read_excel(MANUAL / f"{prime_file}.xlsx", dtype=str)])
        raters[name] = frame
    raters["aron"] = pd.read_excel(MANUAL / "Review Annotations - Aron.xlsx", dtype=str)
    labels = {}
    for name, frame in raters.items():
        cleaned = {}
        for _, row in frame.iterrows():
            label, note = clean_label(row["Your label"])
            cleaned[row.reviewId] = label
            if note:
                notes.append((name, row.reviewId, str(row["Your label"]), label, note))
        labels[name] = cleaned
    reference = raters["aron"].set_index("reviewId")
    return labels, reference, pd.DataFrame(notes, columns=["rater", "reviewId", "original", "cleaned", "note"])


def topic_set(label):
    return {token[0] for token in label.split()}


def sentiment_by_topic(label):
    result = {}
    for token in label.split():
        result[token[0]] = token[1] if len(token) > 1 else ""
    return result


def cohen_kappa(flags_one, flags_two):
    count = len(flags_one)
    agree = sum(1 for first, second in zip(flags_one, flags_two) if first == second) / count
    p_one = sum(flags_one) / count
    p_two = sum(flags_two) / count
    expected = p_one * p_two + (1 - p_one) * (1 - p_two)
    if expected == 1:
        return float("nan")
    return (agree - expected) / (1 - expected)


def compare(labels_one, labels_two, ids):
    identical = same_topics = 0
    both_used = sentiment_same = 0
    flags_one = {topic: [] for topic in TOPICS}
    flags_two = {topic: [] for topic in TOPICS}
    for review_id in ids:
        first, second = labels_one[review_id], labels_two[review_id]
        if first == second and "?" not in first:
            identical += 1
        if topic_set(first) == topic_set(second):
            same_topics += 1
        first_sent, second_sent = sentiment_by_topic(first), sentiment_by_topic(second)
        for topic in TOPICS:
            flags_one[topic].append(topic in first_sent)
            flags_two[topic].append(topic in second_sent)
            if topic in first_sent and topic in second_sent and topic != "o":
                if first_sent[topic] in "+0-" and second_sent[topic] in "+0-" and first_sent[topic] and second_sent[topic]:
                    both_used += 1
                    if first_sent[topic] == second_sent[topic]:
                        sentiment_same += 1
    count = len(ids)
    row = {"identical": identical / count, "same_topics": same_topics / count,
           "sentiment_same": sentiment_same / both_used if both_used else float("nan"), "sentiment_n": both_used}
    for topic in TOPICS:
        row[f"kappa_{topic}"] = cohen_kappa(flags_one[topic], flags_two[topic])
    return row


def wilson(successes, total, z=1.96):
    proportion = successes / total
    centre = (proportion + z * z / (2 * total)) / (1 + z * z / total)
    half = z * math.sqrt(proportion * (1 - proportion) / total + z * z / (4 * total * total)) / (1 + z * z / total)
    return centre - half, centre + half


def majority(labels, raters, review_id):
    counts = {}
    for rater in raters:
        counts[labels[rater][review_id]] = counts.get(labels[rater][review_id], 0) + 1
    best_label, best_count = max(counts.items(), key=lambda item: item[1])
    return best_label, best_count


def main(exclude=()):
    labels, reference, notes = load_humans()
    ids = list(reference.index)
    humans = [name for name in labels if name not in exclude]
    out_dir = OUT
    figure_suffix = ""
    if exclude:
        out_dir = RESULTS / ("manual_validation_without_" + "_".join(exclude))
        figure_suffix = "_without_" + "_".join(exclude)
    ai_path = RESULTS / "manual_validation" / "ai_labels_manual_100.csv"
    has_ai = ai_path.exists()
    if has_ai:
        ai_frame = pd.read_csv(ai_path, dtype=str, keep_default_na=False)
        labels["ai"] = dict(zip(ai_frame.sample_id, ai_frame.annotation))

    out_dir.mkdir(parents=True, exist_ok=True)
    notes.to_csv(out_dir / "label_cleanup_log.csv", sep=";", index=False, encoding="utf-8-sig")

    rows = []
    for first, second in itertools.combinations(humans, 2):
        row = compare(labels[first], labels[second], ids)
        rows.append({"pair": f"{first}-{second}", "type": "human-human", **row})
    if has_ai:
        for human in humans:
            row = compare(labels["ai"], labels[human], ids)
            rows.append({"pair": f"ai-{human}", "type": "ai-human", **row})
    pairs = pd.DataFrame(rows)
    pair_counts = pairs.type.value_counts().to_dict()
    pairs.round(3).to_csv(out_dir / "pairwise_agreement.csv", sep=";", index=False, encoding="utf-8-sig")

    summary = pairs.groupby("type")[["identical", "same_topics", "sentiment_same"] + [f"kappa_{t}" for t in TOPICS]].mean().round(3)
    summary.to_csv(out_dir / "agreement_summary.csv", sep=";", encoding="utf-8-sig")

    # majority of the five humans (needs at least 3 of 5 on the same label)
    consensus_rows = []
    for review_id in ids:
        label, count = majority(labels, humans, review_id)
        consensus_rows.append((review_id, label, count))
    consensus = pd.DataFrame(consensus_rows, columns=["reviewId", "majority_label", "raters_agreeing"])
    with_majority = consensus[consensus.raters_agreeing >= 3]
    print("reviews with a >=3-of-5 human majority:", len(with_majority))
    extra = {"reviews_with_3_of_5_majority": len(with_majority)}
    if has_ai:
        majority_labels = dict(zip(with_majority.reviewId, with_majority.majority_label))
        hits = sum(1 for review_id, label in majority_labels.items() if labels["ai"][review_id] == label)
        topic_hits = sum(1 for review_id, label in majority_labels.items() if topic_set(labels["ai"][review_id]) == topic_set(label))
        low, high = wilson(hits, len(majority_labels))
        extra.update({"ai_identical_to_majority": hits / len(majority_labels), "ai_same_topics_as_majority": topic_hits / len(majority_labels),
                      "ai_identical_ci_low": low, "ai_identical_ci_high": high})
    pd.Series(extra).round(3).to_csv(out_dir / "majority_comparison.csv", sep=";", header=["value"], encoding="utf-8-sig")

    # review level table for disagreement reading
    table = reference[["Service", "Year", "Stars", "Words", "Review text"]].copy()
    for rater in labels:
        table[rater] = [labels[rater][review_id] for review_id in ids]
    table["human_majority"] = [majority(labels, humans, review_id)[0] for review_id in ids]
    table["raters_agreeing"] = [majority(labels, humans, review_id)[1] for review_id in ids]
    table.to_csv(out_dir / "labels_by_rater.csv", sep=";", encoding="utf-8-sig")

    # topic usage per rater
    usage = {}
    for rater, mapping in labels.items():
        usage[rater] = {TOPIC_NAMES[t]: sum(1 for label in mapping.values() if t in topic_set(label)) for t in TOPICS}
    usage = pd.DataFrame(usage).T
    usage.to_csv(out_dir / "topic_use_by_rater.csv", sep=";", encoding="utf-8-sig")

    with pd.ExcelWriter(out_dir / "manual_validation_tables.xlsx", engine="openpyxl") as writer:
        pairs.round(3).to_excel(writer, sheet_name="pairwise", index=False)
        summary.to_excel(writer, sheet_name="summary")
        pd.read_csv(out_dir / "majority_comparison.csv", sep=";", encoding="utf-8-sig").to_excel(writer, sheet_name="majority", index=False)
        usage.to_excel(writer, sheet_name="topic_use")
        table.to_excel(writer, sheet_name="labels_by_rater")
        notes.to_excel(writer, sheet_name="label_cleanup", index=False)

    pd.set_option("display.width", 220)
    pd.set_option("display.max_columns", 30)
    print(pairs.round(2).to_string())
    print(summary.to_string())
    print(pd.Series(extra).round(3).to_string())
    print(usage.to_string())
    print(notes.groupby(["rater", "note"]).size().to_string())

    if has_ai:
        make_figure(summary, figure_suffix, pair_counts)


def make_figure(summary, suffix, pair_counts):
    grey, blue = "#8c8c8c", "#0072B2"
    width = 0.36
    fig, (left, middle, right) = plt.subplots(1, 3, figsize=(12.5, 4.6), gridspec_kw={"width_ratios": [1.1, 1.6, 0.8]})

    def draw(ax, positions, key_for, fmt):
        for offset, kind, colour, name in ((-width / 2, "human-human", grey, "Human vs human"), (width / 2, "ai-human", blue, "AI vs human")):
            for index, position in enumerate(positions):
                value = summary.loc[kind, key_for(index)]
                ax.bar(position + offset, value, width, color=colour, label=name if index == 0 else None)
                ax.text(position + offset, value + 0.012, fmt(value), ha="center", fontsize=8)

    draw(left, [0, 1], lambda index: ["identical", "same_topics"][index], lambda value: f"{value:.0%}")
    left.set_xticks([0, 1], ["Exact match\n(topics and sentiments\nboth identical)", "Topic match\n(same topics,\nsentiment ignored)"], fontsize=8)
    left.set_ylim(0, 1)
    left.set_yticks([0, .2, .4, .6, .8, 1], ["0%", "20%", "40%", "60%", "80%", "100%"])
    left.set_ylabel("Share of the 100 reviews")
    left.set_title("(a) How often do two raters\ngive the same annotation?", fontsize=9)
    left.legend(frameon=False, fontsize=8, loc="upper right")

    draw(middle, range(len(TOPICS)), lambda index: f"kappa_{TOPICS[index]}", lambda value: f"{value:.2f}")
    middle.set_xticks(range(len(TOPICS)), [TOPIC_NAMES[topic] for topic in TOPICS], fontsize=9)
    middle.set_ylim(0, 1)
    middle.set_ylabel("Cohen's kappa (0 = chance, 1 = perfect)")
    middle.axhline(0.6, color="#555555", linewidth=0.7, linestyle=(0, (4, 3)))
    middle.axhline(0.4, color="#555555", linewidth=0.7, linestyle=(0, (4, 3)))
    middle.text(len(TOPICS) - 0.45, 0.61, "substantial (0.6+)", fontsize=7, color="#555555", ha="right", va="bottom")
    middle.text(len(TOPICS) - 0.45, 0.41, "moderate (0.4+)", fontsize=7, color="#555555", ha="right", va="bottom")
    middle.set_title("(b) Do two raters agree on whether\na topic is present in a review?", fontsize=9)

    for kind, colour, position in (("human-human", grey, -width / 2), ("ai-human", blue, width / 2)):
        value = summary.loc[kind, "sentiment_same"]
        right.bar(position, value, width, color=colour)
        right.text(position, value + 0.012, f"{value:.0%}", ha="center", fontsize=8)
    right.set_xticks([0], ["Same sentiment\nwhen both use\nthe same topic"], fontsize=8)
    right.set_xlim(-0.8, 0.8)
    right.set_ylim(0, 1)
    right.set_yticks([0, .2, .4, .6, .8, 1], ["0%", "20%", "40%", "60%", "80%", "100%"])
    right.set_title("(c) Do they agree on the\nsentiment?", fontsize=9)

    for ax in (left, middle, right):
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#e6e6e6", linewidth=0.6)
        ax.set_axisbelow(True)
    note = (f"Annotation = topics with sentiments, e.g. 'p0 c+' = Pricing neutral and Catalogue positive. "
            f"Bars are means over rater pairs ({pair_counts.get('human-human', 0)} human-human, {pair_counts.get('ai-human', 0)} AI-human); "
            "kappa is computed per topic on present/absent.")
    fig.text(0.01, 0.005, note, fontsize=7, color="#444444", ha="left", va="bottom")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / f"fig_agreement_run3{suffix}.pdf")
    fig.savefig(FIGURES / f"fig_agreement_run3{suffix}.png", dpi=200)


if __name__ == "__main__":
    excluded = [arg.split("=", 1)[1] for arg in sys.argv[1:] if arg.startswith("exclude=")]
    names = []
    for item in excluded:
        names.extend(item.split(","))
    main(exclude=tuple(names))
