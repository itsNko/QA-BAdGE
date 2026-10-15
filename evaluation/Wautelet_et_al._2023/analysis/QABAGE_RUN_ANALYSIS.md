# QABAGE skill runs: hybrid (Jev + LLM) versus LLM-only across DeepSeek, GPT and local QWen

Analysis of eighteen runs of the two QABAGE skills (version 2.1) on the paper's 50 scenarios:
three runs for each model and skill combination. The generated tables T0–T12 compare all eighteen
runs; T13–T16 retain focused QWen details and its chat-export usage. All result and QWen export
paths and SHA-256 hashes are in `analysis/manifest.json`. The DeepSeek usage figures in section 2.9
were supplied by the authors, and GPT usage was not measured. The changes behind version 2.1 are
recorded in `QABAGE_SKILL_CHANGES.md`.

## Summary of findings

1. **The hybrid is more reproducible for every model.** Verdicts that change among three runs fall
   from 16 to 6 (DeepSeek), 20 to 5 (GPT), and 36 to 11 (QWen) out of 400. Across all nine runs per
   skill, 379 hybrid verdicts are unanimous, compared with 336 for LLM-only (T3).
2. **The hybrid is less sensitive to model choice.** Pairwise majority verdict differences are
   6–10/400 with Jev and 18–29/400 without it (T4). QWen+Jev differs from DeepSeek+Jev on 6
   verdicts and from GPT+Jev on 10.
3. **The LLM-only skill remains more lenient.** Against the common nine-run Jev reference, it omits
   31.6% (DeepSeek), 26.5% (GPT) and 25.2% (QWen) of confidently flagged defects (T6).
   Jev zones are a comparison reference, not ground truth.
4. **The three models differ most on subjective attributes.** Completeness pass rates range from
   77.3% to 92.7% in LLM-only and 56.0% to 65.3% in the hybrid. QWen's Clarity is the lowest of
   the three in both skills: 48.7% LLM-only and 43.3% hybrid (T1).
5. **Reviewer agreement remains limited.** Every run agrees on Integrity (50/50). Hybrid agreement
   is 35/50 on Essentiality, 31–33/50 on Singularity and 28/36 on Uniqueness; the reviewer file
   labels only these four attributes (T10).
6. **Cost and timing require provenance.** DeepSeek's earlier harness figures indicate less agent
   work with Jev. QWen ran locally on a DGX Spark, so its inference charge was €0; the exported
   dollar values are estimates, not bills. QWen's three runs per setup were parallel, so their
   session durations overlap. Jev was separately metered at $0.062451 per hybrid run (2.9).
7. **Recommendation.** Keep the hybrid as the primary measurement instrument and LLM-only as the
   ablation arm. Interpret the unlabelled attributes as judgments, and keep their flagged decisions
   available for review (section 3).

## 1. Evaluation design

**Object.**
- 50 scenarios in 29 feature files: the paper's dataset after the authors' corrections, described in
  `QABAGE_SKILL_CHANGES.md` section 5.
- 18 suite groups in the result files, with `status_code.feature` in its own group.
- Literal values excluded (`--literals exclude`).

**Setups.** Three answering models × two skills × three runs give eighteen runs. The six QWen runs
were conducted locally on a DGX Spark, with each group of three run in parallel:

| Setup | Skill | Answering LLM (as reported by the authors) | Harness | Runs |
|---|---|---|---|---|
| DS-LLM | `qabage-gherkin-llm` 2.1 | DeepSeek v4.1 Flash, high effort | Claude Code | 3 |
| GPT-LLM | `qabage-gherkin-llm` 2.1 | GPT-6.1-Sol, high | Codex | 3 |
| DS+Jev | `qabage-gherkin-jev` 2.1 | DeepSeek v4.1 Flash (`deepseek/deepseek-v4.1-flash`); effort not recorded in the transcripts | Claude Code v2.1.197 | 3 |
| GPT+Jev | `qabage-gherkin-jev` 2.1 | GPT-6.1-Sol, high | Codex | 3 |
| QWen-LLM | `qabage-gherkin-llm` 2.1 | local `qwen3.8-flash-next`, high (directory label: 125B) | local agent harness | 3 |
| QWen+Jev | `qabage-gherkin-jev` 2.1 | local `qwen3.8-flash-next`, high (directory label: 125B) | local agent harness | 3 |

**Held constant.** Checked from the result files (T0):
- Every run planned the same 2,055 items: 176 rule decisions and 1,879 model-judged items
  (of which 203 are the diagnostic role question). The same item identifiers appear in all
  eighteen runs.
- The hybrid runs used Jev `typesafe/jev-1.13-20260917`,
  3 samples per item and a band margin of 0.15.
- The LLM-only runs required a reason for every defect label.
- spaCy 3.8.7 with `en_core_web_md` 3.8.0 in every run.

**Measures.**
- A *verdict* is one (scenario, attribute) decision; there are 50 × 8 = 400 per run.
- *Pooled %* is satisfied scenarios divided by assessed scenarios.
- A *judged item* is one question answered by a model (Jev or an LLM); the diagnostic role question is
  excluded, which leaves 1,676 items per run.
- A *majority* label is the one given by at least 2 of a setup's 3 runs.
- A *Jev zone* is the mean Jev probability over the nine hybrid runs: ≥ 0.65 violated, ≤ 0.35 correct,
  in between undecided. Zones serve as a common reference, not as ground truth.
- With three runs per setup, results are descriptive (mean, sample SD, range); no inferential test is
  reported.

**Reviewer labels.**
- `Data.xlsx` labels four attributes: Integrity, Essentiality, Singularity and Uniqueness.
- The labels were used only to measure agreement after the runs, never to design a question.
- Each row is matched to its scenario by title and step-text similarity. All 50 rows match with
  similarity ≥ 0.98; the mapping is listed in `tables.md`, A1. The same mapping is used for QWen.

## 2. Results

### 2.1 Attribute scores

Percentage of assessed scenarios satisfying each attribute, per run and mean ± sample SD (T1):

