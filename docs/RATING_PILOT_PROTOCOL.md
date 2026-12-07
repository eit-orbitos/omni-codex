# Omni-CodeX revised rating pilot protocol

**Protocol ID:** `OMNI_RATING_PILOT_V1`  
**Project:** Omni-CodeX / NOVA Q  
**Author attribution:** Mr. Toni Mladenovski and Mihail Mladenski  
**Document role:** Prospective instrument and analysis specification  
**Evidence status:** Proposed pilot; no participant results are reported here  
**Proof status:** `NOT_PROOF`

## 1. Purpose and scope

This protocol defines an exploratory rating pilot for responses to formulas, short texts, and symbolic expressions. It makes the items and data types explicit so that the software can summarize the responses actually collected.

The pilot measures perceived order, self-reported personal meaning, and perceived conveyed meaning. It does not measure physical order in the universe, spiritual truth, objective information transfer, or a validated construct called synthesis. The item wording, scale anchors, and composite below are proposed operational choices. They have not been established as validated psychological scales.

This protocol revises the manuscript's initial study sketches. It is a new, named instrument, not a claim that the initial instruments were already implemented correctly:

- EXP_01 retains four per-stimulus ratings, with explicit wording and anchors.
- EXP_02 uses four ratings and a separate categorical register question. Its register answer must not be encoded as a fifth rating.
- EXP_03 uses a new set of five per-stimulus ratings. The original manuscript's comparative questions asking which of three forms is best are a different design. Their analysis is unsupported by this schema. Do not convert comparative choices into numeric ratings.

All three studies collect empirical observations. The names of the three conceptual layers indicate their topics, not separate standards of evidence.

## 2. Participant instructions and anchors

Use neutral instructions before the task:

> You will see expressions or short passages and rate your response to each one. We are interested in your own response. There is no preferred pattern of answers. A familiar expression need not be meaningful to you, and an unfamiliar expression may still seem orderly. Please use the wording and anchors for each question. You may stop participating according to the study's consent procedure.

For agreement items, use the same five integer response options:

| Value | Anchor |
| --- | --- |
| 1 | Strongly disagree |
| 2 | Disagree |
| 3 | Neither agree nor disagree |
| 4 | Agree |
| 5 | Strongly agree |

EXP_02 `score_3` uses intensity anchors instead: 1 = no noticeable inner response; 2 = slight; 3 = moderate; 4 = strong; 5 = very strong. Intensity does not imply that the response was positive, beneficial, spiritual, or true.

Use only integer ratings 1–5. Boolean values, missing values, non-finite numbers, and fractional ratings are not valid responses. A skipped item must remain missing in the collection record; it must not become 0, 3, or a guessed answer. This analyzer requires complete scored rows. Keep incomplete collection records separately and document exclusions before analysis.

## 3. EXP_01: perceived order in expressions

### Conditions

The schema uses these category identifiers:

- `scientific_formula`
- `random_sequence`
- `artistic_symbolic`

The historical identifier `random_sequence` denotes the declared control condition. Its name alone does not establish randomness, mathematical invalidity, or absence of meaning. For example, an unfamiliar equation involving arbitrary variables may still be mathematically coherent. Describe how each control was generated and why it is relevant to the comparison.

### Items

| Field | Label | Participant wording | Role |
| --- | --- | --- | --- |
| `score_1` | Perceived order | This expression appears to have an organized structure. | Primary |
| `score_2` | Perceived scientificity | This expression appears scientific to me. | Secondary |
| `score_3` | Perceived meaningfulness | This expression feels meaningful to me. | Secondary |
| `score_4` | Perceived harmony | The elements of this expression seem harmonious to me. | Secondary |

Use agreement anchors for all four items. Scientific appearance is not scientific correctness. Perceived harmony is an aesthetic judgment, not a property established by a physical measurement.

### Prospective question

