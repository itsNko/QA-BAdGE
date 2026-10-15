# Method: how each QABAGE attribute is assessed (version 2, LLM judge)

Source of the attributes: Wautelet et al., QABAGE (Sect. 4). Formal view: a scenario is
μ = ⟨c, e, o⟩ (context, event, set of outcomes); a feature file is S = {μ1 … μn}. What changed from
version 1, and the paper section behind each change, is in `CHANGES.md`.

This skill is the LLM-only counterpart of `qabage-gherkin-jev`. Parsing, linguistic preprocessing,
rules, planning, the questions (word for word) and aggregation are the same code; the only difference
is the judge. Here the LLM running the skill answers every question that code cannot decide; in
`qabage-gherkin-jev`, Jev answers them and the LLM decides only what Jev leaves undecided.

## Contents
1. Principles
2. Attribute by attribute
3. How decisions and verdicts are made
4. Where the LLM is involved
5. Deviations from the paper (to report)
6. Cost and time
7. Reproducibility and comparison with qabage-gherkin-jev

## 1. Principles

- **Code, then the LLM.** Code decides exact facts on the official Cucumber parser's AST and on noun
  phrases from a pinned spaCy model; the LLM decides every bounded judgment.
- **Nothing generated decides which questions exist.** Every question is planned by code in
  `prepare`, including the Ubiquity candidate pairs. No free text written by a model enters a question
  or a state (version 1 had the LLM write a glossary first; that step is gone).
- **Deterministic preprocessing.** spaCy 3.8.7 with `en_core_web_md` 3.8.0, pinned and checked by
  SHA-256, is deterministic on CPU, so term and reference extraction do not depend on how a sentence is
  phrased and give the same output every run. Precedent: Visual Narrator (Lucassen et al., REJ 2017).
- **Minimal state per question, shown once.** Each question is judged on the smallest self-sufficient
  unit (feature header + Background + scenario; two scenarios for a pair; the steps using each term for
  a term pair). The packets show each definition and each scenario once, and every item as one line.
- **One judgment per question, "yes" = defect.** Where the paper's definition needs a count (several
  actions in one event), the LLM answers per step and code counts.
- **Examples in every question, adapted from the paper.** The paper's own examples are scenarios of the
  development set, so every example is adapted: a different domain, with the property that makes it a
  yes or a no preserved. Where the paper has no example of a property, a generic example is used and
  labelled "not from the paper" in the question text.
- **An `And` step is never a defect by itself.** It is Gherkin syntax; questions judge what a step
  states, never its keyword. No conjunction heuristic is used anywhere.
- **Literal values are data.** With `--literals exclude` (default), quoted values, `<placeholders>`
  and numbers are masked as ⟨value⟩ / ⟨n⟩ wherever wording or terminology is judged (jargon and
  imperative are asked on the scenario's "wording view"; Ubiquity terms and Completeness references
  are extracted without them). They are kept where the paper's definitions depend on them: Clarity
  (§4.5, the unstated value `"..."`) and Uniqueness (§4.1, μ1–μ3 differ only in values).
- **Checkable reasons.** Every label that marks a defect (or counts toward one) carries one specific
  sentence about the text, so a human reviewer can check it. `config.REASONS = "all"` requires a reason
  for every label.

## 2. Attribute by attribute

### Integrity — each scenario has a context, an event and an outcome
- **Granularity:** scenario (verdict); step (role, diagnostic).
- **Code (the verdict):** context = own Given steps or the Background; event = When; outcome = Then;
  And/But inherit the stage of the previous step. The CASE tool had 0 FP / 0 FN here.
- **LLM, per step (Choice, diagnostic):** is the step actually context / event / outcome / none? A role
  that contradicts the keyword is a *keyword–role mismatch*. Sub-measure *semantic Integrity*: a part
  (context, event, outcome) is present when at least one step's role label is that part.

### Essentiality — each element of ⟨c, e, o⟩ is a single element, with no extra material
- **Paper (§4.2):** each element contains a single element; comments, references, descriptions of
  expected behaviour, steps and testing hints are moved elsewhere. The worked violation is an event
  written as nine When steps (field entries and a click), to be separated into distinct scenarios.
- **(a) extra material:** *code:* a `#` comment inside the scenario; *LLM, per step:* does the step add
  a comment, reference, description of expected behaviour, extra step or testing hint to what it
  states? `<n>` Outline placeholders are never comments.
- **(b) single event, per step and counted in code:**
  - *When (2+ steps):* `new_action` per When step: does it state an action of its own, or continue /
    qualify the previous action, or state a condition? Violated when two or more are actions.
  - *Given (2+ steps):* `given_action` per Given step: action or state? Violated when two or more are
    actions (events hidden in the context).
  - *Then:* not counted. The paper defines o as a *set* of outcomes; whether they serve one purpose is
    Singularity.
