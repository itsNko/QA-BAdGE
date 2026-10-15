# Attribute definitions and operationalization

The implementation follows the Oliveira/Wautelet lineage described in [References](References.md). A scenario is viewed as `μ = ⟨c, e, o⟩`: context, event and outcomes. The checks below operationalize those concepts; several are the tool authors' interpretations of informal definitions. The exact question text is in [`questions.py`](https://github.com/itsNko/QA-BAdGE/blob/main/qabage-gherkin-jev/scripts/questions.py), with rationale in [`references/method.md`](https://github.com/itsNko/QA-BAdGE/blob/main/qabage-gherkin-jev/references/method.md).

“Jev judgment” below means a bounded question answered by Jev, with applicable uncertainty resolved by the host LLM. The LLM-only arm asks the same semantic question directly to the host LLM.

## Integrity

**Construct:** the scenario contains context, an event and an outcome.

The main verdict is structural: code checks Given/When/Then stages, allowing Background to supply context and letting And/But inherit a stage. Separately, a semantic role question classifies each step as context/event/outcome/none. Keyword–role mismatches and semantic-presence estimates are diagnostic. They do not change the main Integrity verdict or go to LLM review in the hybrid.

This distinction matters: a structurally complete scenario can still use a keyword for a semantically inappropriate step. Parser validity is also reported separately.

## Essentiality

**Construct:** the scenario contains essential material and does not express several independent actions as one element.

- **(a) Extra material:** a rule catches `#` comments inside a scenario; per-step judgments identify commentary, references, hints or removable explanatory material.
- **(b) Action counts:** for two or more When steps, each is classified as an action of its own versus continuation/qualification/condition. Two or more actions violate the check. For two or more Given steps, two or more actions hidden in the context also violate it.

Several Given states are normal. An And keyword is not itself a defect. Then steps are not action-counted because the outcome is a set; independent results are assessed through Singularity. Background is not counted in Essentiality's action sub-measure. A scenario with one When has no applicable multi-When count; that sub-measure is n/a.

## Singularity

**Construct:** all parts of a scenario serve one purpose.

Code flags a When after a Then, representing a second action/result block. Semantic questions assess whether events trigger independent behaviors and whether Then steps assert independently verifiable results that could be separated with the same context/event. A detail of an already asserted result, such as its amount or count, is distinguished from a separate result.

**Illustrative distinction:** several setup actions for one behavior concern Essentiality; independently checking account creation and a separate display behavior can concern Singularity. The exact boundary depends on the question definition. The tool does not use a generic “contains and” heuristic.

## Uniqueness

**Construct:** no full or semantic duplicate scenario within a feature file.

Code detects identical scenario steps. It also detects data-only variation when differing outcome values echo differing Given/When inputs; otherwise semantic judgment is required. This avoids automatically equating success/failure scenarios merely because masking makes their text similar.

Remaining pairs receive one of four labels: `same`, `same_data_varies`, `distinct_context`, `different`. The first two count as duplicates. Title equivalence is a separate sub-measure. Cross-file duplicates are assessed only within the chosen suite and reported separately; they do not alter the main within-file verdict.

One-scenario files have no within-file pair and therefore no applicable main Uniqueness ratio. Pair caps can also make large-file coverage partial. A whole-scenario duplicate check is different from detecting repeated individual steps.

## Completeness

**Construct assessed here:** enough information exists to understand and follow a scenario. **Not assessed:** whether a feature covers all required behaviors, which needs external requirements.

Code flags an Outline placeholder lacking an Examples column. Scenario-level completeness is then split into two operationalizations:

**A — References.** Code extracts definite/possessive noun phrases and names in Given/When steps. It grounds references against earlier steps, Background, feature title/description, scenario title, or introductions in other scenarios of the feature, matching head-noun lemmas. Proper names can introduce themselves. Only references not grounded by code go to the semantic `ungrounded_reference` question, which considers ordinary domain knowledge. Then references are not searched because an outcome can introduce a newly produced object.

**B — Starting states.** Each Then is checked for an unstated prior amount, count, balance or status needed for its result. Where another scenario has a potentially relevant outcome, an `establishes` question checks whether it supplies that state. The missing-state finding is canceled when a provider establishes it. Provider checks that cannot matter after a confident parent decision are omitted from LLM review.

These are explicit interpretations, not a complete formal definition of textual completeness. Linguistic matching and domain-knowledge judgments can miss or overstate missing context.

## Clarity

**Construct:** unambiguous, understandable wording.

Rules catch unstated values such as `"..."`, TODO/TBD/xxx, unbound placeholders, cut-off steps and single-word fragments, plus configured technical-token patterns. Jev judges vagueness on full step text and jargon on the configured wording view. Literal masking prevents a quoted test value from automatically becoming terminology/jargon evidence.

Clarity and Focus can overlap. A UI or implementation detail can both obscure a business meaning and describe how to operate the interface. No rule or probability here is a validated general measure of readability.

## Focus

**Construct:** declarative expression of what is required, with an identifiable purpose.

Rules catch configured interface-operation wording, such as click, press or entering a value into a field. Semantic questions judge imperative wording per step and whether the validated requirement is identifiable per scenario. The wording check uses masked literals when exclusion is selected.

**Illustrative example:** “the user clicks the submit button” describes an operation; “the user submits the application” describes the intended action at a more declarative level. Domain context still matters.

## Ubiquity

**Construct:** consistent business terminology. This is exploratory; the source literature provides no fixed majority-term algorithm.

Code extracts lemmatized noun concepts from steps and scenario titles, including compound modifiers. Proper names and proper-noun modifiers are excluded. It builds eligible pairs within each suite, excluding pairs with the same head noun or co-occurring in a step. Above 300 pairs, vector neighbors restrict candidates.

Jev checks whether each candidate pair names the same business concept. A scenario violates Ubiquity when it uses a directly confirmed synonym whose preferred counterpart occurs more often in the suite; ties are alphabetical. Connected synonym groups are displayed for reading, but a transitive chain is not itself enough to flag a term. No model-generated glossary controls the candidate set.

**Illustrative example:** confirmed interchangeable “customer” and “client” can produce a vocabulary inconsistency when one is the less-used term. Frequency does not establish the professionally correct term. Verbs/business actions are not covered; candidate filters can miss synonyms; misspellings can become separate terms. Suite grouping materially affects the result.

## Shared boundaries

Literal exclusion masks quoted values, placeholders and numbers for wording/terminology checks. Clarity still sees full text for vagueness, and duplicate checks preserve value relationships. This is a selective policy, not deletion of every literal from all analysis.

The paper's CASE checker automated four attributes with simpler rules. This package extends coverage and changes operationalizations; it is not a faithful reimplementation of every CASE heuristic. The [Wautelet evaluation](Evaluation-Wautelet.md) explains why disagreement can reflect both detection errors and construct assignment differences.