The primary comparison asks whether perceived-order ratings differ between the named scientific and control conditions. The software reports the scientific-minus-control difference descriptively. A positive, zero, or negative result must remain visible. No direction is built into a success label.

Match presentation features where feasible: length, typeface, notation density, spacing, and visual complexity. Use multiple stimuli per condition. Record familiarity and comprehension separately if they are part of the study plan; neither is inferred from scientific appearance.

## 4. EXP_02: self-reported meaning and response to texts

### Conditions

- `scientific_text`
- `spiritual_philosophical_text`
- `linguistic_symbolic_text`

### Rating items

| Field | Label | Participant wording | Anchors | Role |
| --- | --- | --- | --- | --- |
| `score_1` | Clarity | I can understand what this text is saying. | Agreement | Secondary |
| `score_2` | Personal meaning | This text feels personally meaningful to me. | Agreement | Primary |
| `score_3` | Inner-response intensity | How intense was your noticeable inner response while reading this text? | Intensity | Secondary |
| `score_4` | Felt connection | While reading this text, I felt connected with the world around me. | Agreement | Secondary |

The wording separates personal meaning from simple comprehensibility. The connection item describes a reported experience during reading; it is not a pre/post measure of improvement. If change is a future target, add a separately specified baseline and change analysis.

### Required categorical item

**Field:** `perceived_register`

**Question:** Which description best fits how this text seemed to you?

| Stored value | Participant label |
| --- | --- |
| `scientific` | Mainly scientific |
| `spiritual` | Mainly spiritual or philosophical |
| `symbolic` | Mainly linguistic or symbolic |
| `mixed` | A mixture of these |
| `unsure` | Unsure |

This field is required for EXP_02. The five values are unordered categories. Report their counts if analyzed; do not take their average, recode them as 1–5, or include them in the personal-meaning index. There is no EXP_02 `score_5` in this protocol.

### Prospective question

The study asks whether the selected passages receive different personal-meaning ratings. It does not assume that scientific text is clearest or that spiritual text is most meaningful. Null and reversed patterns are valid findings about the selected passages and participants.

Use multiple passages per condition and document length, readability, tone, topic, and translation. Optional open-ended accounts can describe what participants experienced, but their qualitative analysis requires its own stated procedure. The numeric ratings do not establish a comprehensive phenomenological theory.

## 5. EXP_03: revised per-stimulus conveyed-meaning pilot

### Conditions

- `scientific_form`
- `spiritual_form`
- `symbolic_linguistic_form`

Each participant rates each assigned form independently. These are not forced-choice responses. The original questions asking which form is best require a separate comparative-choice schema and analyzer.

### Items

| Field | Label | Participant wording | Role |
| --- | --- | --- | --- |
| `score_1` | Clarity | I can understand what this expression is saying. | Secondary |
| `score_2` | Perceived depth | This expression seems to invite further reflection. | Secondary |
| `score_3` | Conveyed meaning | This expression communicates its meaning to me clearly. | Primary |
| `score_4` | Perceived academic style | This expression resembles academic writing to me. | Secondary |
| `score_5` | Perceived symbolic resonance | The symbols or imagery in this expression resonate with me. | Secondary |

Use agreement anchors. The primary item is a report about perceived communication. It is not a test of factual comprehension, faithful translation, recall, or transmission accuracy. Its possible overlap with the clarity item is a limitation to examine in piloting, not evidence that the two are interchangeable validated measures. Symbolic resonance does not establish universality across people or cultures.

### Prospective question and materials

The study asks whether the selected forms differ in perceived conveyed meaning. The initial manuscript examples express different propositions as well as different styles. Treat them as illustrative materials unless the intended comparison explicitly concerns the entire style-and-content package.

For a future comparison intended to isolate register, define the target propositions first and produce forms that attempt to retain them. Document translation and content review. Do not assume semantic equivalence because the topic, formula, or a few keywords recur.

