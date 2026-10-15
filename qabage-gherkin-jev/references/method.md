# Method: how each QABAGE attribute is assessed (version 2)

Source of the attributes: Wautelet et al., QABAGE (Sect. 4). Formal view: a scenario is
μ = ⟨c, e, o⟩ (context, event, set of outcomes); a feature file is S = {μ1 … μn}. What changed from
version 1, and the paper section behind each change, is in `CHANGES.md`.

## Contents
1. Principles
2. Attribute by attribute
3. How decisions and verdicts are made
4. Where the LLM is involved, and why
5. Deviations from the paper (to report)
6. Cost and time
7. Reproducibility and calibration

## 1. Principles

- **Code, then Jev, then the LLM.** Code decides exact facts on the official Cucumber parser's AST
  and on noun phrases from a pinned spaCy model; Jev decides bounded judgments; the LLM decides only
  what Jev leaves undecided.
- **Nothing generated decides which questions exist.** Every Jev call is planned by code in
  `prepare`, including the Ubiquity candidate pairs. No free text written by a model enters a Jev state.
- **Deterministic preprocessing.** spaCy 3.8.7 with `en_core_web_md` 3.8.0, pinned and checked by
  SHA-256, is deterministic on CPU. Term and reference extraction therefore do not depend on how a
  sentence is phrased, and give the same output every run. Precedent: Visual Narrator (Lucassen et al.,
  REJ 2017) extracts concepts from user stories with spaCy.
- **Repeated samples and a three-way band.** Jev's answers vary slightly between calls. Each call is
  sent `JEV_SAMPLES` times (default 3) and the mean probability decides: violated, correct, or
  undecided (section 3).
- **Minimal state per call.** Jev's accuracy drops when the state holds material the question does not
  need, so each call carries the smallest self-sufficient unit:
  - *background call:* feature header + Background;
  - *scenario call:* feature header + Background + one scenario;
  - *wording call:* the same, with literal values masked (literals excluded): jargon and imperative;
  - *pair call:* feature header + Background + two scenarios of one file;
  - *suite pair call:* both feature headers + two scenarios of different files of one suite;
  - *term call:* the steps that use each term, for a batch of candidate pairs.
- **One judgment per question, "yes" = defect.** Where the paper's definition needs a count (several
  actions in one event), Jev answers per step and code counts. The question that flagged a step tells
  the author what to fix without prose.
- **Examples in every question, adapted from the paper.** The paper's own examples are scenarios of the
  development set, so every example is adapted: a different domain, with the property that makes it a
  yes or a no preserved. Where the paper has no example of a property, a generic example is used and
  labelled "not from the paper" in the question text.
- **An `And` step is never a defect by itself.** It is Gherkin syntax; questions judge what a step
  states, never its keyword. No conjunction heuristic is used anywhere.
- **Literal values are data.** With `--literals exclude` (default), quoted values, `<placeholders>`
  and numbers are masked as ⟨value⟩ / ⟨n⟩ wherever wording or terminology is judged (jargon,
  imperative, Ubiquity terms, Completeness references). They are kept where the paper's definitions
  depend on them: Clarity (§4.5, the unstated value `"..."`) and Uniqueness (§4.1, μ1–μ3 differ only in
  values).

## 2. Attribute by attribute

### Integrity — each scenario has a context, an event and an outcome
- **Granularity:** scenario (verdict); step (role, diagnostic).
- **Code (the verdict):** context = own Given steps or the Background; event = When; outcome = Then;
  And/But inherit the stage of the previous step. The CASE tool had 0 FP / 0 FN here.
- **Jev, per step (Choice, diagnostic):** is the step actually context / event / outcome / none? A role
  that contradicts the keyword is a *keyword–role mismatch*. Sub-measure *semantic Integrity*:
  P(the scenario has an event) = 1 − Π(1 − P(step is event)), likewise for context and outcome. Never
  sent to the LLM; unsure roles are marked ⚠.

### Essentiality — each element of ⟨c, e, o⟩ is a single element, with no extra material
- **Paper (§4.2):** each element contains a single element; comments, references, descriptions of
  expected behaviour, steps and testing hints are moved elsewhere. The worked violation is an event
  written as nine When steps (field entries and a click), to be separated into distinct scenarios.
