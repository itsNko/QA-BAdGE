# QABAGE skills: changes and rationale (version 1 → version 2.1)

This document records every change made to the two QABAGE assessment skills, why each change was
made, and how each QABAGE attribute is measured by the CASE tool, by the skills before the changes
(version 1) and by the skills now (version 2.1). The run results are analysed separately in
`QABAGE_RUN_ANALYSIS.md`.

## 0. Scope, versions and sources

**Skills.**
- `qabage-gherkin-jev` (hybrid): code decides what is exact; TypeSafe's Jev model answers the bounded
  questions; the LLM running the skill decides only what Jev leaves undecided.
- `qabage-gherkin-llm` (LLM-only): code decides what is exact; the LLM running the skill answers every
  other question. It is the ablation arm of the hybrid.

**Versions.**
- *Version 1:* the skills as they were before this work (`qabage-gherkin-jev.skill` and
  `qabage-gherkin-llm.skill` as uploaded).
- *Version 2:* the redesign described here.
- *Version 2.1:* four fixes after the first version 2 run (section 3, group F). The final runs analysed
  in `QABAGE_RUN_ANALYSIS.md` use version 2.1 of both skills.

**Sources used in this document, and only these.**
- **The paper:** Wautelet et al., QABAGE, Sect. 4 (definitions and worked examples). Section numbers
  (§4.1–§4.6) refer to it.
- **The CASE tool:** its behaviour as documented from its source code (`SourceCode.txt`, summarised in the
  project file `QABAGE.md`) and its error counts in the paper's Table 2.
- **Version 1 behaviour:** read from the version 1 source code (`scripts/config.py`, `questions.py`,
  `rules.py`, `qabage.py` of each skill).
- **Version 2.1 behaviour:** read from the final source code. Each skill also ships its own
  `references/CHANGES.md` with the same change IDs.
- **Evidence from version 1 runs:** the authors' analysis files `adjudication_results.md` (three runs per
  skill) and `REVIEW_PACK_run_differences.md` (case studies A1–A7, B1–B4, C1–C8).

**The rule every change follows.** A change is justified by a sentence of the paper, by a bug, or by
reproducibility. It is never justified by the reviewers' labels (`Data.xlsx`). The labels are used
only to measure agreement after the fact. This matters because the evaluation reuses the paper's 50
scenarios, so any change made to match their labels would fit the test set. The review-pack cases
were used to locate where the tool behaved inconsistently; the decision of what to change was always
taken from the paper's text.

## 1. Why the skills were changed: evidence from version 1

Version 1 used one Jev sample per question and a single per-attribute confidence band. The LLM
re-read confident Clarity flags, and wrote the Ubiquity glossary in free text. The three version 1
runs per skill varied by up to 10 percentage points (hybrid) and 20 points (LLM-only) on the same
files.

**Run-to-run variation in version 1** (max − min of the % of scenarios satisfied over three runs; from
`adjudication_results.md`, Tables 1 and 2):

| Attribute | v1 hybrid (Jev + LLM) | v1 LLM-only |
|---|---|---|
| Integrity | 0.00 | 0.00 |
| Essentiality | 2.00 | 2.00 |
| Singularity | 2.00 | 2.00 |
| Uniqueness | 0.00 | 13.16 |
| Completeness | 6.00 | 2.00 |
| Clarity | 8.00 | 6.00 |
| Focus | 2.00 | 8.00 |
| Ubiquity | 10.00 | 20.00 |

These runs used the version 1 dataset (28 files, one suite per file, before the spelling fixes in
section 5) and DeepSeek v4.1 Flash at low effort. They motivate the changes; they are not directly
comparable with the final runs.

**Mechanisms of variation identified in the review pack:**
- **A1 (the glossary decides whether Ubiquity exists):** the LLM wrote a different free-text glossary
  in each run. That glossary decided which term pairs were asked at all.
- **A2 (with no glossary, every step is jargon):** the glossary's words were injected into the jargon
  question as `business_terms`. A different glossary changed the jargon answers.
- **A3 (a probability of 0.50 is a coin flip):** with one sample and one threshold, Jev's small
  sample-to-sample jitter flipped verdicts near 0.5.
- **A4 (the same step, different answers per run):** the LLM re-read Clarity flags Jev was confident
  about (p ≥ 0.70) and overturned them differently each run, often with stock reasons.

Further cases showed definition problems that are independent of determinism:
- **C1 and C5:** Essentiality decided holistically, so several actions in When were treated
  inconsistently.