Comprehension questions, blinded paraphrase scoring, delayed recall, and transmission chains are possible later designs. None of those outcomes is measured by this pilot or produced by its ratings analyzer.

## 6. Observation dictionary and stimulus registry

Declare `protocol_id = OMNI_RATING_PILOT_V1` in the analysis configuration and report. Preserve the exact instrument and stimulus versions with the dataset.

| Field | Meaning and rule |
| --- | --- |
| `participant_id` | Case-sensitive pseudonymous participant identifier. Use the same identifier only for the same participant within the declared study. Leading or trailing whitespace and Unicode control or format characters are rejected. Identifiers are not silently normalized. |
| `experiment_id` | Exactly `EXP_01`, `EXP_02`, or `EXP_03`. |
| `stimulus_id` | Case-sensitive identifier for one fixed stimulus version, assigned to one experiment and category. Leading or trailing whitespace and Unicode control or format characters are rejected. Identifiers are not silently normalized. |
| `stimulus_category` | One of the three permitted category identifiers for the specified experiment. |
| `score_1` to `score_4` | Required integer ratings for all experiments, with the experiment-specific meanings above. |
| `score_5` | Required only for EXP_03. It is not a rating in EXP_01 or EXP_02. |
| `perceived_register` | Required categorical response for EXP_02, using the five specified values. |

The unit of observation is one participant's response to one stimulus in one experiment. Allow only one row for `(participant_id, experiment_id, stimulus_id)`. Do not silently average duplicate rows. Repeated presentations or sessions require a new protocol and an explicit trial/session key.

Maintain a separate stimulus registry containing the experiment, category, full presented content, language, version, and a content checksum where practical. A stimulus identifier must not change category, wording, language, or formula between participants. Issue a new identifier for changed content. Preserve instructions and rendering details so the actual exposure can be reconstructed. Some registry and administration requirements require researcher records; a successful CSV parse does not certify that they occurred.

Keep collection provenance explicit. `SYNTHETIC_DEMO` denotes illustrative generated inputs. `HUMAN_REPORTED_UNVERIFIED` denotes the submitter's claim about provenance, not independent authentication, consent verification, or evidence of ethics review. Do not mix synthetic and purported human observations under a single unqualified provenance label.

## 7. Administration and prospective analysis choices

Before collecting responses, specify the population, recruitment method, sample-size rationale, stimulus set, study language, design mode, presentation order, stopping rule, and handling of incomplete records. This document does not establish a universally adequate sample size.

Randomize or counterbalance presentation where the design permits it. Record the assignment method and any deviations. Provide neutral instructions without announcing the response pattern the investigator hopes to find. Reading difficulty, familiarity, education, cultural context, prior beliefs, visual presentation, fatigue, and order effects can influence these ratings. Observed differences do not isolate a cause merely because a category name is present in a CSV.

Explain participation and data handling in the study's consent process. Use pseudonymous records and collect only information required by a defined question. Do not pressure participants to disclose beliefs or to accept a worldview. A software status flag does not supply institutional review, consent, or privacy protection.

## 8. Analysis modes and cohort coverage

### `within_participant`

For an experiment index to be available, the nonempty participant sets must be exactly equal in all three of that experiment's categories. The analyzer does not select an intersection, discard incomplete participants, or recompute results on a smaller complete-case cohort. If the sets differ, that experiment's index is unavailable even when every category has observations. Report category counts, total observed participants, equality status, and intersections for coverage diagnostics only.

Category summaries retain their available valid observations. Within each category, first average a participant's primary-item responses across their valid stimuli. Then average those participant summaries, giving each observed participant equal category weight. Record stimulus and trial coverage; participant weighting does not establish that different stimulus exposures are equivalent. A category profile remains informative when an index is unavailable, provided the different participant sets are explicit.

An opt-in composite requires identical nonempty participant sets across all nine experiment-category cells. An intersection is not sufficient. If this equality condition fails, suppress the within-participant composite; do not filter participants, impute observations, or switch to unmatched mode automatically. When the condition holds, the three eligible experiment indices already describe the same participant cohort and can supply the explicitly requested composite.

