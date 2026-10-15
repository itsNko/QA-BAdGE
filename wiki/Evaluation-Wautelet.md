# Wautelet corpus evaluation

This evaluation compares 18 runs on 50 scenarios in 29 feature files, using 18 suite groups and excluded literals. The authoritative narrative is [`QABAGE_RUN_ANALYSIS.md`](https://github.com/itsNko/QA-BAdGE/blob/main/evaluation/Wautelet_et_al._2023/analysis/QABAGE_RUN_ANALYSIS.md); generated [`tables.md`](https://github.com/itsNko/QA-BAdGE/blob/main/evaluation/Wautelet_et_al._2023/analysis/tables.md) and `metrics.json` contain the detailed calculations.

## Input history

The corpus derives from the [Wautelet supporting data](https://data.mendeley.com/datasets/4bcd94yh6r/1). The retained version includes author spelling corrections, a split of two coffee scenarios into separate files, and suite grouping documented in `suites.md` plus a standalone status-code group. The split reduces scenarios eligible for within-file Uniqueness from 38 in the earlier version to 36. One workbook row says Tuesday where the feature says Monday; the change record states that the difference does not affect labeled attributes.

[`QABAGE_SKILL_CHANGES.md`](https://github.com/itsNko/QA-BAdGE/blob/main/evaluation/Wautelet_et_al._2023/analysis/QABAGE_SKILL_CHANGES.md) distinguishes corpus changes from skill changes. It explains the redesign from one-sample/global judgments and a model-written glossary to fixed linguistic extraction, repeated samples, bounded per-step checks and uncertain-item review. Final runs are described as version 2.1. Do not interpret its version-1 comparison as a controlled comparison on identical inputs.

Every final run contains the same **2,055 planned items**: 176 rule items and 1,879 semantic items, including 203 diagnostic role items. Excluding roles leaves 1,676 judged items for the report's semantic disagreement comparisons. There are 400 scenario/attribute positions per run; not all are applicable to every attribute.

## Repeat stability and model dependence

A changing verdict is one position with different labels across three runs, not the number of errors against reviewers.

| Answering LLM | LLM-only changing verdicts / 400 | Hybrid changing verdicts / 400 |
| --- | ---: | ---: |
| DeepSeek | 16 | 6 |
| GPT Sol | 20 | 5 |
| QWen | 36 | 11 |

Across all nine runs per tool, 379/400 hybrid positions are unanimous, compared with 336/400 LLM-only positions (T3). Between-model majority differences range from **6–10/400** for the hybrid and **18–29/400** for LLM-only (T4). Remaining hybrid differences concentrate in Completeness and Clarity.

This supports improved observed repeatability on this corpus. It does not show that stricter or more consistent labels are more accurate.

## Attribute profiles and Jev's contribution

Integrity is fixed at 92% satisfaction in every run. Hybrid Completeness means range from 56.0% to 65.3% across answering models, versus 77.3%–92.7% in LLM-only. QWen has the lowest Clarity mean in both arms. T1/T2 report the full attribute/sub-measure profiles.

The hybrid is stricter on 53–58 of roughly 60 differing semantic items per model (T5). Against a common reference formed from mean Jev probabilities across nine hybrid runs, LLM-only assigns “no defect” to 25.2%–31.6% of confidently violated items. **Jev zones are an internal comparison reference, not ground truth** (T6/T7).

Median per-item Jev probability spread across nine hybrid runs is 0.010, with maximum 0.137. Every varying final item involves LLM resolution in at least one run. The default 0.15 margin exceeds the largest observed direct violated/correct flip threshold of 0.060; this is a stability diagnostic rather than calibration against independent labels (T9).

The host LLM resolves 150–159 items per hybrid run, roughly 8–9% of the 1,676 non-diagnostic semantic items. Between 52 and 57 scenario verdicts carry the review-dependence marker, of which 22–23 concern Completeness (T8). Item count and marked-verdict count measure different things.

## Agreement with the reviewer workbook

`analysis/inputs/Data.xlsx` labels Integrity, Essentiality, Singularity and Uniqueness. Reviewer rows are matched to scenarios by title/body similarity; all 50 reach at least 0.98. T10/T12 and the appendix mapping retain the details.

| Attribute | Hybrid agreement | Relevant limitation |
| --- | --- | --- |
| Integrity | 50/50 in every run; 0 FP, 0 FN | Structural verdict; semantic role diagnostics are separate. |
| Essentiality | 35/50 in every run; 11 FP, 4 FN | Several multi-action cases are assigned differently by the reviewer scheme. |
| Singularity | 31–33/50 | False negatives remain substantial; conjunction-based labels differ from the implemented decomposition. |
| Uniqueness | 28/36; 0 FP, 8 FN in every hybrid run | Within-file denominator excludes single-scenario files. Cross-file findings do not change this verdict. |

The analysis reports that reviewers assigned some conjunction-heavy multi-action cases to Singularity, whereas the tool's action-count interpretation assigns them to Essentiality. Counts therefore mix detection errors with construct mismatch. This does not justify discarding disagreements or claiming superiority to the CASE tool. The workbook provides no external labels for Completeness, Clarity, Focus or Ubiquity.

## Resource use

Each hybrid run records 654 Jev call samples, 1,486,932 input tokens and a computed Jev charge of **$0.062451**, with Jev wall time around 29–32 seconds. The report's DeepSeek agent usage comes from author-supplied harness figures: mean input/output/cache-read totals are 16.338M tokens for LLM-only and 890.1k for hybrid, a factor of 18.4. Those aggregate counters and fallback dollar estimates are not verified provider bills.

GPT agent usage was not measured in this corpus. QWen inference ran locally on an NVIDIA DGX Spark with €0 direct inference charge as reported by the study; dollar figures in its exports are price estimates. Three QWen runs per setup ran in parallel, so session durations overlap and reflect contention. Energy, hardware depreciation and experiment-wide elapsed cost were not measured. Jev remains a separate service charge. T16 and report section 2.9 preserve per-run provenance.

## Reading the retained Markdown

| Document | How to use it |
| --- | --- |
| `QABAGE_RUN_ANALYSIS.md` | Main design, findings, reference comparison, costs and threats to validity. |
| `tables.md` | T0 controls; T1–T2 profiles; T3–T5 stability/model/tool comparisons; T6–T9 Jev/reference zones and review work; T10–T12 reviewer/reason/pair details; T13–T16 QWen detail. |
| `QABAGE_SKILL_CHANGES.md` | Method/version rationale and corpus modifications, not an extra independent evaluation. |
| `super-summary.md` | Concise interpretation; causal claims about the source of ambiguity should be read as discussion, not experimentally isolated causes. |

The manifest hashes identify all 18 run JSONs and the reviewer workbook. [Reproduction commands](Reproducing-the-Analyses.md) regenerate tables and metrics; the narrative itself is not generated by the comparison script.
