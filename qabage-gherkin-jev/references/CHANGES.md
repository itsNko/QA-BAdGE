# Change log: version 2 (determinism and paper fidelity)

Frozen before the re-evaluation on the paper's 50 scenarios. Rule for every change: it is justified
by a sentence of the paper (Wautelet et al., QABAGE, Sect. 4) or by reproducibility, never by the
reviewers' labels. The labels are used only to measure. Section numbers refer to the paper.

## A. Reproducibility (no change to any definition)

| ID | Change | Reason |
|---|---|---|
| A1 | Every Jev call is sent `JEV_SAMPLES` times (default 3, `jev --samples N`); an item's probability is the mean of its samples (Choice: mean probability vector). | Jev's answers vary slightly between calls (observed spreads up to ~0.12 for one item). Averaging shrinks that jitter by about √N. |
| A2 | Three-way verdict per Jev item: **violated** if p ≥ 0.5 + m, **correct** if p ≤ 0.5 − m, **undecided** otherwise, or when the samples fall on both sides of 0.5. One margin m = 0.15 for every attribute (`BAND_MARGIN`). | A single cut at 0.5 turns jitter into flips. With m = 0.15 an item can move from violated to correct between runs only if its probability moves by 0.30, well above the observed jitter. The margin is set from jitter, not from labels; `qabage.py stability` measures it on repeated runs. |
| A3 | Confident Jev answers are final for every attribute. The LLM decides **only** undecided items and failed calls, for all eight attributes, always with a reason. Every LLM-decided item is flagged ⚠ for optional human review. The run is 100% automated. | The previous LLM re-reading of confident Clarity flags (p ≥ 0.7) re-rolled them per run with stock reasons (review pack A4). Removed: `CLARITY_LLM_THRESHOLD`, `LLM_REVIEW_UNCERTAIN`, `LLM_REVIEW_CLARITY_LEANING_NO`. |
| A4 | No free text written by the agent enters any Jev state or decides which questions exist. The LLM glossary and the `business_terms` injection are removed. | The free-text glossary was the largest single source of run-to-run change (review pack A1, A2). |
| A5 | Linguistic preprocessing with a pinned spaCy model (`en_core_web_md` 3.8.0, spaCy 3.8.7), run once in `prepare`. Deterministic on CPU. | Term and reference extraction must not depend on how a sentence is written, and must give the same output every run. Precedent in the QUS line: Visual Narrator (Lucassen et al., REJ 2017) parses user stories with spaCy. |
| A6 | `qabage.py stability run1.json run2.json ...` reports verdict flips, band changes and probability spreads across runs. | Reproducibility becomes a measured, reportable property. |

## B. Literal values (parameters)

| ID | Change | Paper anchor |
|---|---|---|
| B1 | `prepare --literals exclude` (default) masks quoted values, `<placeholders>` and numbers as ⟨value⟩ / ⟨n⟩ in the states for the **jargon** and **imperative** questions and in **Ubiquity** term extraction and **Completeness** reference extraction. `--literals include` keeps them (sensitivity analysis). | Values are data that the program receives or returns, not specification vocabulary. Literals are kept where the paper's own definitions depend on them: Clarity (§4.5, the unstated value `"..."` is the defect) and Uniqueness (§4.1, μ1–μ3 differ only in literal values). |

## C. Attribute changes