| Attribute | DS-LLM (r1 / r2 / r3) | GPT-LLM (r1 / r2 / r3) | QWen-LLM (r1 / r2 / r3) | DS+Jev (r1 / r2 / r3) | GPT+Jev (r1 / r2 / r3) | QWen+Jev (r1 / r2 / r3) | DS-LLM mean ± SD | GPT-LLM mean ± SD | QWen-LLM mean ± SD | DS+Jev mean ± SD | GPT+Jev mean ± SD | QWen+Jev mean ± SD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Integrity | 92.0 / 92.0 / 92.0 | 92.0 / 92.0 / 92.0 | 92.0 / 92.0 / 92.0 | 92.0 / 92.0 / 92.0 | 92.0 / 92.0 / 92.0 | 92.0 / 92.0 / 92.0 | 92.0 ± 0.00 | 92.0 ± 0.00 | 92.0 ± 0.00 | 92.0 ± 0.00 | 92.0 ± 0.00 | 92.0 ± 0.00 |
| Essentiality | 78.0 / 80.0 / 78.0 | 80.0 / 80.0 / 80.0 | 80.0 / 76.0 / 78.0 | 76.0 / 76.0 / 76.0 | 76.0 / 76.0 / 76.0 | 76.0 / 76.0 / 76.0 | 78.7 ± 1.15 | 80.0 ± 0.00 | 78.0 ± 2.00 | 76.0 ± 0.00 | 76.0 ± 0.00 | 76.0 ± 0.00 |
| Singularity | 76.0 / 76.0 / 76.0 | 76.0 / 78.0 / 78.0 | 78.0 / 80.0 / 80.0 | 76.0 / 76.0 / 78.0 | 76.0 / 76.0 / 76.0 | 72.0 / 78.0 / 78.0 | 76.0 ± 0.00 | 77.3 ± 1.15 | 79.3 ± 1.15 | 76.7 ± 1.15 | 76.0 ± 0.00 | 76.0 ± 3.46 |
| Uniqueness | 77.8 / 77.8 / 77.8 | 88.9 / 88.9 / 88.9 | 88.9 / 88.9 / 83.3 | 88.9 / 88.9 / 88.9 | 88.9 / 88.9 / 88.9 | 88.9 / 88.9 / 88.9 | 77.8 ± 0.00 | 88.9 ± 0.00 | 87.0 ± 3.23 | 88.9 ± 0.00 | 88.9 ± 0.00 | 88.9 ± 0.00 |
| Completeness | 90.0 / 94.0 / 94.0 | 72.0 / 74.0 / 86.0 | 90.0 / 82.0 / 88.0 | 64.0 / 66.0 / 66.0 | 58.0 / 54.0 / 56.0 | 66.0 / 64.0 / 66.0 | 92.7 ± 2.31 | 77.3 ± 7.57 | 86.7 ± 4.16 | 65.3 ± 1.15 | 56.0 ± 2.00 | 65.3 ± 1.15 |
| Clarity | 58.0 / 64.0 / 62.0 | 56.0 / 56.0 / 66.0 | 58.0 / 46.0 / 42.0 | 48.0 / 48.0 / 48.0 | 48.0 / 46.0 / 48.0 | 42.0 / 42.0 / 46.0 | 61.3 ± 3.06 | 59.3 ± 5.77 | 48.7 ± 8.33 | 48.0 ± 0.00 | 47.3 ± 1.15 | 43.3 ± 2.31 |
| Focus | 68.0 / 68.0 / 68.0 | 54.0 / 56.0 / 58.0 | 62.0 / 72.0 / 56.0 | 48.0 / 52.0 / 52.0 | 52.0 / 52.0 / 52.0 | 52.0 / 52.0 / 48.0 | 68.0 ± 0.00 | 56.0 ± 2.00 | 63.3 ± 8.08 | 50.7 ± 2.31 | 52.0 ± 0.00 | 50.7 ± 2.31 |
| Ubiquity | 98.0 / 96.0 / 98.0 | 98.0 / 98.0 / 98.0 | 98.0 / 92.0 / 96.0 | 94.0 / 98.0 / 96.0 | 96.0 / 98.0 / 96.0 | 96.0 / 96.0 / 98.0 | 97.3 ± 1.15 | 98.0 ± 0.00 | 95.3 ± 3.06 | 96.0 ± 2.00 | 96.7 ± 1.15 | 96.7 ± 1.15 |
| Scenarios with no QABAGE defect | 22.0 / 24.0 / 24.0 | 16.0 / 16.0 / 22.0 | 22.0 / 14.0 / 14.0 | 14.0 / 16.0 / 16.0 | 14.0 / 14.0 / 14.0 | 16.0 / 16.0 / 16.0 | 23.3 ± 1.15 | 18.0 ± 3.46 | 16.7 ± 4.62 | 15.3 ± 1.15 | 14.0 ± 0.00 | 16.0 ± 0.00 |

Sub-measures, mean percentage over three runs (T2):

| Sub-measure | DS-LLM | GPT-LLM | QWen-LLM | DS+Jev | GPT+Jev | QWen+Jev |
|---|---|---|---|---|---|---|
| Completeness (A) references | 98.4 | 97.6 | 93.5 | 75.6 | 75.6 | 75.6 |
| Completeness (B) starting states | 94.0 | 79.3 | 92.0 | 83.3 | 74.7 | 85.3 |
| Essentiality (b) single event: When | 19.5 | 25.0 | 19.5 | 16.7 | 16.7 | 16.7 |
| Singularity: separate results in Then | 78.0 | 79.3 | 79.3 | 78.0 | 78.0 | 76.7 |
| Uniqueness (title) | 81.5 | 88.9 | 85.2 | 88.9 | 88.9 | 88.9 |
| Uniqueness across files (suite) | 90.9 | 100.0 | 93.9 | 90.9 | 90.9 | 90.9 |
| Steps not vague | 88.2 | 83.7 | 80.6 | 81.6 | 78.8 | 78.6 |
| Steps without jargon | 90.3 | 90.4 | 88.2 | 89.6 | 89.8 | 89.4 |
| Steps declarative (not imperative) | 78.0 | 74.9 | 77.0 | 70.4 | 70.0 | 70.0 |

Integrity is fixed at 92% in every run. QWen's LLM-only Completeness (86.7%) falls between
DeepSeek (92.7%) and GPT (77.3%). In the hybrid, QWen and DeepSeek both score 65.3%, while GPT
scores 56.0%. QWen has the lowest Clarity mean in both skills and the largest LLM-only Clarity
spread (sample SD 8.33 points). These are pass rates under the skills' operational definitions,
not externally validated accuracy for Completeness or Clarity.

