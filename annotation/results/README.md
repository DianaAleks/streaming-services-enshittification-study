# Annotation results

One folder per annotation run. The scripts that produced each run are in `annotation/scripts/<run>/`, the codebook it used in `annotation/codebooks/`.

| Folder | Run | Reviews | Codebook | Content |
|---|---|---|---|---|
| `run1/` | Run 1 | 6,000 (1,000 per app and year) | `run1_codebook.md` | Labels, summary, method and caveats. Labels and review ids only |
| `run2/` | Run 2, word-length experiment | 10,000 (5 minimum-length cuts) | `run2_codebook.md` | Labels, summaries per cut, overlap with run 1. Labels and review ids only |
| `run3/` | Run 3, final | 10,000 (10+ words) | `run3_codebook.pdf` | Annotated reviews with text, agent labels, tables, human validation |

Codes: topic `c` catalogue, `p` pricing, `a` app, `m` specific title, `u` unspecified, `o` other, `x` cannot annotate (run 1 and 2); run 3 uses only `c`, `p`, `a`, `o`. Sentiment `+`, `0`, `-`.