- **(a) extra material:** *code:* a `#` comment inside the scenario; *Jev, per step:* does the step add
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
- **Jev:**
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
    otherwise the pair goes to Jev (e.g. "published" vs "not your blog");
  - identical titles = same title.
- **Jev, every remaining pair (Choice):** `same` / `same_data_varies` / `distinct_context` /
  `different`. Violation when P(same) + P(same_data_varies) is in the violated band. `different`
  explicitly covers a different value producing a different or opposite outcome.
- **Jev, titles (Noul):** do the two titles name the same behaviour? A sub-measure.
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
  - *Jev* (`ungrounded_reference`) judges only what code could not ground: can a reader of this feature
    take it for granted as ordinary domain knowledge?
  - Outcomes are not searched: a Then step may name what the event produces (a page, a message).
- **(B) Starting states** of outcomes:
  - *Jev, per Then step* (`unstated_starting_state`): does the result only follow if something was
    already true before the event (a starting amount, count, balance or status) that no earlier step or
    the Background states? Adapted from the address-book example;
  - if so, and another scenario of the feature mentions the same thing in its outcome (code: shared
    head noun), *Jev* (`establishes`) asks whether that scenario's outcome establishes the state. The
    step is a violation unless some scenario does.
- **Not assessed:** feature-level coverage (all necessary scenarios), which needs ground truth.

