# Architecture of qabage-gherkin-jev

`qabage-gherkin-jev` is a Python assessment pipeline coordinated by an agent skill. The CLI parses specifications, plans and executes checks, validates structured review answers, aggregates verdicts and writes reports. The agent follows `SKILL.md` and supplies LLM decisions. Jev is an external bounded-question service, distinct from that host LLM.

## Data flow

```mermaid
flowchart TD
    A[Feature files + suite grouping + literal policy] --> B[prepare: parse, lint, linguistic analysis]
    B --> C[Deterministic rule decisions]
    B --> D[Code-generated semantic items and call states]
    D --> E[jev: repeated samples per call]
    E --> F[Mean probabilities and three-way bands]
    F --> G[Confident Jev decisions]
    F --> H[Applicable undecided or unanswered items]
    H --> I[Host LLM: label and specific reason]
    I --> J[validate: answer coverage, labels and reasons]
    C --> K[finalize: aggregate evidence into verdicts]
    G --> K
    J --> K
    K --> L[qabage.json]
    K --> M[qabage.xlsx]
```

Diagnostic role questions remain diagnostic even if uncertain. An `establishes` provider question is removed from LLM review when its parent is confidently judged to need no unstated starting state. These exceptions explain why undecided Jev items can outnumber items sent to the LLM.

## 1. Deterministic preparation

`qabage.py prepare` discovers `.feature` files, assigns suites and parses each file with `gherkin-official`. If the official parser rejects a file, `parse.py` retains the syntax errors and uses a tolerant parser to recover assessable text. Syntax validity and attribute verdicts remain separate: recovered text is not evidence that the file can execute.

The internal representation contains the feature title and description, Background, scenarios, steps, arguments, comments, line numbers and IDs. `And` and `But` inherit the preceding stage. Scenario Outlines are assessed as declarations; Examples rows are not expanded into separate executions.

`nlp.py` uses spaCy 3.8.7 with `en_core_web_md` 3.8.0 for noun phrases, lemmas and vectors. The model wheel is checksum-pinned. This gives a fixed extraction process under the same environment; it does not guarantee that extracted concepts are correct. `gherkin-lint` contributes lint counts and messages independently of QABAGE verdicts.

`rules.py` records checks that do not need a semantic model: missing structural parts, comments, chained When/Then blocks, certain duplicate cases, unresolved Outline columns, unmistakable vague fragments, technical tokens and interface-operation wording. It also grounds references through linguistic matching. [Attributes](Attributes.md) gives their exact scope.

## 2. A fixed semantic plan

`plan.py` decides which questions exist and constructs their states. `questions.py` holds definitions, answer labels and examples. The host LLM does not write the question inventory, choose Ubiquity candidates or construct a free-text glossary that controls later checks.

Calls use the context needed by the question:

| Call context | Content |
| --- | --- |
| Background | Feature header and Background |
| Scenario | Header, Background and one scenario |
| Wording | Scenario context with literal values masked where configured |
| Within-file pair | Header, Background and two scenarios |
| Cross-file pair | Both feature headers and two scenarios in the same suite |
| Term pairs | Extracted business terms and example steps using them |

Yes/no questions use Jev's `noul` type. Multiple-choice questions include roles, duplicate classifications and state establishment. For yes/no items, “yes” indicates a defect or a fact counted toward one. Examples are adapted from paper examples to a different domain; generic examples are identified in the source.

Within-file scenario pairs and cross-file suite pairs each have a 1,500-pair cap; above it, lexical similarity selects candidates. Ubiquity considers all eligible term pairs up to 300, otherwise each term's five nearest eligible neighbors by vector similarity. These caps limit coverage and should be reported for larger suites.

## 3. Jev execution and decisions

`jev_client.py` implements HTTP requests and response extraction. The checked-in OpenRouter route uses `/api/v1/systemone`, requesting `typesafe/jev-1.13`; the direct TypeSafe route requests `jev-1.13.0`. The returned model is logged. The evaluation recorded `typesafe/jev-1.13-20260917`. These are configured/recorded identifiers, not a promise of current endpoint availability.

`jev_run.py` runs each planned call three times by default, with eight concurrent workers, and records results in plan order. A call can contain several questions. **Calls, items/questions, samples and complete assessment runs are different units.**

For an item with successful sample defect probabilities `p₁ … pₙ`, `decide.py` calculates their mean `p`. Multiple-choice defect probability sums the designated violation options. With default margin `m = 0.15`:

| Condition, checked in this order | Band |
| --- | --- |
| Samples straddle 0.5: `min(pᵢ) < 0.5 ≤ max(pᵢ)` | Undecided, regardless of mean |
| Otherwise `p ≥ 0.65` | Violated |
| Otherwise `p ≤ 0.35` | Correct |
| Otherwise | Undecided |

Confident labels are final. If some samples fail, successful samples determine the band. If all fail, an applicable verdict-feeding item goes to the LLM. If most calls fail, the skill instructs the agent to stop and diagnose the service rather than converting the assessment into LLM-only work.

Role classification is diagnostic: it uses the mean option vector, a top confidence of 0.60 and a top-two gap of 0.15. Uncertainty is flagged without LLM routing. It does not override structural Integrity.

## 4. Host-LLM review

`packets.py` creates `packets/review.md` for applicable uncertain items. It includes definitions, allowed labels, item targets, Jev's leaning and samples, and deduplicated source texts. The agent writes `answers/review.json`, mapping each review ID to a label and a specific one-sentence reason. Identical steps may share one review item, mapped back to the underlying IDs.

`validate` checks required IDs, allowed labels and reasons. Reasons must contain at least five words, avoid generic stock text, and cannot repeat more than three times. This enforces answer format and minimum traceability; it does not prove correctness. The host agent performs the review itself under the skill instructions.

## 5. Aggregation and export

`aggregate.py` converts step, reference, pair and term decisions into scenario verdicts. Most checks use “any defect”; Essentiality action checks use a count; Completeness starting-state checks consider providers. Feature values divide satisfied by assessed scenarios. Suite/ALL results pool scenario counts. `excel.py` writes the workbook from result data; the model never edits cells.

`finalize` deletes the working directory by default. Use `--keep-work` for research runs to retain plans, call records, packets and answers. Starting `prepare` again at the same work path replaces that directory, so use distinct paths for independent repetitions.

## Module map

All paths are under [`qabage-gherkin-jev/scripts/`](https://github.com/itsNko/QA-BAdGE/tree/main/qabage-gherkin-jev/scripts).

| Module | Responsibility |
| --- | --- |
| `qabage.py` | CLI stages, work artifacts and run metadata |
| `env.py`, `env/` | Environment setup/check and dependency specifications |
| `parse.py`, `nlp.py` | Syntax recovery, literal views and linguistic extraction |
| `rules.py`, `terms.py` | Deterministic checks, terminology and candidate pairs |
| `questions.py`, `plan.py` | Semantic definitions and planned call states |
| `jev_client.py`, `jev_run.py`, `decide.py` | Transport, repeated execution, bands and routing |
| `packets.py` | Review packet, answer checks and applied decisions |
| `aggregate.py`, `excel.py` | Verdicts, measures and reports |
| `stability.py` | Repeated-run comparison and margin diagnostics |
| `config.py` | Sampling, bands, candidate caps, concurrency and cost constants |

The LLM tool has corresponding preparation, packet, aggregation and export modules, plus `question_types.py`, and no Jev execution layer. It asks semantic questions in feature/suite packets and requires reasons according to its configured policy. Removing Jev changes both the answering evaluator and question presentation; the comparison is not an isolated API substitution.
