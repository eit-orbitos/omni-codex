# Omni-CodeX / NOVA Q — Descriptive Ratings Pilot

**Version:** 1.4.1-rc1 · **Authors:** Mr. Toni Mladenovski and Mihail Mladenski · **Status:** research software candidate

Repository: [eit-orbitos/omni-codex](https://github.com/eit-orbitos/omni-codex).

This package analyzes supplied ratings about perceived order, personal meaning, and conveyed meaning. It is a standalone revision of the V1.4 analysis layer. It does not establish Omni-CodeX as a physical theory, a validated psychological scale, or an authenticated detector of human responses. **NOT_PROOF** applies to every report.

## What changed

The revised instrument is named **OMNI_RATING_PILOT_V1**. Its questions and response types now have an explicit specification. It preserves category-level results, reports the participants and observations behind each mean, and makes the unvalidated combined score optional. It rejects malformed ratings, ambiguous boundary whitespace in identifiers, duplicate observations, and inconsistent stimulus categories. Formula checks match complete normalized lines rather than arbitrary substrings.

Gemini reviewed the supplied V1.4 source, tests, and README through TinyFish and recommended **REVISE**. Its captured response and the exact prompt are included. Local counterexamples and the response to review are also included. **Kimi review has not been obtained:** both saved-session and guest submission attempts encountered a required login. The V1.4 review does not certify the changed V1.4.1 source. No human participant experiment was conducted during this work.

## Run the example

Python **3.10 or later** is required. The module uses only the Python standard library; no API key or online service is required to analyze a local CSV.

From the extracted package directory:

```bash
python3 src/omni_codex_v1_4_1.py analyze examples/synthetic_ratings.csv --protocol-id OMNI_RATING_PILOT_V1 --data-kind SYNTHETIC_DEMO --design within_participant
```

The example contains deterministic, invented responses identified as synthetic. It demonstrates software behavior and is not participant evidence.

To explicitly request the unvalidated arithmetic composite and write a JSON report:

```bash
python3 src/omni_codex_v1_4_1.py analyze examples/synthetic_ratings.csv --protocol-id OMNI_RATING_PILOT_V1 --data-kind SYNTHETIC_DEMO --design within_participant --include-composite --output report.json
```

Existing output files are refused unless `--overwrite` is explicitly supplied. The input CSV cannot be used as the output path. Without `--output`, JSON is printed to standard output.

## Python interface

```python
import csv
import json
import sys

sys.path.insert(0, "src")
from omni_codex_v1_4_1 import analyze

with open("examples/synthetic_ratings.csv", encoding="utf-8", newline="") as handle:
    rows = list(csv.DictReader(handle))

report = analyze(
    rows,
    data_kind="SYNTHETIC_DEMO",
    protocol_id="OMNI_RATING_PILOT_V1",
    design="within_participant",
    include_composite=False,
)
print(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False))
```

`data_kind` must be `SYNTHETIC_DEMO` or `HUMAN_REPORTED_UNVERIFIED`. This is a caller-supplied label, not verification of consent, participant identity, or data authenticity.

## Input contract

CSV columns are:

```text
participant_id,stimulus_id,experiment_id,stimulus_category,score_1,score_2,score_3,score_4,score_5,perceived_register
```

| Experiment | Numeric items | Additional response | Primary item |
| --- | --- | --- | --- |
| EXP_01 | score_1–score_4 | score_5 and perceived_register blank | score_1: perceived order |
| EXP_02 | score_1–score_4 | perceived_register required; score_5 blank | score_2: personal meaning |
| EXP_03 | score_1–score_5 | perceived_register blank | score_3: perceived conveyed meaning |

All numeric responses are finite integers from 1 through 5. Numeric CSV strings such as `3` or `3.0` are accepted when they represent an integer. Booleans, fractions, missing values, and nonfinite values are rejected. The categorical EXP_02 response is one of `scientific`, `spiritual`, `symbolic`, `mixed`, or `unsure`.

Identifiers are case-sensitive. Leading/trailing whitespace and control/format characters are rejected. Each participant may contribute at most one observation per experiment/stimulus combination. A stimulus ID must have a consistent category within its experiment across all participants. Only declared columns are accepted; this interface does not accept free-text participant records or the original EXP_03 comparative-choice format.

Read [the complete pilot protocol](docs/RATING_PILOT_PROTOCOL.md) before collecting or interpreting responses. EXP_03 is explicitly a revised per-stimulus rating exercise. Do not numerically re-encode the manuscript's original forced choices and treat them as these ratings.

## Scoring and study design

Within each category, the program first averages a participant's trials and then gives each participant equal weight. An experiment index, when available, gives its three category means equal weight. Means of ordinal categories are a stated descriptive convention. Raw 1–5 response distributions are also reported with trial denominators; those distributions are not participant-weighted.

`design="within_participant"` requires equal nonempty participant sets in all three categories before returning that experiment's index. An explicitly requested combined score additionally requires equal participant sets across all nine experiment/category cells. If this fails, the corresponding summary remains unavailable. Category results are retained. No participant is silently removed to create a complete-case subset.

`design="unmatched_descriptive"` permits available-participant category summaries with explicitly unmatched interpretation. It does not assert random assignment or establish a between-group causal comparison. Its optional composite is labeled unvalidated and unmatched. Neither mode performs a statistical significance test.

| Output | Meaning |
| --- | --- |
| categories | Item means, primary means, participant/trial counts, and raw response distributions |
| coverage | Participant-set equality, union/intersection counts, and missing-cell coverage |
| R_index | Across-condition average of perceived-order ratings, when permitted |
| Mn_index | Across-condition average of personal-meaning ratings, when permitted |
| Tr_index | Across-condition average of perceived conveyed-meaning ratings, when permitted |
| contrasts | Explicit descriptive scientific-formula minus control order-rating difference |
| composite | Opt-in sum and mean with an explicit availability/interpretation status |

The composite convention is **O_test = R + Mn + Tr**, with a possible range of **3–15**. The normalized mean is **O_test / 3**, with a possible range of **1–5**. Missing components are never replaced by zero. These arithmetic conventions do not demonstrate a single underlying synthesis construct. There are no validated LOW/MODERATE/HIGH synthesis labels.

## Formula checks and review evidence

`formula_overlap()` expects formula-only lines and a registry of Serbian/English literal pairs. It normalizes Unicode to NFC and removes whitespace within each line; each registered expression must match a complete line. It does not equate `mc²` with `mc^2`, interpret mathematics, or judge the surrounding translation. Blank and malformed registry entries are rejected.

`review_receipt()` hashes actual local source, prompt, and response files and records a supplied provider label and review scope. Its attribution remains unverified: a hash does not authenticate an AI provider, establish independent execution, or convert an AI response into human peer review. Read the function docstring for its precise arguments and evidence-file limits.

## Tests and integrity

```bash
python3 -m unittest discover -s tests -v
python3 verify.py
```

The executed test output is included under `evidence/LOCAL_TESTS_V1_4_1.txt`: **39 tests passed on Python 3.12.16**, including a hard-link input-overwrite regression. These are software regression checks, not participant-study results. `SHA256SUMS.txt` covers the delivered files except the manifest itself. The separate ZIP checksum covers the entire archive. Hashes detect byte changes; they do not establish scientific validity or authorship.

## Project files

- `src/`: complete analysis module and command-line interface.
- `tests/`: regression tests for analysis, schema, formula matching, receipts, and CSV behavior.
- `examples/`: clearly marked synthetic CSV.
- `docs/`: complete pilot protocol, manuscript errata, review disposition, and publication plan.
- `evidence/`: source-scoped external response, prompt, review register, local counterexamples, and test output.
- `baseline/`: unchanged original V1.4 archive, which in turn preserves V1.3 and the historical bilingual manuscript.
- `LICENSE` and `CITATION.cff`: original custom license and citation metadata.

The historical manuscript and historical code are preserved for traceability. Their anticipated findings are not observed results. Read [the manuscript errata](docs/MANUSCRIPT_ERRATA.md) before quoting its scientific explanations or experimental conclusions. The conceptual science/spirituality/language synthesis is a proposed framework; this candidate implements a limited descriptive survey analyzer. Current coauthor attribution is recorded in [AUTHORS.md](AUTHORS.md) and CITATION.cff; the historical archives retain their original metadata.

## License and attribution

The original **EIT SAFE RESEARCH LICENSE** is reproduced unchanged in `LICENSE`. This package does not silently substitute a standard open-source or Creative Commons license. `ARTICLE_6_SUPREME` is an author-declared project label; the software does not independently certify or enforce an unspecified Article 6.

Authors: **Mr. Toni Mladenovski and Mihail Mladenski**, NOVA Q / EIT. Cite the actual version used. DOI, ORCID, repository, and publication status must be taken from verified publication records, not inferred from filenames such as GITHUB_READY.