### 2.2 Run-to-run reproducibility within a setup

Verdicts of 400 and judged items of 1,676 that differ among three runs (T3):

| Setup | Integrity | Essentiality | Singularity | Uniqueness | Completeness | Clarity | Focus | Ubiquity | Total verdicts | Judged items that differ |
|---|---|---|---|---|---|---|---|---|---|---|
| DS-LLM | 0 | 1 | 0 | 4 | 3 | 3 | 4 | 1 | 16 | 26 of 1676 |
| GPT-LLM | 0 | 0 | 1 | 0 | 10 | 7 | 2 | 0 | 20 | 27 of 1676 |
| QWen-LLM | 0 | 2 | 1 | 2 | 6 | 10 | 11 | 4 | 36 | 62 of 1676 |
| DS+Jev | 0 | 0 | 1 | 0 | 1 | 0 | 2 | 2 | 6 | 17 of 1676 |
| GPT+Jev | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 1 | 5 | 11 of 1676 |
| QWen+Jev | 0 | 0 | 3 | 0 | 1 | 4 | 2 | 1 | 11 | 25 of 1676 |

| Skill (all nine runs: three LLMs × 3) | Verdicts that differ | Unanimous |
|---|---|---|
| qabage-gherkin-llm | 64 | 336 of 400 |
| qabage-gherkin-jev | 21 | 379 of 400 |

The hybrid reduces changing verdicts from 16 to 6 for DeepSeek, 20 to 5 for GPT, and 36 to 11 for
QWen. The corresponding item changes are 26 to 17, 27 to 11 and 62 to 25. QWen LLM-only varies
most, particularly on Clarity (10 verdicts), Focus (11) and `vague` item decisions (22). The
hybrid reduces this variation, though QWen+Jev still varies more than the other two hybrids.

### 2.3 Sensitivity to the answering model

Pairwise majority labels within each skill; “first” and “second” refer to the order in the
comparison name (T4):

| Comparison | Integrity | Essentiality | Singularity | Uniqueness | Completeness | Clarity | Focus | Ubiquity | Verdicts | Judged items | First stricter | Second stricter |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qabage-gherkin-llm (DS vs GPT) | 0 | 1 | 1 | 4 | 12 | 1 | 6 | 0 | 25 | 38 of 1676 | 8 | 30 |
| qabage-gherkin-llm (DS vs QWen) | 0 | 0 | 2 | 4 | 2 | 6 | 4 | 0 | 18 | 31 of 1676 | 7 | 24 |
| qabage-gherkin-llm (GPT vs QWen) | 0 | 1 | 3 | 0 | 14 | 5 | 6 | 0 | 29 | 43 of 1676 | 24 | 19 |
| qabage-gherkin-jev (DS vs GPT) | 0 | 0 | 0 | 0 | 5 | 1 | 0 | 0 | 6 | 16 of 1676 | 1 | 15 |
| qabage-gherkin-jev (DS vs QWen) | 0 | 0 | 1 | 0 | 2 | 3 | 0 | 0 | 6 | 18 of 1676 | 4 | 14 |
| qabage-gherkin-jev (GPT vs QWen) | 0 | 0 | 1 | 0 | 5 | 4 | 0 | 0 | 10 | 20 of 1676 | 12 | 8 |

Without Jev, majority verdict differences range from 18 to 29 of 400; with Jev, from 6 to 10.
QWen LLM-only is closer to DeepSeek than GPT by verdict distance (18 versus 29), and QWen+Jev
is also closer to DeepSeek+Jev (6 versus 10). There is no uniform strictness order: GPT flags
more differing items than DeepSeek, QWen flags more than DeepSeek, and GPT and QWen split their
hybrid disagreements 12 to 8. Completeness and Clarity account for most hybrid verdict gaps.

### 2.4 Effect of the Jev layer

Majority labels of the two skills for the same answering model (T5):

| Comparison | Integrity | Essentiality | Singularity | Uniqueness | Completeness | Clarity | Focus | Ubiquity | Verdicts | Judged items | LLM-only stricter | Jev+LLM stricter |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DeepSeek (LLM-only vs Jev+LLM) | 0 | 1 | 0 | 4 | 13 | 7 | 8 | 1 | 34 | 61 of 1676 | 3 | 58 |
| GPT (LLM-only vs Jev+LLM) | 0 | 2 | 1 | 0 | 16 | 7 | 4 | 1 | 31 | 59 of 1676 | 6 | 53 |
| QWen (LLM-only vs Jev+LLM) | 0 | 1 | 1 | 0 | 11 | 8 | 8 | 1 | 30 | 62 of 1676 | 7 | 55 |

The hybrid is stricter on 58 of 61 differing judged items for DeepSeek, 53 of 59 for GPT and
55 of 62 for QWen. The common Jev zones below use each item's mean defect probability over
all nine hybrid runs. They permit matched comparisons, but do not supply ground truth (T6).

| Jev zone | DS-LLM | GPT-LLM | QWen-LLM | DS+Jev | GPT+Jev | QWen+Jev |
|---|---|---|---|---|---|---|
| violated (n = 176) | 68.4% | 73.5% | 74.8% | 99.8% | 99.6% | 99.8% |
| undecided (n = 156) | 6.4% | 11.5% | 11.1% | 9.4% | 15.8% | 14.5% |
| correct (n = 1344) | 0.3% | 0.3% | 0.6% | 0.0% | 0.0% | 0.0% |

| LLM-only setup | 'No defect' where Jev is confident of a defect | 'Defect' where Jev is confident of none |
|---|---|---|
| DS-LLM | 55.7 of 176 (31.6%) | 4.0 of 1344 (0.3%) |
| GPT-LLM | 46.7 of 176 (26.5%) | 4.7 of 1344 (0.3%) |
| QWen-LLM | 44.3 of 176 (25.2%) | 7.7 of 1344 (0.6%) |

The LLM-only setups omit about a quarter to a third of the items Jev confidently flags as
defects. They almost never flag an item Jev confidently considers correct. The gap is especially
visible in references, imperative steps, separate results and vague wording (T7):

