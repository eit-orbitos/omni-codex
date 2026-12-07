# Omni-CodeX V1.4 local software review

**Date:** 2026-12-07  
**Reviewer:** ChatGPT local AI-assisted review  
**Recommendation:** REVISE before treating the candidate as a robust analysis interface.  
**Scope:** `src/omni_codex_v1_4.py` and `tests/test_v14.py`, restored from the supplied V1.4 archive. This is not a Kimi or Gemini response, human peer review, psychometric validation, or evidence that participant experiments occurred. **NOT_PROOF remains.**

Reviewed source SHA-256:

```text
c18227b7283d7c2fe096726182d9a5b3e58dc588a8e12db9c16323bdb9a0127d
```

## Executed checks

The existing command `python3 -m unittest discover -s tests -v` ran successfully: **9 tests passed**. It covers a basic complete synthetic case, missing/empty cases, exact duplicate rejection, an unknown category, explicit data provenance, four-item EXP_01 support, invalid ratings, and one positive formula match. It does not cover the failures below. All additional examples were executed locally against the reviewed source; their exact outputs are in `LOCAL_CODE_COUNTEREXAMPLES.json`. No human data were used.

## 1. High priority: empty formula entries produce a positive match

Function: `formula_overlap`.

```python
formula_overlap('alpha', 'beta', [('', ' ')])['checks']
```

Actual result:

```json
[{"sr": "", "en": " ", "present_in_both": true}]
```

An empty string is a substring of every string. In addition, `formula_overlap('alpha', 'beta', iter([]))` returns an empty checks list because a generator is truthy before consumption. These outcomes undermine the function's explicit missing-registry rejection.

**Repair:** materialize and validate the registry; require at least one pair; require exactly two nonempty strings per pair after normalization. Reject malformed entries with a consistent validation error. Test empty lists, empty generators, blank strings, malformed pair lengths, and non-string entries.

## 2. High priority: formula prefixes are mistaken for complete formulas

Function: `formula_overlap`.

```python
formula_overlap('E=mc^20', 'E=mc^20', [('E=mc^2', 'E=mc^2')])['checks']
```

Actual: `present_in_both` is `true`. The displayed exponent is 20, not 2. Removing all whitespace can also merge separate tokens. The function correctly disclaims semantic equivalence, but a literal substring search still cannot establish presence of the entire intended formula.

**Repair:** use a declared format such as one formula per line and compare complete normalized lines, or compare explicitly delimited formula blocks. Do not claim a general equation parser or symbolic equivalence. Retain Serbian/English symbol mappings as explicit registry entries. Include a negative exponent-prefix test and a whitespace-separation test.

## 3. High priority for CSV use: identifier whitespace can bypass duplicate detection and change weights

Function: `analyze`.

The function calls `.strip()` only to reject blank identifiers; it uses the unstripped identifiers as keys. In one category, participant P1 scoring 1 and P2 scoring 5 give mean 3.0 with n=2. Adding a duplicate P1 observation whose participant ID is `P1 ` gives mean 2.3333333333333335 with n=3. Similarly, stimulus IDs `s1` and `s1 ` are accepted as two observations for one participant.

This is an identifier-policy gap: raw strings technically differ, but common spreadsheet whitespace can silently create spurious participants or trials.

**Repair:** explicitly choose canonical identifiers or reject leading/trailing whitespace. Apply the same rule before grouping and duplicate detection. If normalizing, record normalization counts and reject collisions; do not silently drop duplicates. Add duplicate and weighting regressions for participant and stimulus aliases.

## 4. Medium priority: report cohort completeness separately from cell coverage

Function: `analyze`.

Nine synthetic rows, with a different participant in every experiment/category cell, produced:

```json
{"unique_participants": 9, "participants_in_all_nine_conditions": 0,
 "combined_status": "DESCRIPTIVE_ONLY", "combined_sum": 9.0, "combined_mean": 3.0}
```

