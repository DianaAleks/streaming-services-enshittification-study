"""Check one label file against its chunk: same ids in the same order, valid codes only.

Usage: python validate_chunk.py <chunk.csv> <labels.csv>
Valid label: one or more of c / p / a followed by + 0 or - (each topic at most once), or a lone 'o'.
"""
import re
import sys

import pandas as pd

chunk = pd.read_csv(sys.argv[1], dtype=str, keep_default_na=False)
labels = pd.read_csv(sys.argv[2], dtype=str, keep_default_na=False)
problems = []
if list(labels.columns) != ["sample_id", "annotation"]:
    problems.append(f"columns are {list(labels.columns)}, expected ['sample_id', 'annotation']")
elif len(labels) != len(chunk):
    problems.append(f"{len(labels)} label rows but {len(chunk)} chunk rows")
elif list(labels.sample_id) != list(chunk.sample_id):
    first = next(i for i, (a, b) in enumerate(zip(labels.sample_id, chunk.sample_id)) if a != b)
    problems.append(f"sample_id differs from the chunk at row {first + 2}")
else:
    code = re.compile(r"^[cpa][+0-]$")
    for row_number, label in enumerate(labels.annotation, start=2):
        tokens = label.split()
        if label.strip() == "o":
            continue
        topics = [token[0] for token in tokens]
        if not tokens or not all(code.match(token) for token in tokens) or len(set(topics)) != len(topics):
            problems.append(f"row {row_number}: invalid label {label!r}")
if problems:
    print("FAIL")
    for problem in problems[:10]:
        print(" -", problem)
    sys.exit(1)
print("OK", len(labels), "rows")
