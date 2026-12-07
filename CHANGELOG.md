# Change log

## 1.4.1-rc1 — review candidate

This candidate follows a local software review and a Gemini response to the supplied V1.4 source, tests, and README. Gemini recommended REVISE. Kimi remained signed out in the TinyFish session; no Kimi review was obtained. The new source has not been represented as externally re-reviewed.

### Software changes

- Add an explicit rating-pilot protocol and study-design declaration to the analysis API.
- Validate ordinal responses, required fields, identifiers, and stimulus/category consistency with contextual errors.
- Correct the EXP_02 categorical question and explicitly specify EXP_03 as a revised per-stimulus rating pilot.
- Preserve category-level results and expose denominators, rating distributions, and cohort coverage.
- Make the unvalidated composite opt-in; suppress matched-design summaries when participant sets differ.
- Report the scientific-minus-control perceived-order contrast without a significance or validation claim.
- Match complete normalized formula lines and reject empty or malformed formula registries.
- Record review scope from actual source, prompt, and response bytes, with unverified attribution clearly stated.
- Add a CSV-to-JSON command-line interface, deterministic synthetic example, and regression tests.

### Documentation and evidence

- Add Mihail Mladenski as coauthor in current author metadata, the protocol, citation file, and source header, as requested by the user. Historical archives and captured review text retain their original attribution.

- Supply the revised pilot protocol and editorial errata for the historical manuscript.
- Preserve the original custom EIT license without substituting another license.
- Preserve the original V1.4 ZIP byte-for-byte under baseline/.
- Include the Gemini response as captured through TinyFish, the exact supplied prompt, and local counterexamples.
- Retain NOT_PROOF. No participant experiment or psychometric validation has occurred in this work.

## V1.4 — retained historical candidate

The original candidate is preserved under baseline/ with SHA-256 6a645ec366f07b19f77b0b4745e87c9bb10268eac36a293584223d1f327cd39e. Its original nine tests pass, but they did not cover the newly reproduced cases. Its README and manuscript describe the earlier candidate and must not be mistaken for the revised protocol.
