# Review disposition

## Scope and attribution

Gemini reviewed the full supplied V1.4 analysis module, its test file, and README. It did not receive the original baseline archive, manuscript, or verify.py. The response was captured by TinyFish from a Gemini conversation and is retained in evidence/GEMINI_REVIEW_V1_4.md. The exact prompt is retained separately. Its verdict was REVISE.

The local review independently executed counterexamples against V1.4. It is a ChatGPT review, not a second external model review. The TinyFish Kimi run remained signed out, so no response exists to evaluate. The V1.4.1 changes below require their own local regression tests; the V1.4 Gemini verdict is not a certificate for the changed source.

## Decisions

| Finding | Decision in V1.4.1 | Reason |
| --- | --- | --- |
| Whitespace aliases split participant identities or bypass duplicate checks | Reject boundary whitespace before grouping or deduplication. | Explicit rejection avoids silently merging identifiers supplied by the researcher. IDs remain case-sensitive. |
| Missing fields or malformed row/rating types leak inconsistent exceptions | Validate inputs with a contextual ValueError subtype. | CSV and direct Python callers receive a usable row/field error. |
| Numeric strings are accepted | Retain documented numeric-string conversion for CSV, but reject invalid, fractional, boolean and nonfinite values. | Numeric CSV fields arrive as strings. String conversion itself is not a defect when the contract explicitly permits it. |
| Formula prefixes and blank entries match | Require complete normalized formula lines and valid nonempty pairs. | A match is a literal formatting check, not a semantic or physical equivalence claim. |
| Disjoint participant sets receive indistinguishable combined output | Add design and coverage metadata; disable composite by default; gate matched summaries on equal cohorts. | Populated categories do not establish matched participation. No incomplete participants are silently discarded. |
| Review receipts accept an arbitrary source hash | Compute hashes from supplied source files, prompt, and response; label attribution unverified. | Hashes establish byte identity, not who authored a response or whether a model executed code. |
| Review receipt path errors and size handling | Validate actual regular-file inputs and document limits. | This is local evidence processing, not an authenticated provider-signature service. |
| verify.py was absent from the supplied review material | Record as a scope limitation, not a missing-file defect in the original archive. | The restored V1.4 archive does contain verify.py; it was not included in the prompt. |
| Non-primary items are validated | Retain strict instrument validation and document primary-item selection. | Other responses belong to the declared questionnaire even when they do not define the three primary indices. |
| Across-category averages hide opposite effects | Keep category results and a named scientific-minus-control contrast. | An average is not evidence of condition discrimination or successful synthesis. |
| Manuscript EXP_02 and EXP_03 response types disagree with code | Publish OMNI_RATING_PILOT_V1 with a categorical EXP_02 field and revised EXP_03 ratings. | The original forced-choice instrument cannot be silently converted into per-stimulus numeric ratings. |

## Interpretation

The indices summarize particular responses under a declared arithmetic convention. They are not established latent constructs, physical measurements, clinical assessments, or measures of language superiority. Internal consistency is not automatically a meaningful requirement for a questionnaire whose items intentionally measure different impressions. No reliability, construct validity, cross-language equivalence, or causal effect is established by the software tests or AI reviews.

All external review text is retained as received, including recommendations that were qualified or declined. The disposition table documents those decisions rather than editing the reviewer’s response to appear more favorable.
