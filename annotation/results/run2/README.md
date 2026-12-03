# Word-length cuts: AI annotation results (run 2)

10,000 reviews (Netflix and Prime, 5 minimum-length cuts x 1,000) annotated with Claude (Sonnet subagents) using
`streaming-services-enshittification-study/annotation/codebooks/run2_codebook.md`, rules 1-11. Run on 2026-11-03.

## Files
- `run2_word_length_labels_10000.csv`: the AI annotation (labels and review ids only) for all 10,000 reviews.
- `summaries/run2_summary_by_cut.csv`: per app and cut, share of reviews with each topic and with a *negative* comment on it, plus `x` share and median word count.
- `summaries/run2_summary_by_cut_and_year.csv`: the same split by review year (2022, 2023, 2026). Cut files are not balanced by year (2026 is only 14-22% of each file), so read year splits with care.
- `summaries/run1_vs_run2_overlap_200.csv`: the 200 reviews that were annotated in both the first run (6,000 reviews) and this one.
- Script: `annotation/scripts/run2/merge_word_length_results.py`. The full annotated cut files, chunks and label files are not in git (they hold review text).

## Main pattern (share of reviews, by cut)
Topic mix changes strongly with the length filter, so conclusions depend on which cut is used.

| | Netflix 3+ words | Netflix 10+ & 5+ likes | Prime 3+ words | Prime 10+ & 5+ likes |
|---|---|---|---|---|
| Negative pricing | 9% | 21% | 16% | 30% |
| Negative app | 27% | 57% | 38% | 60% |
| Unspecified (`u`) | 35% | 10% | 22% | 4% |
| Specific title (`m`) | 8.4% | 1.1% | 0.9% | 0.4% |

Short reviews are dominated by generic praise/complaint (`u`); long and well-liked reviews are mostly app and price complaints. The Netflix `m` share falls sharply with length because the short 2023 Cleopatra review-bombing reviews are filtered out.

## Reliability
- Same 200 reviews, two runs (different agents, codebook tightened between runs): 78.5% identical labels, 80.5% same topics. Disagreement is scattered (an extra or missing secondary code, and the `a`/`o` boundary), not systematic. Agreement is lowest in the 10+ words & 5+ likes cut (65%), where reviews have more topics.
- The run was validated against human annotation: three team members labelled 100 of these reviews blind (see report section 4.3). The validation sheets are not in git.
- Three agents mentioned fixing label/text misalignment; a 10-row spot check of each affected file found no misaligned rows, and the format check passes for all 50 files, but only a human review would rule out small shifts.

## Caveats
- Annotated by many agents in parallel; borderline rules were applied slightly differently (e.g. generic "blackwashing" complaints `o-` vs `m-`, rental complaints `p-` vs `a-`).
- Amazon shopping/delivery reviews were coded `o`; they are not about Prime Video.
- `x` (cannot annotate) is 0-2% in every cut.