- **Examples (adapted):** the nine-action sign-up event, moved to a library-card domain (yes); a step
  qualifying the previous action (generic, no).

### Singularity — every element serves one purpose
- **Paper (§4.3):** each element is associated with the same purpose ρ. The worked fix splits a
  scenario whose outcome checks "the customer should be created and the customer details should be
  displayed", followed by a second When–Then block, into three scenarios; the first two share the same
  Given and When and differ only in the outcome.
- **Code:** a When after a Then (a second When-Then block) is a violation.
- **LLM:**
  - *multi-purpose events* (per scenario with a When): does the event trigger more than one
    independent behaviour?
  - *separate result* (per Then step): does the step assert a result that could be verified in a
    scenario of its own with the same Given and When, independently of the results before it, or two
    such results itself? This is the paper's decomposition used as the operational test. A detail of a
    result already asserted (its value, amount, count) is not a separate result.
- Several When steps that build one behaviour are Essentiality's concern, not Singularity's.

### Uniqueness — no full or semantic duplicate within the feature file
- **Paper (§4.1):** within a feature file; a semantic duplicate reaches an identical or semantically
  equivalent outcome; μ1–μ3 are duplicates (only values differ), μ4 is not (extra precondition).
- **Code:**
  - identical steps = `same`;
  - identical once literal values are abstracted = `same_data_varies`, **only if** every Then value that
    differs echoes a Given/When value that differs (μ1/μ2: the language set is the language expected);
    otherwise the pair goes to the LLM (e.g. "published" vs "not your blog");
  - identical titles = same title.
- **LLM, every remaining pair (Choice):** `same` / `same_data_varies` / `distinct_context` /
  `different`. Violation when the label is `same` or `same_data_varies`. `different`
  explicitly covers a different value producing a different or opposite outcome.
- **LLM, titles (yes/no):** do the two titles name the same behaviour? A sub-measure.
- **Across files of a suite (sub-measure, extension):** the same duplicate question on pairs of
  scenarios from different files of one suite (the evaluator defines the suites). Reported separately;
  it never changes the paper's within-file verdict.

### Completeness — all information needed to follow the steps is available (scenario level)
- **Paper (§4.4):** scenario level: all the information needed to understand and follow the steps
  consecutively is available. The address-book example ("the Address Book is running", "I add a new
  person", "contains '1' person") is incomplete unless the feature also contains a scenario that
  creates the address book first.
- **Code:** an Outline placeholder with no Examples column is a violation.
- **(A) References** in context and event (Given and When steps):
  - *code* lists every definite noun phrase (the/this/that/these/those, or a possessive) and every proper
    name, and grounds it, in order, in: an earlier step of the scenario, the Background, the feature
    title, the feature description, the scenario title, or another scenario of the feature that
    introduces it (an indefinite mention, or a name in one of its Given steps). Matching is on the head
    noun's lemma. A proper name is introduced by its own first mention ("Sally is a support user" tells
    the reader who Sally is), so a name needs no earlier step; a definite description ("the post") does.
    A grounded reference is recorded with its source;
  - *LLM* (`ungrounded_reference`) judges only what code could not ground: can a reader of this feature
    take it for granted as ordinary domain knowledge?
  - Outcomes are not searched: a Then step may name what the event produces (a page, a message).
- **(B) Starting states** of outcomes:
  - *LLM, per Then step* (`unstated_starting_state`): does the result only follow if something was
    already true before the event (a starting amount, count, balance or status) that no earlier step or
    the Background states? Adapted from the address-book example;
  - if so, and another scenario of the feature mentions the same thing in its outcome (code: shared
    head noun), *LLM* (`establishes`) asks whether that scenario's outcome establishes the state. The
    step is a violation unless some scenario does.
- **Not assessed:** feature-level coverage (all necessary scenarios), which needs ground truth.