- **C4:** Singularity outcomes treated inconsistently.
- **B2:** Completeness asked one broad question, and Jev answered about 0.5 on almost every item.
- **C7 and C8:** Uniqueness could not see duplicates across files, and a rule called a success and a
  failure duplicates.

## 2. Principles adopted in version 2

1. **Code first, deterministic preprocessing.**
   - Parsing uses the official Cucumber parser (unchanged).
   - Linguistic preprocessing uses a pinned spaCy model (3.8.7, `en_core_web_md` 3.8.0, checked by SHA-256),
     which is deterministic on CPU.
   - Precedent in the QUS line of work: Visual Narrator (Lucassen et al., REJ 2017) extracts concepts
     from user stories with spaCy.
2. **Nothing generated decides which questions exist.** Every question, including every Ubiquity
   candidate pair, is planned by code before any model is asked. No free text written by a model
   enters a question or its state.
3. **One judgment per question; code counts.** Where the paper's definition needs a count (several
   actions in one event), the model answers per step and code counts.
4. **"Yes" always means the defect,** or the fact code counts toward one.
5. **Examples adapted from the paper, never copied from the evaluated scenarios.** Where the paper gives
   no example, a generic one is used and labelled "not from the paper".
6. **The same questions in both skills.** The 16 question texts are byte-identical between the two
   skills (checked programmatically), so the skills differ only in who answers.
7. **Measure reproducibility without labels** (`qabage.py stability`).

## 3. Change log

The "Jev skill" and "LLM skill" columns say how each change applies to each skill.

### A. Reproducibility

| ID | Change | Reason | Jev skill | LLM skill |
|---|---|---|---|---|
| A1 | Every Jev call is sent `JEV_SAMPLES` times (default 3, `jev --samples N`); an item's probability is the mean of its samples. | Jev's per-call jitter (review pack A3). Averaging three samples reduces it by about √3. | Yes | n.a. (no Jev) |
| A2 | Three-way band per Jev item: violated if p ≥ 0.5 + m, correct if p ≤ 0.5 − m, undecided otherwise or when the samples straddle 0.5; one margin m = 0.15 for every attribute. | A single cut at 0.5 turns jitter into flips. The margin is set from jitter, never from labels. | Yes | n.a. |
| A3 | Confident Jev answers are final. The LLM decides only undecided items and failed calls (all attributes), always with a reason, and each such item is flagged ⚠ for optional human review. Removed: `CLARITY_LLM_THRESHOLD` (0.70), `LLM_REVIEW_UNCERTAIN` (Clarity, Singularity), `LLM_REVIEW_CLARITY_LEANING_NO`. | Review pack A4. The run stays fully automated. | Yes | n.a. (the LLM answers everything) |
| A4 | The LLM no longer writes the glossary; the `business_terms` injection into the jargon question is removed. | Review pack A1 and A2: the largest single sources of run-to-run change. | Yes | Yes; the glossary step and the `judge` command are gone, and `prepare` writes the packets directly |
| A5 | Linguistic preprocessing with pinned spaCy, run once in `prepare`. | Term and reference extraction must not depend on phrasing and must repeat exactly. | Yes | Yes (same code) |
| A6 | `qabage.py stability` compares repeated runs without labels. | Reproducibility becomes a reported, measured property. | Yes | Yes (same attribute section) |

### B. Literal values

| ID | Change | Paper anchor | Jev skill | LLM skill |
|---|---|---|---|---|
| B1 | `--literals exclude` (default): quoted values, `<placeholders>` and numbers are masked as ⟨value⟩ / ⟨n⟩ for the jargon and imperative questions, Ubiquity term extraction and Completeness reference extraction. They are kept for vagueness and Uniqueness. `--literals include` is a sensitivity option. | Values are data the program receives or returns. §4.5 (the unstated `"..."` is a Clarity defect) and §4.1 (μ1–μ3 differ only in values) depend on them, so those questions keep them. | Yes (separate "wording" call) | Yes ("wording view" in each packet) |

### C. Attribute changes (identical in both skills)