### `unmatched_descriptive`

Use each category's available participants and identify the output as unmatched descriptive summaries. Report unequal category counts and participant-set overlap. An optional composite can summarize these category averages, but must explicitly state that its components may describe different groups. It cannot establish an individual-level relationship among order, meaning, and transmission.

Both modes describe the supplied observations. Neither mode, by itself, adjusts for confounding, estimates population effects, or establishes causal effects.

## 9. Primary outputs and proposed indices

The main outputs are category-level means, participant and observation counts, and rating distributions. Label the denominator of each distribution: counts of raw integer responses are different from distributions of participant averages. Preserve all five response levels in a distribution, including zero-count levels.

| Experiment | Primary item | Index label |
| --- | --- | --- |
| EXP_01 | `score_1` | `R_index`: across-condition average of perceived-order ratings |
| EXP_02 | `score_2` | `Mn_index`: across-condition average of personal-meaning ratings |
| EXP_03 | `score_3` | `Tr_index`: across-condition average of perceived conveyed-meaning ratings |

Each index is the equal-weight mean of that experiment's three primary-item category means, subject to the declared cohort rule. It requires all three categories. Equal weighting is a design choice, not a validated measurement model.

The EXP_01 planned descriptive contrast is:

`scientific_minus_random = scientific_formula mean − random_sequence mean`

It ranges from −4 to 4. In `within_participant` mode, this contrast requires equal nonempty participant sets only for the two compared conditions, `scientific_formula` and `random_sequence`. The `artistic_symbolic` condition can be missing or have a different participant set while this two-condition contrast remains available; the three-condition experiment index is then unavailable under its separate coverage rule. If the two compared sets are empty or unequal, report the within-participant contrast as unavailable instead of filtering participants or changing its interpretation. In `unmatched_descriptive` mode, identify it as a difference between available-group means; an unmatched difference must never be labeled paired. Do not infer statistical significance from the sign or size alone. Other contrasts, inferential tests, confidence intervals, multiplicity choices, and sample-size calculations require an explicit analysis plan; they are not supplied by the conceptual framework.

An across-condition mean is not a discrimination score. Scientific/control/artistic means of 5/1/3 and 1/5/3 both produce an index of 3, while the scientific-minus-control contrast changes from 4 to −4. This is why the category profile and contrast remain visible.

## 10. Optional composite: disabled by default

Composite calculation is opt-in. The default report has no combined score. An explicit request must retain the label **unvalidated descriptive composite** and the applicable cohort explanation.

For eligible components:

`O_test = R_index + Mn_index + Tr_index`

`O_mean = O_test / 3`

The sum ranges from 3 to 15; the mean ranges from 1 to 5. Missing components remain unavailable. No imputation, zero substitution, automatic reweighting, or LOW/MODERATE/HIGH SYNTHESIS classification is part of this protocol.

The composite does not demonstrate mutual reinforcement, a common latent construct, an objective spiritual property, or improved knowledge transmission. Those would require separate operational definitions and evidence.

## 11. Interpretation and reporting language

Use prospective wording before collection: the pilot will examine a question; it does not already show or confirm its expected answer. After collection, report the observed pattern, sample, materials, design, and missingness. Preserve null, reversed, and inconsistent patterns.

A suitable scope statement is:

> Omni-CodeX summarizes participant ratings under a proposed exploratory protocol. Its indices and optional composite are descriptive and unvalidated. These outputs characterize the supplied responses and do not establish a physical theory, a universal synthesis, or objective information transfer. Proof status remains NOT_PROOF.

AI-assisted code review, successful software tests, file checksums, and publication identifiers document different aspects of a project. None is a substitute for participant data or validation of these constructs. Images illustrating a proposed experiment must be identified as illustrations unless they document an actual study with appropriate provenance.