| Question | Items | DS-LLM | GPT-LLM | QWen-LLM | DS+Jev | GPT+Jev | QWen+Jev |
|---|---|---|---|---|---|---|---|
| duplicate | 71 | 7.0% | 2.8% | 4.2% | 4.2% | 4.2% | 4.2% |
| establishes | 38 | 94.7% | 94.7% | 94.7% | 94.7% | 94.7% | 94.7% |
| extraneous | 203 | 0.0% | 0.0% | 0.2% | 0.0% | 0.0% | 0.0% |
| given_action | 20 | 15.0% | 15.0% | 15.0% | 20.0% | 20.0% | 20.0% |
| imperative | 179 | 11.5% | 15.1% | 12.7% | 20.1% | 20.7% | 20.7% |
| jargon | 185 | 0.9% | 0.7% | 3.2% | 1.6% | 1.4% | 2.0% |
| multi_purpose_events | 47 | 4.3% | 4.3% | 2.1% | 5.7% | 6.4% | 5.0% |
| new_action | 40 | 89.2% | 87.5% | 89.2% | 90.0% | 90.0% | 90.0% |
| purpose_unidentifiable | 50 | 1.3% | 4.0% | 2.7% | 10.0% | 10.0% | 13.3% |
| same_concept | 458 | 0.3% | 0.2% | 0.5% | 0.4% | 0.4% | 0.4% |
| separate_result | 68 | 18.6% | 18.1% | 18.1% | 27.9% | 27.0% | 28.4% |
| titles_same | 27 | 8.6% | 3.7% | 6.2% | 3.7% | 3.7% | 3.7% |
| ungrounded_reference | 35 | 1.9% | 2.9% | 7.6% | 28.6% | 28.6% | 28.6% |
| unstated_starting_state | 68 | 6.9% | 16.7% | 7.8% | 16.7% | 23.0% | 15.2% |
| vague | 187 | 4.3% | 9.1% | 12.5% | 11.4% | 14.4% | 14.6% |

For the ten references Jev confidently flags as ungrounded, the run counts for each
setup are:

| Item | Reference | Jev mean p | DS-LLM | GPT-LLM | QWen-LLM | DS+Jev | GPT+Jev | QWen+Jev |
|---|---|---|---|---|---|---|---|---|
| `F18:SC01:R1:ungrounded_reference` | my database | 0.84 | 2 | 3 | 3 | 3 | 3 | 3 |
| `F26:SC01:R2:ungrounded_reference` | the HTTP message | 0.78 | 0 | 0 | 2 | 3 | 3 | 3 |
| `F29:SC02:R1:ungrounded_reference` | the post | 0.75 | 0 | 0 | 0 | 3 | 3 | 3 |
| `F26:SC02:R2:ungrounded_reference` | the HTTP message | 0.74 | 0 | 0 | 2 | 3 | 3 | 3 |
| `F08:SC02:R1:ungrounded_reference` | The test server | 0.71 | 0 | 0 | 0 | 3 | 3 | 3 |
| `F29:SC01:R1:ungrounded_reference` | the post | 0.71 | 0 | 0 | 0 | 3 | 3 | 3 |
| `F29:SC03:R1:ungrounded_reference` | the post | 0.70 | 0 | 0 | 0 | 3 | 3 | 3 |
| `F13:SC02:R4:ungrounded_reference` | her account importance | 0.69 | 0 | 0 | 0 | 3 | 3 | 3 |
| `F25:SC01:R1:ungrounded_reference` | the inventory count | 0.68 | 0 | 0 | 1 | 3 | 3 | 3 |
| `F09:SC02:R2:ungrounded_reference` | the icon | 0.67 | 0 | 0 | 0 | 3 | 3 | 3 |

The reviewers did not label Completeness, Clarity, Focus or Ubiquity, so the stricter hybrid
answers on those attributes cannot be called more correct from this dataset.

### 2.5 Jev's own variation (T9)

Across the nine hybrid runs, 1,676 judged items have a Jev probability in every run. The
per-item spread has median 0.010, p99 0.073 and maximum 0.137. Final labels vary on 47 items;
none is decided by Jev alone in all nine, and 8 cross the Jev/LLM band boundary. Their mean
Jev probabilities lie between 0.33 and 0.68. Every varying item therefore involves an LLM
decision in at least one run.

The 0.15 band margin remains above the largest observed direct violated/correct flip threshold
(0.060 across all nine runs; 0.033 for DeepSeek, 0.047 for GPT and 0.047 for QWen). This is a
stability observation on these runs, not an independent calibration of Jev.

### 2.6 The LLM's share of hybrid work (T8, T8b)

LLM decisions on items Jev left undecided:

| Run | Items | 'No defect' | Same label as Jev's leaning | Distinct reasons | Words per reason |
|---|---|---|---|---|---|
| DS+Jev r1 | 158 | 86.1% | 72.8% | 152 | 12.4 |
| DS+Jev r2 | 159 | 93.7% | 67.9% | 151 | 12.5 |
| DS+Jev r3 | 155 | 93.5% | 66.5% | 148 | 13.6 |
| GPT+Jev r1 | 157 | 84.7% | 70.7% | 151 | 13.4 |
| GPT+Jev r2 | 153 | 83.0% | 68.0% | 145 | 13.4 |
| GPT+Jev r3 | 157 | 84.7% | 68.8% | 151 | 13.4 |
| QWen+Jev r1 | 154 | 87.7% | 72.7% | 140 | 17.8 |
| QWen+Jev r2 | 150 | 84.7% | 72.7% | 144 | 15.8 |
| QWen+Jev r3 | 158 | 84.2% | 78.5% | 152 | 17.9 |

The number of items routed to the LLM in all three runs of a setup is 147/145/145 for
DeepSeek/GPT/QWen respectively. Their answers are unanimous on 132, 139 and 122 of those
items. QWen has the
lowest answer consistency within this undecided subset. All three models decide roughly 8–9%
of the 1,676 judged items per hybrid run.

Hybrid scenario verdicts depending on at least one LLM decision carry ⚠ for optional review:

| Run | Integrity | Essentiality | Singularity | Uniqueness | Completeness | Clarity | Focus | Ubiquity | Total |
|---|---|---|---|---|---|---|---|---|---|
| DS+Jev r1 | 0 | 3 | 4 | 0 | 23 | 11 | 14 | 2 | 57 |
| DS+Jev r2 | 0 | 3 | 4 | 0 | 23 | 12 | 14 | 0 | 56 |
| DS+Jev r3 | 0 | 3 | 5 | 0 | 22 | 11 | 13 | 1 | 55 |
| GPT+Jev r1 | 0 | 3 | 5 | 0 | 22 | 12 | 13 | 1 | 56 |
| GPT+Jev r2 | 0 | 3 | 4 | 0 | 23 | 10 | 12 | 0 | 52 |
| GPT+Jev r3 | 0 | 4 | 5 | 0 | 22 | 12 | 13 | 1 | 57 |
| QWen+Jev r1 | 0 | 3 | 4 | 0 | 23 | 11 | 14 | 1 | 56 |
| QWen+Jev r2 | 0 | 3 | 4 | 0 | 23 | 9 | 13 | 1 | 53 |
| QWen+Jev r3 | 0 | 3 | 5 | 0 | 22 | 10 | 15 | 0 | 55 |

The per-run review load ranges from 52 to 57 verdicts across all models; Completeness accounts
for 22–23 of them in every run.

### 2.7 Reasons

In hybrid runs, every LLM decision has a reason; distinct reasons range from 140 to 152 per run
(T8). LLM-only defect labels requiring a reason also have one. The 36 `establishes` items per
run have no reason by design (T11):

| Run | Defect labels | With a reason | Without (by question) | Distinct reasons | Max reuse | Words per reason |
|---|---|---|---|---|---|---|
| DS-LLM r1 | 139 | 103 | establishes 36 | 102 | 2 | 17.5 |
| DS-LLM r2 | 132 | 96 | establishes 36 | 96 | 1 | 16.8 |
| DS-LLM r3 | 132 | 96 | establishes 36 | 94 | 2 | 17.2 |
| GPT-LLM r1 | 156 | 120 | establishes 36 | 120 | 1 | 11.8 |
| GPT-LLM r2 | 157 | 121 | establishes 36 | 121 | 1 | 12.5 |
| GPT-LLM r3 | 143 | 107 | establishes 36 | 107 | 1 | 11.0 |
| QWen-LLM r1 | 139 | 103 | establishes 36 | 102 | 2 | 14.2 |
| QWen-LLM r2 | 165 | 129 | establishes 36 | 125 | 3 | 13.4 |
| QWen-LLM r3 | 166 | 130 | establishes 36 | 130 | 1 | 16.6 |

QWen's LLM-only runs have 102–130 distinct reasons, compared with 94–102 for DeepSeek and
107–121 for GPT. Reuse is low, with a maximum of three items sharing one QWen reason sentence.
Reason presence and diversity support traceability; they do not establish correctness.

### 2.8 Agreement with the reviewers (T10, T12)

The reviewer file labels four attributes across 50 rows. Uniqueness is assessed only on the 36
scenarios sharing a file with another scenario. Agreement (FP/FN) is:

| Run | Integrity agree (FP/FN) | Essentiality agree (FP/FN) | Singularity agree (FP/FN) | Uniqueness agree (FP/FN) |
|---|---|---|---|---|
| DS-LLM r1 | 50/50 (0/0) | 36/50 (10/4) | 31/50 (2/17) | 32/36 (0/4) |
| DS-LLM r2 | 50/50 (0/0) | 37/50 (9/4) | 31/50 (2/17) | 32/36 (0/4) |
| DS-LLM r3 | 50/50 (0/0) | 36/50 (10/4) | 31/50 (2/17) | 28/36 (2/6) |
| GPT-LLM r1 | 50/50 (0/0) | 37/50 (9/4) | 31/50 (2/17) | 28/36 (0/8) |
| GPT-LLM r2 | 50/50 (0/0) | 37/50 (9/4) | 30/50 (2/18) | 28/36 (0/8) |
| GPT-LLM r3 | 50/50 (0/0) | 37/50 (9/4) | 30/50 (2/18) | 28/36 (0/8) |
| DS+Jev r1 | 50/50 (0/0) | 35/50 (11/4) | 31/50 (2/17) | 28/36 (0/8) |
| DS+Jev r2 | 50/50 (0/0) | 35/50 (11/4) | 31/50 (2/17) | 28/36 (0/8) |
| DS+Jev r3 | 50/50 (0/0) | 35/50 (11/4) | 32/50 (1/17) | 28/36 (0/8) |
| GPT+Jev r1 | 50/50 (0/0) | 35/50 (11/4) | 31/50 (2/17) | 28/36 (0/8) |
| GPT+Jev r2 | 50/50 (0/0) | 35/50 (11/4) | 31/50 (2/17) | 28/36 (0/8) |
| GPT+Jev r3 | 50/50 (0/0) | 35/50 (11/4) | 31/50 (2/17) | 28/36 (0/8) |
| QWen-LLM r1 | 50/50 (0/0) | 37/50 (9/4) | 32/50 (1/17) | 28/36 (0/8) |
| QWen-LLM r2 | 50/50 (0/0) | 35/50 (11/4) | 31/50 (1/18) | 28/36 (0/8) |
| QWen-LLM r3 | 50/50 (0/0) | 36/50 (10/4) | 31/50 (1/18) | 30/36 (0/6) |
| QWen+Jev r1 | 50/50 (0/0) | 35/50 (11/4) | 33/50 (2/15) | 28/36 (0/8) |
| QWen+Jev r2 | 50/50 (0/0) | 35/50 (11/4) | 32/50 (1/17) | 28/36 (0/8) |
| QWen+Jev r3 | 50/50 (0/0) | 35/50 (11/4) | 32/50 (1/17) | 28/36 (0/8) |

Integrity agrees 50/50 in all eighteen runs. Hybrid Essentiality agrees 35/50 for every model;
Singularity agrees 31–33/50 and Uniqueness 28/36. QWen LLM-only reaches 30/36 on Uniqueness
in one run; DeepSeek LLM-only reaches 32/36 in two runs. All nine hybrid runs have zero
Uniqueness false positives but miss eight reviewer duplicate labels. The hybrid majority flags
the same three duplicate pairs for every model, including the cross-file pair
`F20:SC01~F21:SC01` (T12).

Majority flagged duplicate pairs by setup (T12):