| ID | Attribute | Change | Paper anchor |
|---|---|---|---|
| C1 | Essentiality | The holistic `multi_element` question is replaced by `new_action` per When step and `given_action` per Given step, counted in code. Two or more actions in When, or two or more actions in Given, violate the attribute. An `And` step is never a defect by itself. | §4.2: each element of ⟨c, e, o⟩ is a single element. "Steps" are among the extra material to move out, and the worked violation is an event written as nine When steps. |
| C2 | Singularity | `multi_purpose_outcomes` is replaced by `separate_result` per Then step: could the step's result be verified in its own scenario with the same Given and When? `multi_purpose_events` and the second-When-Then-block rule stay. No conjunction heuristic. | §4.3: the worked fix splits "created" and "details displayed" into two scenarios with the same Given and When. Table 2 attributes the CASE tool's false positives to benign "and". |
| C3 | Uniqueness | (a) A different value producing a different or opposite outcome is explicitly "different". (b) The `same_data_varies` rule fires only when every differing Then value echoes a differing Given/When value; otherwise the pair is judged. | §4.1: a semantic duplicate reaches an "identical or semantically equivalent" outcome. In μ1/μ2 the expected value is the value set. |
| C4 | Uniqueness (suite) | New sub-measure: duplicates between scenarios of different files of the same suite. Reported separately, never part of the verdict. | §4.1 says "within a specific feature file"; this is a declared extension. |
| C5 | Completeness | `dangling_reference`, `starts_before_other_ends`, `outcome_after_other_outcome` and the `contains_steps_of` rule are replaced by two checks. **(A) References:** code grounds every definite reference or name (earlier step, Background, feature title or description, scenario title, introduction in another scenario); the judge decides only what code cannot ground. **(B) Starting states:** does a Then result depend on an unstated starting value? If so, does another scenario's outcome establish it? | §4.4: complete iff "all the information needed to understand and follow the steps consecutively" is available. In the address-book example, the defect is the missing creation of the address book. |
| C6 | Clarity | No `business_terms`; jargon is judged on the masked wording; no LLM re-reading of confident flags. | §4.5 unchanged. |
| C7 | Focus | Imperative is judged on the masked wording. | §4.5 unchanged. |
| C8 | Ubiquity | Terms are noun phrases from spaCy (compound modifiers + head noun, lemmatised); proper names excluded. Candidate pairs are every pair with different heads that never co-occur in one step; above 300 pairs per suite, each term keeps its 5 nearest terms by word vectors. Every candidate is judged. A scenario violates Ubiquity when it uses a term confirmed as a synonym of a term the suite uses more often; only directly confirmed pairs count. | §4.6: "consistent use of business terms". Terms as noun phrases follow terminology practice and Visual Narrator; near-synonym candidates by semantic similarity follow Dalpiaz et al. (IST 2019). The preferred-term (majority) rule is our operationalisation; the paper gives none. |

### F. Version 2.1 (after the first version 2 run)

| ID | Change | Reason | Jev skill | LLM skill |
|---|---|---|---|---|
| F1 | A proper name is grounded by its own first mention (Completeness A). | Bug: the code did not do what its docstring stated, so names such as `Sally` and `John` were sent to the judge as unintroduced. §4.4: a name in a step tells the reader who is meant. | Yes | Yes |
| F2 | The parser's mask token never appears in a reference shown to the judge. | Bug: "the LITERAL icon" leaked into a question. | Yes | Yes |
| F3 | LLM reasons must be one specific sentence (at least 5 words; the same sentence for at most 3 items); stock reason codes are removed. | In the first version 2 run (one suite per file, before the spelling fixes), 147 of the 160 LLM decisions used one of the stock codes, so a human reviewer could not check them. That run's JSON was not kept in the shared folder; the figures are from the development log. | Every LLM decision (all are on undecided items) | Every defect label (`REASONS = "defects"`; `"all"` is a configuration option) |
| F4 | The band margin can be changed without editing code: `QABAGE_BAND_MARGIN`, `jev --margin M` or `--margin Attribute=M`. `qabage.py margins` previews the effect label-free. | The margin trades LLM workload against protection from flips, so it should be easy to set from the stability report. | Yes | n.a. |

### G. LLM-skill packets

- **Packet layout:** one packet per feature file, plus one per suite that needs one (cross-file pairs
  and Ubiquity term pairs). Each definition and each scenario appears once per packet. The labels
  that need a reason are marked `*`.
- **Validation:** `validate` checks the labels, the reasons and repeated reason sentences across the
  whole run before `finalize` uses any answer.

### E. Deliberately not changed

- **Quoted expected messages stay out of Essentiality** (review pack C3). An expected message in a
  Then step is the outcome itself (§4.2), and the pattern cannot be reproduced from the labels:
  16 of 20 scenarios with a quoted Then are marked essential by the reviewers. Placeholder text such
  as `"..."` is already a Clarity defect (§4.5).