### Clarity — written in a non-ambiguous manner
- **Code:** unstated values (`"..."`, TBD, TODO, xxx), unbound `<placeholders>`, cut-off steps and
  single-word fragments are vague (the paper's §4.5 example uses `"..."`); unmistakable technical tokens
  (HTTP verbs, CONSTANT_CASE / camelCase identifiers, script file names) are jargon. With literals
  excluded, a quoted value is data and is not matched as jargon.
- **Jev, per step:** *vague* (on the full text) and *jargon* (on the masked text).
- **Examples (adapted):** the §4.5 step with an unstated value (vague); μ1 (clear). The paper has no
  example of jargon.

### Focus — declarative, not imperative; the validated requirement is identifiable
- **Code:** unambiguous interface verbs (click, press, type into, "enters X into the Y field", …).
- **Jev:** per step, *imperative* (on the masked text); per scenario, *purpose unidentifiable*.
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
- **Jev, per candidate pair:** in the steps that use them, are the two terms names for the same
  business concept?
- **Verdict (code):** a scenario violates Ubiquity when it uses a term that Jev confirmed as a synonym
  of a term the suite uses more often (ties alphabetical). Only directly confirmed pairs count; groups
  of connected pairs are shown in the Terms sheet for reading, so one wrong pair cannot chain unrelated
  terms into one concept.
- **Limitations:** verbs (business actions) are not terms; a misspelt term ("cmment") is a term of its
  own, which Jev may confirm as a synonym of the correct one.

## 3. How decisions and verdicts are made

**One item** (one question about one step, reference, scenario, pair or term pair):
- Jev answers it `JEV_SAMPLES` times. p = mean probability of the defect (for a Choice question, the
  summed defect options of the mean probability vector).
- **Band** (margin m = `BAND_MARGIN[attribute]`, 0.15 by default):
  - violated: p ≥ 0.5 + m;
  - correct: p ≤ 0.5 − m;
  - undecided: otherwise, or when the samples fall on both sides of 0.5.
- Violated and correct are final. Undecided items, and items whose every sample failed, are decided by
  the LLM, with a one-sentence reason specific to the text, and flagged ⚠. `validate` rejects reasons
  shorter than five words and the same sentence used for more than three items. If only some samples
  fail, the others decide.
- The margin is one number for all attributes (`BAND_MARGIN_DEFAULT`, 0.15), changeable per run with
  `jev --margin` or `QABAGE_BAND_MARGIN`. `qabage.py margins` previews its effect on the number of
  items the LLM decides.
- Rule items are final, with confidence 1.0.

**One scenario verdict per attribute:**
- violated if any of its decisions is a defect; Essentiality (b) by count (two or more actions);
  Completeness (B) unless another scenario establishes the starting state;
- confidence: Jev's confidence max(p, 1 − p) of the strongest defect (violation) or of the weakest
  decision (pass); LLM decisions carry none;
- ⚠: the verdict depends on an LLM decision (for a violation, every defect behind it was decided by
  the LLM; for a pass, at least one decision was).

Feature values are the satisfied scenarios divided by the assessed scenarios. Suite and "ALL" values
pool scenarios (micro average).

## 4. Where the LLM is involved, and why

| Step | Why Jev cannot do it |
|---|---|
| Items Jev leaves undecided (all attributes except the diagnostic role) | Jev's averaged probability is near 0.5, or its samples disagree, so its answer is not a decision. The LLM decides with a reason, and the decision is flagged ⚠ so a human can review it. |
| Items whose Jev calls all failed | No answer exists; nothing is guessed. |

The LLM never re-reads a confident Jev answer, and never writes anything that changes which questions
are asked. In version 1, the LLM re-read confident Clarity flags and wrote the Ubiquity glossary; both
were the main sources of run-to-run variation and are removed (`CHANGES.md`, A3–A4).

## 5. Deviations from the paper (to report)

1. **Completeness:** feature-level coverage is not assessed (it needs ground truth). Scenario level is
   operationalised by (A) reference grounding and (B) starting states, the latter adapted from the
   paper's own feature-level address-book example.
2. **Uniqueness:** titles are checked within the feature file (the CASE tool checked them globally);
   semantically equal titles count; semantic duplicates are detected; duplicates across files of a suite
   are an added sub-measure, reported separately.
3. **Essentiality:** split into (a) extra material and (b) single event, counted per step in When and in
   Given; outcomes are not counted (the paper defines o as a set); Outline placeholders are not
   comments; the Background is not counted.
4. **Integrity:** the Background counts as context; step roles are a diagnostic sub-measure.
5. **Singularity:** a second When-Then block by rule; purpose judged per scenario (events) and per Then
   step (separate results, after the paper's decomposition); no conjunction heuristic.
6. **Clarity / Focus:** the paper's joint definition is split into vague + jargon (Clarity) and
   imperative + purpose identifiable (Focus).
7. **Ubiquity:** operationalised with code-extracted terms, code-generated candidate pairs and Jev
   verification; the preferred term is the most used one in the suite; the suite is defined by the
   evaluator.
8. **Literal values** are excluded from wording and terminology judgments by default (`--literals`).

## 6. Cost and time

Jev bills input only, at $0.042 per million tokens. Question text dominates the cost, not the state:
each question carries its definition and examples (~150–350 tokens).

A dry run on 19 feature files reconstructed from the paper's dataset (34 scenarios), literals excluded,
one file per suite:
- 119 calls and ~1,240 questions per sample, ~302k estimated input tokens per sample;
- three samples: ~910k tokens, about $0.04;
- `prepare` (parsing, linting, spaCy, planning): about 2.5–3 s (the first run after a reboot can take
  longer while the model is read from disk).

Each call stays under 24k estimated tokens (OpenRouter accepts 32k per request); larger batches are
split on the same state. Calls run 8 at a time, so samples add seconds of wall time. Real runs record
the usage Jev reports on the Summary sheet.

## 7. Reproducibility and calibration

- **Measure it, without labels.** Run the same files with the same settings several times and compare
  them with `qabage.py stability`: verdict differences per attribute, band changes and hard flips
  (violated in one run, correct in another) per question, the spread of Jev's mean probability, and how
  often LLM decisions agree across runs.
- **Set the band margin from it.** The report gives the smallest margin that would have prevented every
  observed hard flip. Set the margin above it (`jev --margin`, `QABAGE_BAND_MARGIN`, or `config.py`). Labelled data must not be used to set any threshold.
- **Then measure accuracy.** The paper's 50 scenarios with their manual labels give FP/FN per attribute
  for Integrity, Essentiality, Singularity and Uniqueness, comparable with the CASE tool's Table 2.
  Report accuracy together with the share of verdicts that depend on an LLM decision (⚠).
- Pin the Jev version (OpenRouter: `typesafe/jev-1.13`, the default; the model that answered is logged
  per run), because margins are set per version.
