"""Summary table figure for the report (section 4.3, Annotated data).

Reads  results/run3/tables/summary_by_app.csv and summary_by_app_and_year.csv
Writes <report_material>/annotation_figures/fig_summary_table.{pdf,png}   (report only, outside the repo)

Left block (blue):  topic = share of all reviews that mention it.
Right block (red):  sentiment = share negative among the reviews with that topic.
The explanation goes in the Overleaf caption, not in the image.
"""
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

REPO = Path(__file__).resolve().parents[3]
TABLES = REPO / "annotation" / "results" / "run3" / "tables"
FIGURES = REPO.parent / "report_material" / "annotation_figures"  # report only, outside the repo

BLUE, RED, INK = "#0072B2", "#B2182B", "#222222"
TOPICS = [("catalogue", "Catalogue"), ("pricing", "Pricing"), ("app", "App")]
APP_NAMES = {"netflix": "Netflix", "prime": "Prime Video"}

blue_map = LinearSegmentedColormap.from_list("blue", ["#ffffff", BLUE])
red_map = LinearSegmentedColormap.from_list("red", ["#ffffff", RED])


def read_table(name):
    frame = pd.read_csv(TABLES / name)
    # The first 'app' column is the service name; pandas renames the topic column 'app' to 'app.1'.
    return frame.rename(columns={"app": "service", "app.1": "app"})


by_app = read_table("summary_by_app.csv")
by_app_year = read_table("summary_by_app_and_year.csv")

rows = []  # (label, is_total, n_reviews, topic shares, other share, negative share per topic)
for service in ("netflix", "prime"):
    total = by_app[by_app.service == service].iloc[0]
    years = by_app_year[by_app_year.service == service].sort_values("year")
    for record, label, is_total in [(total, f"{APP_NAMES[service]}, all years", True)] + [
        (year_row, str(int(year_row["year"])), False) for _, year_row in years.iterrows()
    ]:
        shares = [record[key] for key, _ in TOPICS]
        negatives = [record[f"{key}_negative"] / record[key] for key, _ in TOPICS]
        rows.append((label, is_total, int(record["n_reviews"]), shares, record["other"], negatives))

CELL, CELL_GAP, ROW = 1.05, 0.3, 0.62
CELLS_X = 4.4  # where the first value cell starts; label and review count sit to the left


def cell_x(cell_index):
    return CELLS_X + cell_index * CELL + (CELL_GAP if cell_index >= 4 else 0)


fig, ax = plt.subplots(figsize=(7.4, 3.8))
for row_index, (label, is_total, n_reviews, shares, other, negatives) in enumerate(rows):
    top = -row_index * ROW - (0.2 if row_index >= 4 else 0)
    middle = top - ROW / 2
    ax.text(0.05 if is_total else 0.4, middle, label, va="center", ha="left", fontsize=9.5,
            fontweight="bold" if is_total else "normal", color=INK)
    ax.text(3.85, middle, f"{n_reviews:,}", va="center", ha="right", fontsize=9, color=INK)
    cells = [(value, blue_map) for value in shares + [other]] + [(value, red_map) for value in negatives]
    for cell_index, (value, cmap) in enumerate(cells):
        intensity = min(value / 0.9, 1.0)
        fill = cmap(intensity)
        ax.add_patch(Rectangle((cell_x(cell_index), top - ROW), CELL, ROW, facecolor=fill, edgecolor="white", linewidth=1.5))
        brightness = 0.2126 * fill[0] + 0.7152 * fill[1] + 0.0722 * fill[2]  # dark text on light cells, white on dark
        ax.text(cell_x(cell_index) + CELL / 2, middle, f"{value:.0%}", va="center", ha="center", fontsize=9,
                color="white" if brightness < 0.42 else INK, fontweight="bold" if is_total else "normal")

header_middle = 0.5 * ROW
ax.text(3.85, header_middle, "Reviews", ha="right", va="center", fontsize=8.5, fontweight="bold", color=INK)
for cell_index, name in enumerate([name for _, name in TOPICS] + ["Other"] + [name for _, name in TOPICS]):
    ax.text(cell_x(cell_index) + CELL / 2, header_middle, name, ha="center", va="center", fontsize=8, fontweight="bold", color=INK)
left_start, left_end = cell_x(0), cell_x(3) + CELL
right_start, right_end = cell_x(4), cell_x(6) + CELL
group_middle = 1.95 * ROW
for start, end, colour, title, subtitle in (
        (left_start, left_end, BLUE, "Topic", "share of all reviews"),
        (right_start, right_end, RED, "Sentiment", "share negative within the topic")):
    centre = (start + end) / 2
    ax.text(centre, group_middle, title, ha="center", va="center", fontsize=9.5, color=colour, fontweight="bold")
    ax.text(centre, group_middle - 0.5 * ROW, subtitle, ha="center", va="center", fontsize=7.5, color=colour)
ax.plot([left_start, left_end - 0.05], [1.05 * ROW] * 2, color=BLUE, linewidth=1.2)
ax.plot([right_start, right_end - 0.05], [1.05 * ROW] * 2, color=RED, linewidth=1.2)
ax.plot([0, right_end], [0.04 * ROW] * 2, color=INK, linewidth=0.8)

bottom = -(len(rows)) * ROW - 0.2

ax.set_xlim(-0.1, right_end + 0.1)
ax.set_ylim(bottom - 0.1, 2.5 * ROW)
ax.axis("off")
fig.tight_layout()
FIGURES.mkdir(parents=True, exist_ok=True)
fig.savefig(FIGURES / "fig_summary_table.pdf")
fig.savefig(FIGURES / "fig_summary_table.png", dpi=200)
print("written", FIGURES / "fig_summary_table.png")
