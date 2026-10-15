# Outputs and interpretation

Both tools write `qabage.json` and `qabage.xlsx`. JSON is the structured assessment record; the workbook presents its measures and evidence. `render` can rebuild a workbook from a saved JSON without model calls.

## Units and aggregation

An **item** is one question or rule about a step, reference, scenario, scenario pair or term pair. A **verdict** is an attribute decision for one scenario. They have different denominators and cannot be counted interchangeably.

Most attribute verdicts are violated if any applicable supporting check finds a defect. Essentiality counts independently classified actions; Completeness's starting-state check considers establishing scenarios. A within-file duplicate affects the scenarios in that pair, while cross-file duplicate findings remain a sub-measure.

For attribute `a`, the feature ratio is `satisfied scenarios / assessed scenarios`. The tool's pooled results add counts across features, giving each assessed scenario equal weight. **n/a means no applicable assessment, not zero quality.** In particular, a one-scenario feature has no within-file Uniqueness pair.

The tools do not define a weighted composite quality score. “Scenarios with no QABAGE defect” counts scenarios with no detected violation. The Deininger analysis additionally computes an arithmetic **Overall** average for descriptive comparison; it is analysis-specific, has no human counterpart, and is not the framework's quality score.

## JSON navigation

| Top-level key | Contents |
| --- | --- |
| `run` | Scope, literal policy, NLP metadata, time and evaluator counts; hybrid outputs also include Jev usage/settings and mock status. |
| `features` | Feature paths, syntax/lint measures, steps, scenario verdicts/sub-measures and item evidence. |
| `suites` | Term inventory, checked synonym pairs/groups and cross-file duplicate information. |
| `summary` | Feature rows and pooled counts/ratios. |

Common item fields include `id`, `question`, `attribute`, `label`, `flagged` and `decided_by`, with targets appropriate to the check. Jev items retain probabilities, bands and successful/failed sample counts. Applicable LLM reviews retain labels and required reasons. Verdicts record `violated`, `confidence`, `low_confidence`, evaluator attribution and evidence IDs. Some evidence IDs refer to aggregated checks; inspect the associated scenario breakdown for the underlying items.

## Confidence and the warning marker

For Jev defect probability `p`, an item confidence is `max(p, 1−p)`. It is a model-derived quantity, **not measured accuracy or a calibrated probability that the verdict is correct**. Rule items have confidence 1.0 by convention; LLM review decisions do not receive a numeric confidence.

In the hybrid, a scenario's ⚠/`low_confidence` marker indicates that the final verdict depends on LLM resolution. For an ordinary any-defect violation, the marker appears when all supporting defects came from review; for a pass, any reviewed supporting decision can trigger it. Count/provider aggregation has its own dependency logic. A scenario can therefore include reviewed items without its violation carrying a marker if a decisive rule/Jev defect already establishes it. Role diagnostics separately use an uncertainty flag without LLM resolution.

The marker identifies review dependence. It does not report that a human reviewed or accepted the result.

## Workbook

| Sheet | What it presents |
| --- | --- |
| Summary | Feature attribute profiles, sub-measures and run information; hybrid usage includes Jev samples, margins, tokens, computed cost and time. |
| One sheet per feature | Syntax/lint measures, scenario verdicts, scenario/step breakdowns, duplicate pairs, references and starting states. |
| Terms sheets | Suite terms, directly checked pairs, synonym groups and non-preferred terms. |
| Method | Question text and configuration values. |

Workbook construction is deterministic code over result data. Re-rendering an old JSON does not reconstruct missing historical metadata, nor does it repair an incorrect evaluator label stored in that JSON.

## Historical provenance limitations

The conducted evaluations retain an evaluator-label bug: passing Ubiquity verdicts could be attributed to `jev` even in LLM-only runs. The source aggregators now derive attribution from recorded suite pair evaluators, or use `rule` when no pairs exist. The `.skill` snapshots and historical JSON/Excel exports retain the earlier state. This metadata error does not alter pass/fail scores and does not establish that Jev was called in an LLM-only run. Check run metadata and term-pair evidence.

LLM-only evaluation runs used the `defects` reason policy. Passing labels, diagnostic roles and `establishes` provider checks need not have prose reasons. The defensible traceability claim is that decisions retain rule evidence, Jev probability/band evidence, or LLM labels with reasons where the policy requires them. There is no historical explanation for every passing label.

The [Deininger report's provenance audit](https://github.com/itsNko/QA-BAdGE/blob/main/evaluation/Deininger_et_Slany_2026/analysis/evaluation.md#41-audit-of-provenance-retained-records-and-handoff) also reconciles diagnostic records, moot providers and a failed call sample. A failed sample does not mean an unanswered question when other samples succeeded.
