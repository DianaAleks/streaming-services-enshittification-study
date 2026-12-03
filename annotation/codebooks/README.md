# Codebooks

One file per version, named after the annotation run that used it.

| File | Used for | Topics | What it is |
|---|---|---|---|
| `automatic_annotation.ipynb` (in `annotation/scripts/gemini_prototype/`) | Initial Gemini prompt (first test) | c, p, a, m, u, o | The original prompt with human-labelled examples; ads counted as Pricing. Shown in the report appendix. |
| `run1_codebook.md` | Run 1: 6,000 reviews (1,000 per app and year) | c, p, a, m, u, o, x | Rules 1-7. Claude subagents, zero-shot. |
| `run2_codebook.md` | Run 2: word-length experiment (8,000 reviews, four cuts) | c, p, a, m, u, o, x | Run 1 plus rules 8-11 (each topic once per review, Cleopatra campaign, cultural objections, what `x` is). |
| `run3_codebook.pdf` | Run 3: final 10,000 reviews (10+ words) | c, p, a, o | The team's revised codebook, used unchanged. Ads count as Other, Other carries no sentiment, no `m` or `u`. |

## Changes made to a codebook for a run

- **Run 2 vs run 1.** Rules 8-11 were added because agents applied the Cleopatra and double-sentiment cases inconsistently in run 1.
- **Run 3.** Used exactly as written by the team. No labels were changed after the run.

## Known issue in the run 3 codebook: ads while paying

The codebook assigns advertisement to Other. Reviews that complain about ads *while paying for a subscription* are arguably about the value of the subscription (Pricing), and the codebook does not say how to treat them. The model handled this inconsistently: it gave such reviews Pricing in most cases, but not all, and some got only Other or an App topic.

We found this by reading reviews that mention ads, and only because we looked for it. Other cases where the codebook leaves the boundary open (for example account sharing, billing and cancellation, login or payment failures, subtitle and dubbing availability) were not checked and may contain similar inconsistencies. The results therefore use the annotations unchanged, and the issue is reported as a limitation of the codebook.