| Setup | Majority flagged duplicate pairs |
|---|---|
| DS-LLM | `F04:SC02~SC03:duplicate`, `F05:SC01~SC02:duplicate`, `F07:SC01~SC02:duplicate`, `F16:SC01~SC03:duplicate`, `F20:SC01~F21:SC01:duplicate` |
| GPT-LLM | `F04:SC02~SC03:duplicate`, `F07:SC01~SC02:duplicate` |
| QWen-LLM | `F04:SC02~SC03:duplicate`, `F07:SC01~SC02:duplicate`, `F20:SC01~F21:SC01:duplicate` |
| DS+Jev | `F04:SC02~SC03:duplicate`, `F07:SC01~SC02:duplicate`, `F20:SC01~F21:SC01:duplicate` |
| GPT+Jev | `F04:SC02~SC03:duplicate`, `F07:SC01~SC02:duplicate`, `F20:SC01~F21:SC01:duplicate` |
| QWen+Jev | `F04:SC02~SC03:duplicate`, `F07:SC01~SC02:duplicate`, `F20:SC01~F21:SC01:duplicate` |

Several scenarios with multiple actions in the event are Essentiality violations under the
paper's §4.2 example, but the reviewers filed them under Singularity using an “AND” heuristic.
The agreement counts therefore include construct differences as well as detection errors.
Reviewer labels do not cover Completeness, Clarity, Focus or Ubiquity.

### 2.9 Cost and time

Costs and times use different sources. Jev's meter in every hybrid result records 654 calls,
1,486,932 input tokens and $0.062451 per run; its wall time is about 29–32 seconds. The agent
usage figures below have separate provenance and are not directly comparable prices.

| Run | Agent usage source | Displayed agent USD | API duration | Session wall duration | Jev metered USD | Local QWen EUR |
|---|---|---:|---:|---:|---:|---:|
| DS-LLM r1 | Claude Code estimate | 11.85 | 5:45 | 9:58 | — | — |
| DS-LLM r2 | Claude Code estimate | 15.05 | 18:46 | 22:26 | — | — |
| DS-LLM r3 | Claude Code estimate | 10.15 | 5:49 | 10:28 | — | — |
| GPT-LLM r1 | not measured | — | — | — | — | — |
| GPT-LLM r2 | not measured | — | — | — | — | — |
| GPT-LLM r3 | not measured | — | — | — | — | — |
| DS+Jev r1 | Claude Code estimate | 1.72 | 4:11 | 9:48 | 0.062451 | — |
| DS+Jev r2 | Claude Code estimate | 2.40 | 6:36 | 14:10 | 0.062451 | — |
| DS+Jev r3 | Claude Code estimate | 1.71 | 4:09 | 7:52 | 0.062451 | — |
| GPT+Jev r1 | not measured | — | — | — | 0.062451 | — |
| GPT+Jev r2 | not measured | — | — | — | 0.062451 | — |
| GPT+Jev r3 | not measured | — | — | — | 0.062451 | — |
| QWen-LLM r1 | local export estimate | 35.30 | 1:06:12 | 1:10:17 | — | 0.00 |
| QWen-LLM r2 | local export estimate | 54.16 | 1:01:20 | 1:03:40 | — | 0.00 |
| QWen-LLM r3 | local export estimate | 59.70 | 56:55 | 58:28 | — | 0.00 |
| QWen+Jev r1 | local export estimate | 4.64 | 21:29 | 23:55 | 0.062451 | 0.00 |
| QWen+Jev r2 | local export estimate | 3.85 | 21:42 | 25:25 | 0.062451 | 0.00 |
| QWen+Jev r3 | local export estimate | 5.44 | 18:58 | 24:35 | 0.062451 | 0.00 |

The DeepSeek agent figures were supplied by the authors from Claude Code `/usage`. The dollar
figures use its fallback rates for an unknown model, not DeepSeek provider prices. The measured
token counts imply mean agent tokens (input + output + cache read) of 16.338M for DS-LLM and
890.1k for DS+Jev, a factor of 18.4. Mean API durations are 607 and 299 seconds, respectively;
mean session wall durations are 857 and 637 seconds. One DS-LLM run took much longer than the
others, so the per-run rows matter.

GPT exports lack comparable model usage and review time, so GPT agent cost and duration are
unmeasured. Jev metering still applies to its hybrid runs.

QWen ran locally on an NVIDIA DGX Spark. Its direct local inference charge was €0; the agent
exports nevertheless display token-price estimates averaging $49.72 for LLM-only and $4.64 for
the hybrid. Those are not amounts paid. Each group of three QWen runs was conducted in parallel,
so its session durations overlap and cannot be summed to get experiment elapsed time. Contention
on the shared machine can affect each session's duration; hardware energy and depreciation were
not measured. The hybrid's separate Jev service charge remains $0.062451 per run. The six QWen
exports, their hashes and per-run durations are retained in the manifest and T16.

## 3. Should the approach change?

**Recommendation:** keep `qabage-gherkin-jev` 2.1 as the primary instrument and
`qabage-gherkin-llm` 2.1 as its ablation arm. Keep both frozen for this evaluation.

1. The design goal holds across three answering models: the hybrid changes 5–11/400 verdicts
   within a setup, versus 16–36/400 for LLM-only. Across models, its majority verdicts differ
   by 6–10/400, versus 18–29/400 for LLM-only. The remaining varying item decisions all involve
   an LLM in at least one run, and affected hybrid verdicts carry ⚠.
2. Removing Jev multiplies within-setup changing verdicts by 2.7 (DeepSeek), 4.0 (GPT) and
   3.3 (QWen). The hybrid is stricter on 53–58 of the roughly 60 item disagreements per model.
   DeepSeek's harness recorded 18.4 times more agent tokens in LLM-only. QWen's local inference
   cost €0 under both skills; its exported token-price estimates are not billing evidence.
3. Changing the questions now would tune the instrument to these 50 scenarios. Candidate changes
   to Completeness, technical-step Focus and Uniqueness recall should be evaluated on independent
   labels. A change would also invalidate the eighteen runs.
4. The 0.15 Jev band covers the largest observed direct flip threshold (0.060 across nine hybrid
   runs). Narrowing the band would send fewer items to the LLM but shift answers toward Jev's
   stricter labels. Keep 0.15 for this evaluation and study 0.05 on a held-out set.

**Limits:** Completeness, Clarity and Focus remain judge-sensitive and lack reviewer labels.
QWen+Jev has more within-setup variation than the other hybrids, especially on the items the
LLM decides after Jev abstains (122/145 unanimous, versus 132/147 and 139/145). Hybrid
Uniqueness still misses eight reviewer duplicate labels per run. The models and harnesses ran
on different dates and hardware, so their timing is not a controlled model benchmark.

