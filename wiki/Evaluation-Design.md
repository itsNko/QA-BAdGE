# Conducted evaluation: design and measures

The package retains two evaluations of the same assessment approach. Each crosses **three answering LLMs × two tools × three repetitions**, giving 18 complete runs per corpus and 36 overall. “Jev” denotes the final hybrid output after rules, Jev and applicable LLM resolution. “LLM-only” retains rules and uses the host LLM for semantic items.

## Corpora and controls

| Property | Wautelet corpus | Deininger sample |
| --- | --- | --- |
| Retained directory | `evaluation/Wautelet_et_al._2023/` | `evaluation/Deininger_et_Slany_2026/` |
| Input | Corrected version of the original paper's scenarios | Selected generated Gherkin from the human-calibration population |
| Features / scenarios | 29 / 50 | 9 / 50 |
| Suite configuration | 18 groups; `status_code.feature` alone | Each file is its own suite |
| Literal policy | Exclude | Exclude |
| Main human reference | Reviewer workbook, four attributes | Two reviewers' whole-file ratings; partial Clarity/Singularity correspondence |
| Primary aggregation in report | Pooled scenario counts | Equal weighting of nine feature profiles; pooled alternatives also shown |

The answering models are recorded as **GPT Sol 6.1**, **DeepSeek v4.1 Flash** and **QWen 3.8 Next (125B)**. High effort is reported for the Deininger setups. In Wautelet, effort is reported as high except that the DeepSeek hybrid transcripts do not record it. DeepSeek runs used Claude Code, GPT runs Codex, and QWen runs local inference on an NVIDIA DGX Spark; harness/hardware differences limit timing comparisons. The original DeepSeek/GPT runs were made on 6 October 2026 for Wautelet, with QWen on 13 October; Deininger transcripts are dated 14 October.

Hybrid settings are three Jev samples per planned call, a band margin of 0.15, and the recorded Jev version `typesafe/jev-1.13-20260917`. NLP is spaCy 3.8.7 with `en_core_web_md` 3.8.0. An internal three-sample Jev judgment is not one of the study's three independent complete repetitions.

## Evaluation questions

The reports examine repeat stability, sensitivity to answering-model choice, differences between the hybrid and LLM-only tool, resource use, and agreement with available human references. These questions require different units:

| Measure | Interpretation |
| --- | --- |
| Scenario pass rate | Percentage satisfying an attribute among applicable scenarios; a quality judgment, not accuracy. |
| Changing verdicts | Scenario/attribute decisions with non-unanimous labels among three runs. |
| Majority differences | Different labels after each setup takes a 2-of-3 majority. |
| Judged-item differences | Disagreement on bounded semantic questions; different denominator from scenario verdicts. |
| Jev probability spread / bands | Variation before host-LLM resolution. |
| FP/FN against reviewers | Disagreement under a specific human labeling scheme; requires matching constructs and units. |
| Spearman ρ | Rank association over matched file profiles. |
| ICC(A,1) | Absolute agreement over matched profiles, using a two-way ANOVA single-measurement formula. |
| Fleiss κ / weighted Cohen κ | Chance-adjusted agreement for repeated nominal labels / ordinal ratings respectively. |

ICC in the Deininger report is numerically the ICC(2,1) formula, but the named models are a fixed comparison set. A consensus profile is one measurement; this is not ICC(A,3). High agreement can reflect shared rules and the shared Jev service. Constant profiles can agree exactly while a correlation or ICC is undefined.

## Evidence boundaries

The Wautelet scenarios were available during tool development. The redesign record requires changes to be justified by definitions, bugs or repeatability rather than reviewer labels, but this is still not an untouched evaluation corpus. Versions 1 and 2.1 also used different data/scope settings, so their numbers cannot isolate a version effect.

Deininger's human scores were collected with a different rubric and a whole-file 1–5 scale. They are not scenario-level defect annotations for all eight attributes. Completeness in that rubric means source-behavior coverage, whereas this tool checks internal references and starting states. The reports do not equate them.

Three repetitions provide descriptive evidence rather than a guarantee of determinism. The Deininger bootstrap intervals describe a nine-file sample with ties; they do not turn it into a large validation set. No universal superiority, significance claim across all models, or demonstrated reduction in maintenance effort follows from these evaluations.

Read the [Wautelet findings](Evaluation-Wautelet.md) and [Deininger findings](Evaluation-Deininger.md) separately before combining conclusions.