| ID | Attribute | Change | Paper anchor |
|---|---|---|---|
| C1 | Essentiality | The holistic `multi_element` question is replaced by per-step questions counted in code. **When:** `new_action` per When step (2+ When steps): does the step state an action of its own, or continue/qualify the previous one, or state a condition? Violated when two or more When steps are actions. **Given:** `given_action` per Given step (2+ Given steps): action or state? Violated when two or more are actions. An `And` step is never a defect by itself. | §4.2: each element of ⟨c, e, o⟩ is a single element; the extra material to move out includes "steps"; the worked violation is an event written as nine When steps (field entries and a click), to be separated. |
| C2 | Singularity | `multi_purpose_outcomes` is replaced by `separate_result` per Then step: does the step assert a result that could be verified in its own scenario with the same Given and When, independently of the results before it (or two such results itself)? Violated when any step does. `multi_purpose_events` and the second When-Then block rule stay. No conjunction heuristic. | §4.3: one purpose ρ for every element. The paper's worked fix splits "Then the customer should be created and the customer details should be displayed" into two scenarios with the same Given and When; that split is used as the operational test. The paper's own Table 2 attributes the conjunction heuristic's false positives to benign "and". |
| C3 | Uniqueness | (a) The `different` option now states that a different value producing a different or opposite outcome (accepted/rejected, valid/NOT valid) is not a duplicate. (b) The `same_data_varies` rule fires only if every Then literal that differs between the two scenarios echoes a literal that differs in their Given/When; otherwise the pair goes to Jev. | §4.1: a semantic duplicate reaches outcomes that are "identical or semantically equivalent"; opposite outcomes are neither. In μ1/μ2 the Then value echoes the When value ("Polish"/"Turkish"), which the refined rule keeps. |
| C4 | Uniqueness (suite) | New sub-measure: duplicates between scenarios of **different files of the same suite**, reported separately. The primary Uniqueness verdict stays within one feature file. | §4.1 defines Uniqueness "within a specific feature file"; the cross-file measure is an extension and is reported as one. |
| C5 | Completeness | `dangling_reference`, `starts_before_other_ends`, `outcome_after_other_outcome` and the missing-step rule are replaced by two checks. **(A) references:** code extracts every definite reference (the/this/possessive noun phrase, or a proper name) and grounds it, in order, in an earlier step of the scenario, the Background, the feature title or description, the scenario title, or an indefinite introduction in another scenario of the feature. Only references code cannot ground go to Jev (`ungrounded_reference`: can a reader take it for granted as domain knowledge?). **(B) starting states:** per Then step, Jev (`unstated_starting_state`): does the result depend on a starting amount, count or status that no earlier step or the Background states? If so, and another scenario of the feature mentions the same thing in its outcome, Jev (`establishes`) asks whether that scenario's outcome establishes the state. Undefined Outline placeholders stay a rule. | §4.4: a scenario is complete iff "all the information needed to understand and follow the steps consecutively" is available; the address-book example is incomplete unless the feature contains a scenario that creates the address book first. Feature-level coverage (all necessary scenarios) stays out of scope: it needs ground truth. |
| C6 | Clarity | No LLM re-reading of confident flags (A3); the jargon question no longer receives `business_terms` (A4); jargon is judged on the masked text (B1). | §4.5 unchanged. |
| C7 | Focus | `imperative` is judged on the masked text (B1). | §4.5 unchanged. |
| C8 | Ubiquity | Deterministic glossary. Terms = noun phrases (compound modifiers + head noun, lemmatised) extracted by spaCy from steps and scenario titles; proper names are excluded (they designate individuals, not concepts). Candidate pairs = every pair of terms in the suite with different head nouns that never occur in the same step; above `TERM_PAIRS_EXHAUSTIVE_MAX` pairs, each term keeps its `TERM_NEIGHBOURS` nearest terms by word-vector similarity. Jev judges every candidate. A scenario violates Ubiquity when it uses a term that Jev confirmed as a synonym of a term the suite uses more often (ties alphabetical). Verdicts use directly confirmed pairs only; groups of connected pairs are shown for reading, so one wrong pair cannot chain unrelated terms into one concept. | §4.6: "consistent use of business terms". Terms as noun phrases follows terminology practice (terms designate concepts; ISO 704) and Visual Narrator's concept extraction. Near-synonym candidates by semantic similarity follow Dalpiaz et al. (IST 2019). Synonyms substitute for each other rather than co-occur (paradigmatic relation), hence the co-occurrence filter. The majority rule for the preferred term is our operationalisation; the paper gives none. |

## D. Unchanged

Integrity verdict (rule, CASE 0 FP / 0 FN); role sub-measure (diagnostic only, never routed to the
LLM); extra material (`extraneous`) and `#` comments; vagueness rules (`"..."`, TBD, unbound
placeholders, fragments); jargon and imperative rules; titles check; scenario-level aggregation
(a scenario violates an attribute if any of its decisions is a defect).

## E. Not changed, on purpose

- Quoted expected messages are **not** added to Essentiality (review pack C3). An expected message in
  a Then is the outcome itself, not extra material (§4.2), and the pattern is not reproducible from the
  labels (16 of 20 scenarios with a quoted Then are marked essential). Placeholder text such as
  `"..."` is a Clarity defect (§4.5) and is already caught there.
- Several actions in When stay under Essentiality, not Singularity (§4.2 example), even where the
  reviewers' columns put them under Singularity.

## F. Version 2.1 (after the first run on the paper's 50 scenarios)

Same rule: bugs and determinism, never the reviewers' labels.

| ID | Change | Reason |
|---|---|---|
| F1 | Completeness (A): a proper name is grounded by its own first mention. | Bug: the code did not do what its docstring said, so `Sally`, `John` and `Gavel` were sent to Jev as if the reader had to know them beforehand. §4.4: a name in a step tells the reader who is meant; the information needed to follow the step is present. |
| F2 | The mask token no longer appears in the reference text shown to Jev and the LLM ("the LITERAL icon" is now "the icon"). | Bug in the preprocessing: the token leaked into a question. |
| F3 | Every LLM decision needs a specific one-sentence reason (at least five words; the same sentence for at most three items). The stock reason codes are removed. | In run 1, 92% of the LLM's reasons were one of the stock codes, so a human reviewer could not check them. The review packet also states that an undecided item is as likely to be a defect as not. |
| F4 | The band margin can be changed without editing code: `QABAGE_BAND_MARGIN`, `jev --margin M` or `--margin Attribute=M`; the margins used are saved with the run and used at finalize. New `qabage.py margins` previews, label-free, how many items each margin would send to the LLM. | Run 1: Jev's sample spread had median 0.01 and max 0.18, so the margin trades LLM workload against flip protection and should be easy to set from the stability report. |

Not changed: the Completeness questions (A) and (B), pending discussion; the Ubiquity treatment of
misspellings (the data will be fixed instead).
