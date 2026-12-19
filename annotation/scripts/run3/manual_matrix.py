"""Pairwise agreement matrix: every rater against every other rater, on the 100 validation reviews.

Writes manual_validation/agreement_matrix_exact.csv, agreement_matrix_topic.csv, rater_summary.csv, rater_key.csv
       annotation/figures/fig_agreement_matrix.{pdf,png}
Raters are shown as Annotator A-E (key in rater_key.csv, not for the report) and AI.
"""
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import manual_agreement as agreement  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

labels, reference, _ = agreement.load_humans()
ai_frame = pd.read_csv(agreement.RESULTS / "manual_validation" / "ai_labels_manual_100.csv", dtype=str, keep_default_na=False)
labels["ai"] = dict(zip(ai_frame.sample_id, ai_frame.annotation))
ids = list(reference.index)

order = ["diana", "kam", "mark", "aron", "dvh", "ai"]
display = {"diana": "Annotator A", "kam": "Annotator B", "mark": "Annotator C", "aron": "Annotator D", "dvh": "Annotator E", "ai": "AI"}
key = pd.DataFrame({"rater": order, "shown_as": [display[name] for name in order]})
key.to_csv(agreement.OUT / "rater_key.csv", sep=";", index=False, encoding="utf-8-sig")

size = len(order)
exact = np.full((size, size), np.nan)
topic = np.full((size, size), np.nan)
for row_index, first in enumerate(order):
    for column_index, second in enumerate(order):
        if first == second:
            continue
        result = agreement.compare(labels[first], labels[second], ids)
        exact[row_index, column_index] = result["identical"]
        topic[row_index, column_index] = result["same_topics"]

names = [display[name] for name in order]
pd.DataFrame(exact, index=names, columns=names).round(3).to_csv(agreement.OUT / "agreement_matrix_exact.csv", sep=";", encoding="utf-8-sig")
pd.DataFrame(topic, index=names, columns=names).round(3).to_csv(agreement.OUT / "agreement_matrix_topic.csv", sep=";", encoding="utf-8-sig")

human_columns = [index for index, name in enumerate(order) if name != "ai"]
summary_rows = []
for row_index, name in enumerate(order):
    others = [column for column in human_columns if column != row_index]
    summary_rows.append({"rater": display[name],
                         "exact_match_with_humans": np.mean([exact[row_index, column] for column in others]),
                         "topic_match_with_humans": np.mean([topic[row_index, column] for column in others])})
rater_summary = pd.DataFrame(summary_rows).set_index("rater").round(3)
rater_summary.to_csv(agreement.OUT / "rater_summary.csv", sep=";", encoding="utf-8-sig")
print(rater_summary.to_string())

fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.2))
for ax, matrix, title in ((axes[0], exact, "(a) Exact match\n(topics and sentiments both identical)"),
                          (axes[1], topic, "(b) Topic match\n(same topics, sentiment ignored)")):
    shown = np.ma.masked_invalid(matrix)
    ax.imshow(shown, cmap="Blues", vmin=0.2, vmax=0.9)
    for row_index in range(size):
        for column_index in range(size):
            if row_index == column_index:
                ax.text(column_index, row_index, "-", ha="center", va="center", color="#999999")
                continue
            value = matrix[row_index, column_index]
            ax.text(column_index, row_index, f"{value:.0%}", ha="center", va="center", fontsize=9,
                    color="white" if value > 0.62 else "#222222")
    ax.set_xticks(range(size), names, rotation=35, ha="right", fontsize=9)
    ax.set_yticks(range(size), names, fontsize=9)
    ax.set_title(title, fontsize=10)
    ax.axhline(size - 1.5, color="#0072B2", linewidth=1.5)
    ax.axvline(size - 1.5, color="#0072B2", linewidth=1.5)
    for spine in ax.spines.values():
        spine.set_visible(False)
note = ("Each cell: share of the 100 reviews on which the two raters gave the same result. Blue lines separate the AI from the five human annotators. "
        "Annotator E leaves out the sentiment for 12 reviews, which lowers the exact match for every pair that includes this annotator.")
import textwrap  # noqa: E402

fig.text(0.01, 0.01, textwrap.fill(note, 150), fontsize=7.5, color="#444444", ha="left", va="bottom")
fig.tight_layout(rect=(0, 0.07, 1, 1))
agreement.FIGURES.mkdir(parents=True, exist_ok=True)
fig.savefig(agreement.FIGURES / "fig_agreement_matrix.pdf")
fig.savefig(agreement.FIGURES / "fig_agreement_matrix.png", dpi=200)