## 4. Threats to validity

Framework: Wohlin et al. (2024), *Experimentation in Software Engineering*, 2nd ed., Springer,
after Cook & Campbell (1979).

### Conclusion validity
- **Reliability of measures.** Run-to-run reliability is measured directly (2.2, 2.5), not assumed.
- **Statistical power.** With three runs per setup, only descriptive statistics are reported; no
  significance test is claimed. QWen LLM-only changes 36 verdicts across runs, so small
  between-model gaps need particular caution.
- **Reliability of the reference labels.** The labels come from one reviewed spreadsheet with no
  reported inter-rater agreement. The authors corrected some labels during the study, and the counts
  differ slightly from earlier summaries (for example 5 instead of 4 Essentiality violations).
- **Fishing.** The skills were developed while looking at the same 50 scenarios, which inflates the
  risk of fitting. Mitigation: every change had to cite the paper, a bug or reproducibility, never a
  label (`QABAGE_SKILL_CHANGES.md` section 0). The changes were frozen before the final runs.

### Internal validity
- **Instrumentation.**
  - The LLMs ran in different harnesses: Claude Code for DeepSeek, Codex for GPT and a local DGX
    Spark agent harness for QWen.
  - The effort setting was reported as "high" for three setups but was not recorded for the DeepSeek
    hybrid runs, so the comparison of the two DeepSeek setups may be confounded by effort.
  - The two skills present the same questions differently: one Jev call per unit versus one packet per
    file. This is part of the treatment, but the packet length could affect LLM-only answers.
- **History.**
  - The original twelve runs were made on 2026-10-06 (07:49 to 13:14); the six local QWen
    runs were made on 2026-10-13. Time and harness changes can affect comparisons. Each QWen
    group of three ran in parallel on shared hardware; session durations do not measure isolated
    model speed.
  - Hosted models can change server-side between runs; the Jev version is pinned and logged per run.
  - The version 1 results were obtained on a different version of the dataset (spelling fixes, a split
    file, per-file suites), so they cannot be compared with these runs to measure the effect of the
    changes.

### Construct validity
- **Pre-operational explication of the constructs.** QABAGE's definitions are informal, and the paper
  itself doubts that Ubiquity can be formalised. Several operationalisations are ours:
  - Completeness (A) references and (B) starting states;
  - the count of two or more actions for Essentiality (b);
  - the "separate result" test for Singularity;
  - the majority-term rule for Ubiquity.

  All are documented and traced to the paper's text, but other readings are possible.
- **Mono-method bias.** Agreement is measured against one labelled dataset, for four of the eight
  attributes. Completeness, Clarity, Focus and Ubiquity have no external reference here; the Jev zones
  used in 2.4 are a common reference, not ground truth.
- **Construct mismatch with the reviewers.** The reviewers' Singularity labels follow the conjunction
  heuristic ("Use of AND") that the paper reports as producing false positives. Agreement figures for
  Essentiality and Singularity therefore mix detection errors with differences in how the construct is
  assigned.

### External validity
- **Interaction of selection and treatment.** 50 scenarios from 29 feature files: the original paper's
  dataset, in English. Industrial suites (longer scenarios, Outlines,
  domain vocabularies) may behave differently, particularly for Ubiquity and Completeness.
- **Interaction of setting and treatment.** Three answering LLMs, one Jev version (`jev-1.13-20260917`),
  one spaCy model. Other models, or later versions of these, may shift the undecided share and the
  direction in which it is resolved.

## 5. Conclusions on using the skills to assess Gherkin quality