### Clarity — written in a non-ambiguous manner
- **Code:** unstated values (`"..."`, TBD, TODO, xxx), unbound `<placeholders>`, cut-off steps and
  single-word fragments are vague (the paper's §4.5 example uses `"..."`); unmistakable technical tokens
  (HTTP verbs, CONSTANT_CASE / camelCase identifiers, script file names) are jargon. With literals
  excluded, a quoted value is data and is not matched as jargon.
- **LLM, per step:** *vague* (on the full text) and *jargon* (on the masked text).
- **Examples (adapted):** the §4.5 step with an unstated value (vague); μ1 (clear). The paper has no
  example of jargon.

### Focus — declarative, not imperative; the validated requirement is identifiable
- **Code:** unambiguous interface verbs (click, press, type into, "enters X into the Y field", …).
- **LLM:** per step, *imperative* (on the masked text); per scenario, *purpose unidentifiable*.
- Overlap with Clarity is intended: the paper's §4.5 example violates both.

### Ubiquity — consistent use of business terms
- **Paper (§4.6):** consistent use of business terms; no example, and the paper doubts it can be
  formalized. Report it with that caveat.
- **Terms (code):** noun phrases from spaCy, as compound modifiers + head noun, lemmatised ("the test
  servers" → "test server"), from steps and scenario titles of the suite. Proper names designate
  individuals, not concepts, and are excluded, as are proper-noun modifiers. With literals excluded,
  words inside quoted values are not terms.
- **Candidate pairs (code):** every pair of terms of the suite, except pairs with the same head noun
  (one is the other or a kind of it) and pairs that occur in the same step (synonyms substitute for each
  other; they do not name two things side by side). Above `TERM_PAIRS_EXHAUSTIVE_MAX` pairs, each term
  keeps its `TERM_NEIGHBOURS` nearest terms by word-vector cosine, as in near-synonym detection for
  requirements (Dalpiaz et al., IST 2019).
- **LLM, per candidate pair:** in the steps that use them, are the two terms names for the same
  business concept?
- **Verdict (code):** a scenario violates Ubiquity when it uses a term that the LLM confirmed as a synonym
  of a term the suite uses more often (ties alphabetical). Only directly confirmed pairs count; groups
  of connected pairs are shown in the Terms sheet for reading, so one wrong pair cannot chain unrelated
  terms into one concept.
- **Limitations:** verbs (business actions) are not terms; a misspelt term ("cmment") is a term of its
  own, which the LLM may confirm as a synonym of the correct one.

## 3. How decisions and verdicts are made

**One item** (one question about one step, reference, scenario, pair or term pair):
- the LLM's label is final (decided_by "llm"); there is no probability, no band and no ⚠;
- a defect label needs a reason: one sentence of at least five words, and the same sentence may be
  used for at most three items in the run (`validate` rejects the rest);
- rule items are final, with confidence 1.0.

**One scenario verdict per attribute:**
- violated if any of its decisions is a defect; Essentiality (b) by count (two or more actions);
  Completeness (B) unless another scenario establishes the starting state;
- verdicts carry no confidence (the LLM gives none).

Feature values are the satisfied scenarios divided by the assessed scenarios. Suite and "ALL" values
pool scenarios (micro average).

## 4. Where the LLM is involved

Everywhere code cannot decide: every step role (diagnostic), extra material, actions per step, purposes
of events and results, duplicate pairs and titles, references code could not ground, starting states and
their providers, vagueness, jargon, imperative steps, identifiable purpose, and every candidate term pair.
It never writes anything that changes which questions are asked.

## 5. Deviations from the paper (to report)

Identical to `qabage-gherkin-jev`:
1. **Completeness:** feature-level coverage is not assessed (it needs ground truth). Scenario level is
   operationalised by (A) reference grounding and (B) starting states, the latter adapted from the
   paper's own feature-level address-book example.
2. **Uniqueness:** titles are checked within the feature file; semantically equal titles count;
   semantic duplicates are detected; duplicates across files of a suite are an added sub-measure,
   reported separately.
3. **Essentiality:** split into (a) extra material and (b) single event, counted per step in When and in
   Given; outcomes are not counted (the paper defines o as a set); Outline placeholders are not
   comments; the Background is not counted.
4. **Integrity:** the Background counts as context; step roles are a diagnostic sub-measure.
5. **Singularity:** a second When-Then block by rule; purpose judged per scenario (events) and per Then
   step (separate results, after the paper's decomposition); no conjunction heuristic.
6. **Clarity / Focus:** the paper's joint definition is split into vague + jargon (Clarity) and
   imperative + purpose identifiable (Focus).
7. **Ubiquity:** operationalised with code-extracted terms, code-generated candidate pairs and LLM
   verification; the preferred term is the most used one in the suite; the suite is defined by the
   evaluator.
8. **Literal values** are excluded from wording and terminology judgments by default (`--literals`).

## 6. Cost and time

The cost is the agent's: it reads every packet once and writes one answer file per packet. A dry run on
19 feature files reconstructed from the paper's dataset (34 scenarios, 5 suites): 1,425 questions in 24
packets, about 350 kB of packet text. `prepare` takes a few seconds (including the spaCy model). Report
the agent's own token, cost and time figures per run; the skill cannot see them.

## 7. Reproducibility and comparison with qabage-gherkin-jev

- **Measure it, without labels.** Run the same files with the same settings several times and compare
  them with `qabage.py stability`: verdict differences per attribute and label differences per question.
- **Compare the two judges fairly.** Use the same files, suites and `--literals` setting in both skills:
  the questions, rules and aggregation are identical, so differences come from the judge alone. The
  stability report has the same first section in both skills.
- **Then measure accuracy.** The paper's 50 scenarios with their manual labels give FP/FN per attribute
  for Integrity, Essentiality, Singularity and Uniqueness, comparable with the CASE tool's Table 2.