- **Several actions in When stay under Essentiality,** even where the reviewers' columns place them
  under Singularity (§4.2's worked example).
- **No question was tuned to a particular LLM after the final runs started.** The one sentence added
  to the Jev skill's review packet ("an undecided item is as likely to be a defect as not") is neutral
  and model-independent. It had no measurable effect on DeepSeek's share of "no defect" decisions.
- **The Completeness questions were not changed after version 2.1.** Run-to-run variation was used
  to decide this, not labels: in the three DeepSeek hybrid runs, one Completeness verdict out of 50
  differed.
- **Misspellings were fixed in the data, not handled by the skill** (section 5).

## 4. How each attribute is measured: CASE tool, version 1, version 2.1

### 4.1 Measurement infrastructure

| Aspect | CASE tool | Skills version 1 | Skills version 2.1 |
|---|---|---|---|
| **Input parsing** | Spreadsheet columns (Feature, Scenario, Given, When, Then) concatenated into one GWT string | Official Cucumber parser (`gherkin-official`), tolerant fallback for invalid files | Same as version 1 |
| **Linguistic preprocessing** | Lowercasing and punctuation cleaning; regular expressions | None beyond normalisation and a "template diff" of steps with the same structure (Ubiquity) | Pinned spaCy 3.8.7 / `en_core_web_md` 3.8.0 (SHA-256 checked): noun phrases, head lemmas, definiteness, proper names; deterministic on CPU |
| **Literal values** | Not distinguished | Not distinguished | Masked for wording and terminology judgments; kept for vagueness and Uniqueness (`--literals`) |
| **Judge (hybrid)** | — (rules only) | Jev, one sample per item; confidence low within a per-attribute margin (0.15–0.20) of 0.5 | Jev, 3 samples averaged; three-way band with margin 0.15 for every attribute; undecided if samples straddle 0.5 |
| **LLM role (hybrid)** | — | Wrote the Ubiquity glossary; decided low-confidence Clarity and Singularity items; re-read every Clarity flag with p ≥ 0.70; other low-confidence items kept Jev's leaning (⚠) | Decides only undecided items and failed calls (all attributes), each with a specific reason, flagged ⚠ |
| **LLM role (LLM-only)** | — | Wrote the glossary, then answered every question from one packet per file | Answers every question from one packet per file plus one per suite; no glossary step |
| **Reasons** | — | Hybrid: reason codes allowed. LLM-only: required only for `vague` / `jargon`, codes allowed | One specific sentence, at least 5 words, the same sentence for at most 3 items. Hybrid: every LLM decision. LLM-only: every defect label |
| **Ubiquity glossary** | — | Free text written by the LLM; candidate pairs from the template diff plus the glossary; words recurring at least twice | Built by code: spaCy noun-phrase terms, code-generated candidate pairs, every pair judged, synonym verdicts on direct pairs only |
| **Suites (scope)** | One dataframe; title duplicates checked across the whole dataframe (a bug) | Chosen by the evaluator (per file, set, suites); used for Ubiquity only | Chosen by the evaluator; used for Ubiquity and for the cross-file Uniqueness sub-measure |
| **Reproducibility controls** | Deterministic rules | None measured | Deterministic preprocessing and planning (byte-identical across hash seeds); Jev sampling + band; `stability` report; run settings saved in every result |
| **Outputs** | Anomaly flags per row | `qabage.json` + `qabage.xlsx` | Same, plus per-item samples, band, decider and reason |

### 4.2 Per attribute

| Attribute | Paper (Sect. 4) | CASE tool | Skills version 1 | Skills version 2.1 |
|---|---|---|---|---|
| **Integrity** | Context, event and outcome all non-empty (§4.2) | Substring check for "given", "when", "then" in the concatenated GWT text. Table 2: FP 0, FN 0 | Rule on the AST (Background counts as context); diagnostic per-step role question | Unchanged rule; role question diagnostic only, never sent to the LLM in the hybrid |
| **Essentiality** | Each element a single element; comments, references, descriptions, steps and testing hints moved out (§4.2) | Punctuation proxy: `()`, `{}`, `<>`, `' - '` in Given / When / Then. Table 2: FP 3, FN 3 | `#` comments by rule; `extraneous` per step; one holistic `multi_element` question per dimension (several actions in When / actions in Given) | `#` comments by rule; `extraneous` per step; `new_action` per When step and `given_action` per Given step, counted in code (≥ 2 = violation); `And` never a defect by itself |
| **Singularity** | One purpose ρ for every element; aggregated scenarios split (§4.3) | Any of `' and '`, `' & '`, `' or '`, `' \| '`. Table 2: FP 4, FN 2 | Second When-Then block by rule; `multi_purpose_events`; holistic `multi_purpose_outcomes` | Second When-Then block by rule; `multi_purpose_events`; `separate_result` per Then step (the paper's decomposition as the test); no conjunction heuristic |
| **Uniqueness** | No full or semantic duplicate within a feature file; titles checked first (§4.1) | Exact duplicate titles (across the whole dataframe) and exact duplicate GWT strings within a feature. Table 2: FP 0, FN 6 | Identical steps → `same`; identical except literal values → `same_data_varies` (rule); other pairs judged (four-way choice); titles sub-measure; within one file only | Rule refined: `same_data_varies` only when differing outcome values echo differing input values; opposite outcomes are explicitly not duplicates; within one file (verdict); cross-file duplicates in a suite as a separate sub-measure |
| **Completeness** | Scenario level: all information needed to follow the steps is available; feature level: all necessary scenarios (§4.4) | Not implemented | Undefined Outline placeholders (rule); `dangling_reference` (one broad question); pair questions `starts_before_other_ends` and `outcome_after_other_outcome` plus the `contains_steps_of` rule (missing step) | Undefined Outline placeholders (rule); (A) references grounded by code, the rest judged (`ungrounded_reference`); (B) `unstated_starting_state` per Then step, cancelled by `establishes` from another scenario; feature-level coverage out of scope |
| **Clarity** | Non-ambiguous; jargon to be avoided (§4.5) | Not implemented | Rules (unstated values, unbound placeholders, fragments, technical tokens); `vague` and `jargon` per step; LLM re-read flags with p ≥ 0.70; jargon question received the LLM's `business_terms` | Same rules (jargon rule on masked text); `vague` on the full text; `jargon` on the masked text; no `business_terms`; LLM only for undecided items (hybrid) |
| **Focus** | Declarative, not imperative; the validated requirement identifiable (§4.5) | Not implemented | Interface-verb rule; `imperative` per step; `purpose_unidentifiable` per scenario | Same, with `imperative` judged on the masked text |
| **Ubiquity** | Consistent use of business terms; no example; formalisation doubted (§4.6) | Not implemented | LLM-written glossary; template-diff candidates; Jev verified pairs | spaCy terms; code-generated candidates (all pairs, or 5 nearest by word vectors above 300); every pair judged; preferred term = most used in the suite; direct pairs only |

## 5. Dataset changes made by the authors (not skill changes)

These changed the data between the version 1 runs and the final runs. They are recorded so that the
version 1 figures are not compared with the final ones as if only the skills had changed.

1. **Misspellings fixed in the feature files.** The reviewers' notes do not flag any of them.
   - `can_be_configured.feature`: `setiings` → settings (two scenarios).
   - `change_default_language.feature`: `sysytem` → system.
   - `creating_new_contacts.feature`: `aacount` → account (scenario title).
   - `overdue_tasks.feature`: `tha` → the (two scenarios).
   - `write_comments.feature`: `cmment` → comment.
   - `guest_book.feature`: the quoted value "Jogn Doe" → "John Doe".
   - Verified absent from all twelve final result files.
2. **Suites defined in `suites.md`:** 18 suites. `status_code.feature`, which `suites.md` does not list,
   was placed in its own suite in every final run.
3. **29 files instead of 28.** `serve_coffee.feature` contained "Simple use" and "Buy last coffee" in
   the version 1 dataset. In the final runs it contains "Buy last coffee" only, and
   `serve_coffee_machine.feature` contains "Simple use". As a result, Uniqueness is assessed on 36
   scenarios instead of 38.
4. **Known remaining text difference:** `Data.xlsx` row 38 reads "the date is Tuesday" where the feature
   file reads "the date is Monday". This is the only one of the 50 rows whose text differs from the
   feature files. It does not affect any labelled attribute.

## 6. How to verify this document

- **Code:**
  - The final code of both skills is in the delivered `.skill` packages.
  - Each change ID appears in the skill's `references/CHANGES.md`.
  - Behaviour is in `questions.py` (every question, verbatim), `rules.py` (every rule), `plan.py` (what
    is asked, on which state), `aggregate.py` (verdicts) and `config.py` (every number).
- **Identical questions:** comparing the outputs of each question function between the two skills'
  `questions.py` shows byte-identical texts and labels.
- **Determinism of the plan:** running `prepare` twice under different `PYTHONHASHSEED` values gives
  byte-identical `calls.json`, `items.json` and `state.json` (Jev skill) and identical packets (LLM
  skill).
- **Run-level claims:** see `QABAGE_RUN_ANALYSIS.md` and `analysis/tables.md`, regenerated by
  `analysis/qabage_compare_runs.py` from the hashed files in `analysis/manifest.json`.