- **Coverage and traceability.** All eighteen runs assess the same 50 scenarios and 2,055 planned
  items. Every scenario receives eight attribute verdicts. Item records retain rule evidence,
  Jev probabilities/bands, or LLM labels and reasons where the configured policy requires them.
  LLM-only passing labels, diagnostic roles and provider checks need not have reasons, so this
  does not establish an explanation for every decision. Historical passing Ubiquity verdicts
  also contain a hardcoded Jev evaluator label; the local aggregators have been corrected for
  future exports. See the [provenance audit](../../Deininger_et_Slany_2026/analysis/evaluation.md#41-audit-of-provenance-retained-records-and-handoff).
  Integrity agrees with the reviewers in all eighteen runs.
- **Reproducibility.** The hybrid is more stable with every answering model: 5–11 changing verdicts
  within a three-run setup against 16–36 for LLM-only. Over all nine runs per skill, 379/400
  hybrid verdicts are unanimous against 336/400 LLM-only. The plan is fixed and Jev's per-item
  median probability spread is 0.010; the remaining variation involves LLM decisions.
- **Model dependence.** Hybrid pairwise majority differences stay at 6–10 verdicts; LLM-only
  differences are 18–29. QWen follows the same pattern and its Clarity scores are lower than
  those of DeepSeek and GPT. This shows score sensitivity, not superior defect detection.
- **Reference agreement.** Hybrid Uniqueness has no false positives against the reviewer file in
  any of its nine runs, but misses eight reviewer duplicate labels each time. Agreement on
  Essentiality and Singularity is affected by a difference in how the reviewers assigned
  conjunction-heavy cases.
- **Interpretation.** The hybrid's extra defects on Completeness, Clarity and Focus cannot be
  validated with this four-attribute reviewer file. An independent, blinded reference for all
  eight attributes is needed before claiming accuracy or calibrating Jev.
- **Operational cost.** Local QWen inference incurred €0 direct model charge on the DGX Spark,
  while Jev had a separate metered cost. Parallel QWen session times and harness-generated
  dollar estimates must remain labelled with their provenance.

## 6. Future work

1. **An independently labelled dataset for all eight attributes,** labelled blind against the paper's
   definitions by at least two annotators, with inter-rater agreement reported. It should be held out
   from development, and include industrial suites.
2. **Feature-level Completeness,** using requirements or user stories as the ground truth for which
   scenarios a feature needs.
3. **Uniqueness recall** for pairs that differ only in the user or a precondition, evaluated on the
   held-out set before any change to the question.
4. **More answering models and runs per setup,** with comparable usage and scheduling logs for every
   run, so cost and time can be measured under controlled conditions. A sensitivity analysis of the band margin
   (`jev --margin 0.05`) per LLM.
5. **Calibration of Jev** on independent labels, and a check of the band across Jev versions.
6. **A practitioner study**, following the Sears study design: do the ⚠ flags and the per-item reasons
   help authors fix scenarios, and at what reviewing cost?
7. **Extensions to Ubiquity:** business actions (verbs), misspelling detection kept separate from
   synonymy, and languages other than English.

## Appendix A. Input files

Every run path is relative to `evaluation/Wautelet_et_al._2023`; the manifest is the authoritative input inventory.
QWen chat exports carry separate hashes and contain the usage records in T16.

| Run | Result file | SHA-256 | Chat export SHA-256 |
|---|---|---|---|
| DS-LLM r1 | `DeepSeek-llm_eval_run_1/qabage-DeepSeek-llm_eval_run_1.json` | `8387f1968a837c2194ddb423df2f4ee94e2adb605db9656c7e84fcd485e3582e` | `—` |
| DS-LLM r2 | `DeepSeek-llm_eval_run_2/qabage-DeepSeek-llm_eval_run_2.json` | `711522e4c6a14696b66b53f8c35c158c4203dfaf547a059c1ff5a53f31a2daeb` | `—` |
| DS-LLM r3 | `DeepSeek-llm_eval_run_3/qabage-DeepSeek-llm_eval_run_3.json` | `0992b7df542c69a4c81233268aed70901075328ad38d25b8ae0c9c78ee1b646c` | `—` |
| GPT-LLM r1 | `Sol-llm_eval_run_1/qabage-Sol-llm_eval_run_1.json` | `4157e712fe2e15dfa0de19048de4a870d1d3925aea6d950aa50489d181698925` | `—` |
| GPT-LLM r2 | `Sol-llm_eval_run_2/qabage-Sol-llm_eval_run_2.json` | `577015e5f3a6f49d3b8792e5277f3414b150d8d097a55891485da432ccc64ff4` | `—` |
| GPT-LLM r3 | `Sol-llm_eval_run_3/qabage-Sol-llm_eval_run_3.json` | `800c49b58de039c7776b69ab75fa88f023b37f8b78557a5378e9d65575e35b81` | `—` |
| DS+Jev r1 | `deepseek-4.1-flash-jev_eval_run_1/qabage_run_1.json` | `582c1a865a91dccc88d239baa0aeea4dddabb136d3e318726cd7bb5a30b3ead7` | `—` |
| DS+Jev r2 | `deepseek-4.1-flash-jev_eval_run_2/qabage_run_2.json` | `b976a4d214457c5165de6cb4c50fcefdf7d0eac59508865ff527995be8359e93` | `—` |
| DS+Jev r3 | `deepseek-4.1-flash-jev_eval_run_3/qabage_run_3.json` | `6a5aa2d17078dad8a8774851634eebb7afd2ad4b75e2b3c7ad400066a660d0ef` | `—` |
| GPT+Jev r1 | `Sol-Jev_eval_run_1/qabage_Sol-Jev_run_1.json` | `262bcdcc95edc9bfedd09a5f9d0c57203625d6c637264e00deb251ad92baa821` | `—` |
| GPT+Jev r2 | `Sol-Jev_eval_run_2/qabage_Sol-Jev_run_2.json` | `7499a847537ed41190bbfa926b70a29d76611b52a67503610ad6be90dfa61d26` | `—` |
| GPT+Jev r3 | `Sol-Jev_eval_run_3/qabage_Sol-Jev_run_3.json` | `04963efe7bff3c004ae7e10b05ee062d051d2e2bf1967ad7c56953e8a5c5ae52` | `—` |
| QWen-LLM r1 | `QWen_3.8_Next_High-LLM_only-eval_run_1/qabage.json` | `3952206bdba2eea582c2d39a8d30ba69877531646e252d683cca5ae4a28e0fca` | `e4e09618e66092b75e6c4ef5791eeb58bf6424a01a3964d82bcde87f830f7ed5` |
| QWen-LLM r2 | `QWen_3.8_Next_High-LLM_only-eval_run_2/qabage.json` | `372e012613b4e7d163148186c8a134534b7ff204fe450d61f9a74dd56fef4b8f` | `fb3e04cda2bcb5adc12733debb9d5f02efb91a76136a7502e2439a14b379e504` |
| QWen-LLM r3 | `QWen_3.8_Next_High-LLM_only-eval_run_3/qabage.json` | `96bb921607fc7d9feaffe25473ed87b0792d9c178b9160dff7259db2c22af756` | `c4109892c5a7069d3f2933e835cdf6d73ba623bdaa2933aac0623eb1d06188d5` |
| QWen+Jev r1 | `QWen_3.8_Next_High-Jev-eval_run_1/qabage.json` | `4187cb8bb75a9b78aee504871518cf27b56a9d04827e3e1a75a51bc594827e4c` | `f9b6ce7eaad0b8a4a12434241f37acae090f653b7ca0682b2600a30efa9c800f` |
| QWen+Jev r2 | `QWen_3.8_Next_High-Jev-eval_run_2/qabage.json` | `6ae9bc06ebd4d000965c76c223f8fe27b79ed4f50632b3efd6314c76907f3fbd` | `637905b07bb41fdb51083f6d3fee4955d764561bdcbe59a724363ad7391a07c3` |
| QWen+Jev r3 | `QWen_3.8_Next_High-Jev-eval_run_3/qabage.json` | `6aa7eca2d2841c667f2f81c7ab1b58508e793ba05ad4ac62c690e5b8a667e05a` | `bfc36b8fd83034f1ca13cc0a77c2b2cf385b382f066bec1a6e238eceed65ceeb` |
| Reviewer labels | `analysis/inputs/Data.xlsx` | `ab97a97ab04131c0f4e14587a100ae97d42a92d6fd1a23f011660ec023d8f41a` | — |

## Appendix B. Regenerating every table

```bash
python3 evaluation/Wautelet_et_al._2023/analysis/qabage_compare_runs.py evaluation/Wautelet_et_al._2023/analysis/manifest.json --data-dir evaluation/Wautelet_et_al._2023 --out-dir /tmp/qabage-wautelet-reproduced
```

The script checks every input against its SHA-256, parses the six QWen `/usage` costs, and writes
`metrics.json` and `tables.md`. Re-running it produces byte-identical outputs.
