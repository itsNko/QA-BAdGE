# Deininger and Slany sample evaluation

The [generated report](https://github.com/itsNko/QA-BAdGE/blob/main/evaluation/Deininger_et_Slany_2026/analysis/evaluation.md) analyzes 18 runs on **nine generated feature files containing 50 scenario declarations**. It compares repeat stability, agreement across answering models, resource use, Jev routing and partially corresponding human ratings. The source population comes from the [Deininger and Slany replication package](https://zenodo.org/records/22653864).

## Sampling and reference inputs

The archived sampler selects one whole file per source item, with three files each from requirements, user stories and RFPs. It chooses the smallest feasible total between the target 50 and target plus five, then draws uniformly among eligible whole-file selections at that total. Model identity is not a sampling stratum; individual candidate files need not have equal inclusion probabilities.

The saved sampling record specifies seed **7**, nine selected files and a 72-file/406-declaration candidate population. The evaluated IDs are R003, R012, R013, R016, R023, R031, R043, R052 and R063. The saved record, manifest and candidate hashes document the selection; a sampler's default seed alone would not prove the historical invocation. Outlines count once rather than once per Examples row; invalid syntax is preserved.

Each selected feature is its own suite, avoiding cross-file vocabulary/duplicate comparisons across independently generated outputs. Human rating joins use `rating_id`. The generator checks selected feature hashes, matching content in the blinded packet and nine raw output records, and matching scenario titles/steps/lines in all 18 final exports. Original input-file hashes are absent from those run exports, so this verifies exported-content identity rather than attesting every historical input byte.

The retained reference files are:

| Input | Role |
| --- | --- |
| `human_A.csv`, `human_B.csv` | Original reviewer ratings; selected rows are joined for the nine sampled files. |
| `human_rubric.md` | Original source-based quality anchors and rating instructions. |
| `calibration_key.csv` | Source and generation metadata/output-hash mapping. |
| `calibration_packet.md` | Blinded requirements and generated Gherkin shown for rating. |
| `gold_selection.csv` | Prior reference-authoring exposure used for sensitivity analysis. |
| `raw/*.json` | Nine original output records used to check content identity. |

All are under `evaluation/Deininger_et_Slany_2026/analysis/inputs/`. The rubric describes the original 72-output rating process; the present QABAGE comparison uses the nine selected outputs.

## Aggregation and statistics

The main corpus mean gives each of the nine files equal weight. Pooled alternatives give all 50 scenarios equal weight. The analysis also computes **Overall**, an arithmetic mean of eight attribute pass rates, strictly as a descriptive composite. It has no human counterpart and is not a tool-defined composite quality metric.

Repeated-run tables report sample variances, matched-file ICC(A,1), pairwise MAE, scenario unanimity and Fleiss κ. Between-model comparisons use each model's three-run mean profile on the same nine files. This avoids treating three corpus averages as independently rated observations.

## Findings

The hybrid's between-model consensus-profile ICC(A,1) is **0.980 for Overall**, versus **0.836 for LLM-only**. Attribute-level values are more informative: for example, Uniqueness is 0.885 versus 0.425 and Focus 0.957 versus 0.483, while Clarity is 0.895 versus 0.820. These measure agreement on this corpus, not detection accuracy.

Repeat stability is not uniformly better with Jev. Mean within-file variance of Overall across repeats is:

| Answering LLM | Hybrid, pp² | LLM-only, pp² |
| --- | ---: | ---: |
| GPT Sol | 5.283 | 1.726 |
| DeepSeek | 3.148 | 6.040 |
| QWen | 3.798 | 6.204 |

GPT's LLM-only Overall is more repeat-stable by this measure, although its Completeness reliability is poor and its scores differ from the hybrid's. Attribute tables prevent a small corpus-mean shift from hiding compensating file/scenario changes. Shared rules and the common Jev evaluator contribute to agreement between hybrid setups.

## Human comparison

The closest conceptual comparisons are **QABAGE Clarity ↔ human clarity** and **QABAGE Singularity ↔ human singularity**. Even these use different scoring rules. Human clarity includes declarative wording, overlapping part of Focus. Human completeness concerns requirements coverage, while QABAGE Completeness concerns internal references and starting states. Relevance, coverage and hallucination counts have no direct QABAGE counterpart. No Overall tool–human agreement is computed.

Primary comparisons use Spearman ranks on nine matched files. The report shows each expert separately and their mean; the mean is a consensus reference, not a third independent reviewer.

| Dimension | Human A–B ρ | Hybrid–human mean ρ | LLM-only–human mean ρ |
| --- | ---: | ---: | ---: |
| Clarity | 0.806 | 0.408 | 0.495 |
| Singularity | 0.227 | 0.571 | 0.671 |

These tool profiles average all nine runs within an arm. Correlations vary with the chosen human reference, and percentile bootstrap intervals are wide. The report uses 2,000 paired, input-type-stratified bootstrap replicates with seed 20261014, recording how many correlations are defined. This small-sample resampling does not reproduce the full constrained original sample-selection design.

Human–human Singularity weighted κ is **0.069**; this is not tool–human κ. Human agreement is a reference, not a mathematical upper bound. Low agreement alone neither isolates its cause nor proves validation impossible.

The optional absolute-agreement section maps pass rate `p` to `1 + 4p/100`. Matching numeric endpoints does not establish equivalence to the anchored human scale; resulting ICC, bias, MAE and rounded weighted κ are exploratory. Use `--human-mode rank` to omit that section. The prior gold-authoring sensitivity removes R003, leaving eight outputs; it is a sensitivity check, not a new dataset.

## Jev work and provenance audit

Every run has 135 rule items and 2,677 semantic items, including 184 diagnostic role questions. Hybrid runs resolve **142–147** items with the host LLM, compared with 2,677 semantic answers in LLM-only. The reported 94.59% reduction concerns question volume, not total tokens or elapsed time.

Most hybrid runs have 939 call samples, 2,045,622 Jev input tokens, roughly 49–52 seconds of Jev wall time and a computed charge of $0.085916. GPT hybrid run 3 has one failed call sample containing five questions; each still has two successful samples. No question is unanswered, and those five did not require fallback. The exact failed-sample exception/ordinal was not retained.

The audit corrects an earlier **analysis-extraction** omission of the 184 role records and reconciles every retained Jev band. Diagnostic uncertainty and moot provider checks account for undecided items not routed to the LLM. This correction did not change scenario-rate tables. It also documents the historical Ubiquity evaluator-label bug and missing passing-label reasons; see [Outputs and interpretation](Outputs-and-Interpretation.md).

## Resource comparisons and limits

Resource tables preserve input, output and cache counters separately because client definitions differ. GPT hybrid run 1 has no LLM usage summary; means use observed runs rather than substituting zero. Jev usage remains available. Agent dollar values are historical client estimates rather than verified invoices; unknown-model fallback pricing affects Claude figures. Local QWen token-price displays should not be read as paid local inference charges.

The hybrid uses fewer recorded agent tokens, but a timing advantage is not universal: DeepSeek's mean hybrid session lasts 1,083 seconds versus about 570 for LLM-only. QWen hybrid sessions average about 1,566 seconds versus 4,974. Session/idle time, hardware and scheduling confound cross-client comparisons.

## Guide to the generated report

| Sections | Contents |
| --- | --- |
| 1 / 1.1 | Run profiles and repeat stability, including file/scenario disagreement. |
| 1.2–1.3 | Per-run and mean resource use with missing-data counts. |
| 1.4–1.6 | Jev work, review handoff, question reduction and raw-band agreement. |
| 2–2.2 | Model consensus agreement, pairwise model differences and tool differences. |
| 3–3.4 | Human baselines, rank comparisons, exploratory scale conversion and gold-exposure sensitivity. |
| 4 / 4.1 | Matched input checks, diagnostic/provider reconciliation, failed sample, metadata limits and duplicate disagreements. |
| Final hash table | SHA-256 provenance for inputs and generator. |

The sibling Wautelet duplicate audit adds reviewer evidence where available; Deininger has no human Uniqueness labels. Candidate duplicate disagreements in this sample cannot establish recall against its experts. [Reproduction instructions](Reproducing-the-Analyses.md) explain how to regenerate this report.