This is **not an arithmetic defect under the documented balanced-cell convention**. The README explicitly says condition presence does not establish a matched participant design. It becomes a serious interpretation problem if an output is later described as within-person synthesis or experimental confirmation.

**Repair:** expose design and coverage metadata: per-cell participant counts, complete-within-experiment counts, common participants across experiments, and missing participant cells. A matched-design mode should require the specified overlap before emitting its composite. For an independent-group design, retain group-level descriptives and label the composite as a convention. Never silently complete-case-filter or impute a missing condition. Consider disabling the composite by default until the study design and intended estimand are explicitly selected.

## 5. Medium priority: input errors are inconsistent and lack row/field context

Functions: `rating`, `analyze`, `formula_overlap`.

Observed examples:

| Input | Actual result |
| --- | --- |
| `analyze([{}], data_kind='SYNTHETIC_DEMO')` | `KeyError: 'experiment_id'` |
| `rating(None)` | `TypeError` from `float()` |
| A list-valued `experiment_id` | `TypeError: unhashable type: 'list'` |
| `rating(3.25)` | Returns 3.25 |
| `rating('3')` | Returns 3.0 |

The first three are API-quality gaps, not silent acceptance of invalid values. The last two require a declared scale contract: CSV numeric strings are useful; fractional values are appropriate only if the intended scale permits them. The original experiments describe participant responses on a 1–5 scale, but do not formally resolve whether only integers are allowed.

**Repair:** validate iterable, mapping, required fields, category types, identifier types, and rating types before use; convert expected data-validation failures to a documented exception with row number and field name. Preserve operational I/O failures separately. Document integer Likert ratings versus continuous scores; do not change this silently. Avoid putting full participant records in error messages.

## 6. Medium priority: define stimulus identity and condition mapping

Function: `analyze`.

The same `(experiment_id, stimulus_id)` was accepted under two categories when assigned to different participants. Meanwhile, the same participant cannot have that stimulus ID in two categories because the duplicate key excludes category.

This is not necessarily a defect: a declared counterbalancing design can intentionally reuse a source stimulus across conditions. The interface currently has no such design declaration.

**Repair:** document the ID scope. For fixed-category stimuli, validate a single category per experiment/stimulus ID. For counterbalanced presentations, introduce a separate presentation or condition ID. Tests should reflect whichever protocol is adopted.

## 7. Medium priority: a receipt records a claimed source digest, not source linkage

Function: `review_receipt`.

An arbitrary 64-zero source digest and a locally written illustrative response file produced a receipt labelled `Kimi`. Its response hash was correctly calculated and the status was `RESPONSE_SUPPLIED_UNVERIFIED`.

This behavior is **consistent with the function's warning**. It does not falsely claim provider authentication. However, such a receipt must not be promoted into a release gate that says Kimi reviewed the actual source.

**Repair:** accept the exact reviewed source bytes/path or a source-manifest file and compute its digest locally; separately retain claimed and computed digests and reject mismatches. Record review scope, actual prompt hash, response hash, provider/model label, observed conversation/run URL when available, and capture method. A verified file digest proves byte identity only, not who authored the response. Keep provider identity and independence unverified unless separately evidenced.

## Recommended regression additions

Prioritize targeted tests for the defects above. Also test an unbalanced trial count with a hand-calculated participant-weighted mean; the current all-3 fixture cannot detect changes to the weighting rule. Test stable JSON serialization and explicit missing-data statuses. Do not inflate the suite with implementation-mirroring tests or claim scientific validation from software test counts.

## Release interpretation

The candidate already preserves valuable boundaries: finite bounded scores, exact duplicate rejection, explicit provenance labels, missing-condition suppression, literal-only formula semantics, and unverified receipt status. Correct the demonstrated formula/identifier failures and make the study-design contract explicit. The descriptive indices remain proposed summaries of supplied ratings; they do not establish order recognition, spiritual truth, language superiority, or a physical Omni-CodeX law.
