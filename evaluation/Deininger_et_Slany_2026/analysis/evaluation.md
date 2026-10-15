# Deininger: repeated-run stability, model agreement and human comparison

Three named LLMs × two skills × three repetitions = **18 completed runs**, on the same nine feature files and 50 scenarios. All models use High thinking; QWen is QWen 3.8 Next (125B). “Jev” means the final skill output after deterministic rules, Jev and LLM resolution. “LLM_only” retains deterministic rules and uses the LLM for semantic items. Neither skill name means every verdict came from that evaluator alone.

### How to read the tables

Scores are scenario pass rates in percent. The primary corpus mean gives each file equal weight. “Overall” averages the eight attributes per file and is a descriptive composite without a human counterpart. Variances use the sample denominator n−1 and are in squared percentage points (pp²). Agreement compares **matched file profiles**, not isolated corpus means. NA means undefined or absent; a constant score can agree exactly while ICC and rank correlation are undefined.

ICC(A,1) measures absolute agreement using a two-way ANOVA; it is numerically the ICC(2,1) formula. Here the named models are a fixed comparison set, so inference is restricted to these models and this corpus. For three-run consensus comparisons, each consensus profile is one measurement; this is not ICC(A,3) reliability of averaging raters. Spearman ρ measures ranking association, not absolute agreement. The choice of ICC model, measurement type and agreement definition follows [Koo and Li](https://pmc.ncbi.nlm.nih.gov/articles/PMC4913118/).

### Main observations

- Jev: mean within-file variance of the Overall score across repeats ranges from 3.148 to 5.283 pp² across models; Overall agreement across the three model consensus profiles is ICC(A,1)=0.980.
- LLM_only: mean within-file variance of the Overall score across repeats ranges from 1.726 to 6.204 pp² across models; Overall agreement across the three model consensus profiles is ICC(A,1)=0.836.

The model choice affects judgments even when corpus averages look similar. The attribute tables below locate those differences. High repeat agreement describes reliability on this input, not correctness. Jev-assisted agreement also reflects a common Jev evaluator and common deterministic rules.

Human agreement is less conclusive: the all-model Clarity correlations fall below the human–human correlation; Singularity depends strongly on which expert is the reference. The detailed intervals are wide and some resamples have undefined correlations because of tied human scores. The following summary uses model means within each skill, not individual runs.

| Skill | Attribute | Human A–B ρ | Skill–A ρ | Skill–B ρ | Skill–human mean ρ |
| --- | --- | --- | --- | --- | --- |
| Jev | Clarity | 0.806 | 0.329 | 0.433 | 0.408 |
| Jev | Singularity | 0.227 | 0.551 | 0.206 | 0.571 |
| LLM_only | Clarity | 0.806 | 0.440 | 0.474 | 0.495 |
| LLM_only | Singularity | 0.227 | 0.645 | 0.274 | 0.671 |

Read [repeat stability](#11-stability-of-the-same-model-and-skill), [resource means](#13-mean-resource-use), [model comparison](#2-agreement-between-models-using-their-three-run-means) and [human comparison](#3-comparison-with-the-two-human-experts) for the three evaluation questions. Detailed tables and source hashes remain in this document.

## 1. Run means

Each row is one complete evaluation. Attribute means and Overall are equally weighted across nine files; pooled Overall gives all 50 scenarios equal weight.

| Model | Skill | Run | Integrity | Essentiality | Singularity | Uniqueness | Completeness | Clarity | Focus | Ubiquity | Overall | Pooled Overall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DeepSeek v4.1 Flash High | Jev | 1 | 98.148 | 88.148 | 66.931 | 91.111 | 86.138 | 70.529 | 83.148 | 85.926 | 83.760 | 84.000 |
| DeepSeek v4.1 Flash High | Jev | 2 | 98.148 | 88.148 | 63.228 | 91.111 | 86.138 | 70.794 | 81.561 | 88.148 | 83.409 | 83.500 |
| DeepSeek v4.1 Flash High | Jev | 3 | 98.148 | 88.148 | 65.079 | 91.111 | 86.138 | 70.794 | 87.116 | 84.339 | 83.859 | 84.000 |
| DeepSeek v4.1 Flash High | LLM_only | 1 | 98.148 | 90.370 | 70.741 | 87.937 | 96.296 | 95.556 | 88.704 | 92.593 | 90.043 | 90.250 |
| DeepSeek v4.1 Flash High | LLM_only | 2 | 98.148 | 90.370 | 64.444 | 82.381 | 96.296 | 90.635 | 88.704 | 88.148 | 87.391 | 87.750 |
| DeepSeek v4.1 Flash High | LLM_only | 3 | 98.148 | 90.370 | 62.593 | 82.381 | 94.074 | 89.894 | 95.000 | 88.519 | 87.622 | 87.750 |
| QWen 3.8 Next (125B) High | Jev | 1 | 98.148 | 88.148 | 64.709 | 95.556 | 86.138 | 63.651 | 88.704 | 85.926 | 83.872 | 84.000 |
| QWen 3.8 Next (125B) High | Jev | 2 | 98.148 | 88.148 | 68.519 | 91.111 | 86.138 | 67.354 | 81.561 | 82.487 | 82.933 | 83.000 |
| QWen 3.8 Next (125B) High | Jev | 3 | 98.148 | 88.148 | 66.296 | 95.556 | 86.138 | 58.651 | 85.265 | 80.265 | 82.308 | 82.500 |
| QWen 3.8 Next (125B) High | LLM_only | 1 | 98.148 | 88.148 | 70.000 | 79.206 | 97.778 | 81.164 | 77.222 | 90.000 | 85.208 | 85.250 |
| QWen 3.8 Next (125B) High | LLM_only | 2 | 98.148 | 90.370 | 67.593 | 79.206 | 97.778 | 82.751 | 89.974 | 85.926 | 86.468 | 86.500 |
| QWen 3.8 Next (125B) High | LLM_only | 3 | 98.148 | 90.370 | 66.296 | 82.381 | 92.222 | 81.164 | 91.561 | 88.148 | 86.286 | 86.500 |
| GPT 6.1 Sol High | Jev | 1 | 98.148 | 88.148 | 65.079 | 95.556 | 86.138 | 51.508 | 85.529 | 88.148 | 82.282 | 82.250 |
| GPT 6.1 Sol High | Jev | 2 | 98.148 | 88.148 | 62.857 | 95.556 | 86.138 | 51.508 | 79.974 | 85.926 | 81.032 | 81.000 |
| GPT 6.1 Sol High | Jev | 3 | 98.148 | 88.148 | 66.296 | 95.556 | 86.138 | 65.767 | 85.529 | 85.926 | 83.938 | 84.000 |
| GPT 6.1 Sol High | LLM_only | 1 | 98.148 | 90.370 | 71.852 | 100.000 | 98.148 | 82.751 | 86.799 | 92.222 | 90.036 | 90.000 |
| GPT 6.1 Sol High | LLM_only | 2 | 98.148 | 90.370 | 70.000 | 100.000 | 94.444 | 82.751 | 86.799 | 92.222 | 89.342 | 89.250 |
| GPT 6.1 Sol High | LLM_only | 3 | 98.148 | 90.370 | 71.852 | 100.000 | 100.000 | 81.164 | 86.799 | 92.222 | 90.069 | 90.000 |

## 1.1 Stability of the same model and skill

Three repetitions per row. Var(run mean) detects shifts in the corpus average. Mean file variance detects changing judgments that may cancel in that average. ICC and mean pairwise MAE use nine files. Unanimous scenario % and Fleiss κ use 50 scenario verdicts per attribute; these are descriptive because scenarios share files. Overall has no binary verdict.

| Model | Skill | Attribute | Mean % | Var(run mean) pp² | Mean file variance pp² | ICC(A,1) | Pairwise MAE pp | Unanimous scenarios % | Fleiss κ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GPT 6.1 Sol High | Jev | Integrity | 98.148 | 0.000 | 0.000 | 1.000 | 0.000 | 100.0 | 1.000 |
| GPT 6.1 Sol High | Jev | Essentiality | 88.148 | 0.000 | 0.000 | 1.000 | 0.000 | 100.0 | 1.000 |
| GPT 6.1 Sol High | Jev | Singularity | 64.744 | 3.041 | 32.661 | 0.958 | 3.774 | 94.0 | 0.911 |
| GPT 6.1 Sol High | Jev | Uniqueness | 95.556 | 0.000 | 0.000 | 1.000 | 0.000 | 100.0 | 1.000 |
| GPT 6.1 Sol High | Jev | Completeness | 86.138 | 0.000 | 0.000 | 1.000 | 0.000 | 100.0 | 1.000 |
| GPT 6.1 Sol High | Jev | Clarity | 56.261 | 67.775 | 161.420 | 0.811 | 10.741 | 82.0 | 0.756 |
| GPT 6.1 Sol High | Jev | Focus | 83.677 | 10.288 | 92.593 | 0.826 | 3.704 | 94.0 | 0.851 |
| GPT 6.1 Sol High | Jev | Ubiquity | 86.667 | 1.646 | 14.815 | 0.938 | 1.481 | 98.0 | 0.942 |
| GPT 6.1 Sol High | Jev | Overall | 82.417 | 2.126 | 5.283 | 0.955 | 2.277 | — | — |
| GPT 6.1 Sol High | LLM_only | Integrity | 98.148 | 0.000 | 0.000 | 1.000 | 0.000 | 100.0 | 1.000 |
| GPT 6.1 Sol High | LLM_only | Essentiality | 90.370 | 0.000 | 0.000 | 1.000 | 0.000 | 100.0 | 1.000 |
| GPT 6.1 Sol High | LLM_only | Singularity | 71.235 | 1.143 | 10.288 | 0.989 | 1.235 | 98.0 | 0.967 |
| GPT 6.1 Sol High | LLM_only | Uniqueness | 100.000 | 0.000 | 0.000 | NA | 0.000 | 100.0 | NA |
| GPT 6.1 Sol High | LLM_only | Completeness | 97.531 | 8.002 | 51.440 | 0.130 | 3.704 | 94.0 | 0.229 |
| GPT 6.1 Sol High | LLM_only | Clarity | 82.222 | 0.840 | 7.559 | 0.987 | 1.058 | 98.0 | 0.952 |
| GPT 6.1 Sol High | LLM_only | Focus | 86.799 | 0.000 | 0.000 | 1.000 | 0.000 | 100.0 | 1.000 |
| GPT 6.1 Sol High | LLM_only | Ubiquity | 92.222 | 0.000 | 0.000 | 1.000 | 0.000 | 100.0 | 1.000 |
| GPT 6.1 Sol High | LLM_only | Overall | 89.816 | 0.169 | 1.726 | 0.971 | 0.750 | — | — |
| DeepSeek v4.1 Flash High | Jev | Integrity | 98.148 | 0.000 | 0.000 | 1.000 | 0.000 | 100.0 | 1.000 |
| DeepSeek v4.1 Flash High | Jev | Essentiality | 88.148 | 0.000 | 0.000 | 1.000 | 0.000 | 100.0 | 1.000 |
| DeepSeek v4.1 Flash High | Jev | Singularity | 65.079 | 3.429 | 30.864 | 0.959 | 2.469 | 96.0 | 0.941 |
| DeepSeek v4.1 Flash High | Jev | Uniqueness | 91.111 | 0.000 | 0.000 | 1.000 | 0.000 | 100.0 | 1.000 |
| DeepSeek v4.1 Flash High | Jev | Completeness | 86.138 | 0.000 | 0.000 | 1.000 | 0.000 | 100.0 | 1.000 |
| DeepSeek v4.1 Flash High | Jev | Clarity | 70.705 | 0.023 | 17.847 | 0.979 | 2.293 | 96.0 | 0.934 |
| DeepSeek v4.1 Flash High | Jev | Focus | 83.942 | 8.188 | 100.151 | 0.840 | 4.762 | 92.0 | 0.795 |
| DeepSeek v4.1 Flash High | Jev | Ubiquity | 86.138 | 3.662 | 22.373 | 0.888 | 2.540 | 96.0 | 0.889 |
| DeepSeek v4.1 Flash High | Jev | Overall | 83.676 | 0.056 | 3.148 | 0.979 | 1.508 | — | — |
| DeepSeek v4.1 Flash High | LLM_only | Integrity | 98.148 | 0.000 | 0.000 | 1.000 | 0.000 | 100.0 | 1.000 |
| DeepSeek v4.1 Flash High | LLM_only | Essentiality | 90.370 | 0.000 | 0.000 | 1.000 | 0.000 | 100.0 | 1.000 |
| DeepSeek v4.1 Flash High | LLM_only | Singularity | 65.926 | 18.244 | 79.835 | 0.906 | 6.914 | 90.0 | 0.848 |
| DeepSeek v4.1 Flash High | LLM_only | Uniqueness | 84.233 | 10.288 | 92.593 | 0.887 | 3.704 | 94.0 | 0.851 |
| DeepSeek v4.1 Flash High | LLM_only | Completeness | 95.556 | 1.646 | 14.815 | 0.888 | 1.481 | 98.0 | 0.850 |
| DeepSeek v4.1 Flash High | LLM_only | Clarity | 92.028 | 9.469 | 154.884 | 0.444 | 8.959 | 86.0 | 0.313 |
| DeepSeek v4.1 Flash High | LLM_only | Focus | 90.802 | 13.214 | 69.547 | 0.782 | 4.198 | 94.0 | 0.728 |
| DeepSeek v4.1 Flash High | LLM_only | Ubiquity | 89.753 | 6.081 | 54.733 | 0.731 | 4.198 | 94.0 | 0.790 |
| DeepSeek v4.1 Flash High | LLM_only | Overall | 88.352 | 2.158 | 6.040 | 0.932 | 2.447 | — | — |
| QWen 3.8 Next (125B) High | Jev | Integrity | 98.148 | 0.000 | 0.000 | 1.000 | 0.000 | 100.0 | 1.000 |
| QWen 3.8 Next (125B) High | Jev | Essentiality | 88.148 | 0.000 | 0.000 | 1.000 | 0.000 | 100.0 | 1.000 |
| QWen 3.8 Next (125B) High | Jev | Singularity | 66.508 | 3.662 | 22.373 | 0.975 | 2.540 | 96.0 | 0.939 |
| QWen 3.8 Next (125B) High | Jev | Uniqueness | 94.074 | 6.584 | 59.259 | 0.833 | 2.963 | 96.0 | 0.736 |
| QWen 3.8 Next (125B) High | Jev | Completeness | 86.138 | 0.000 | 0.000 | 1.000 | 0.000 | 100.0 | 1.000 |
| QWen 3.8 Next (125B) High | Jev | Clarity | 63.219 | 19.079 | 89.403 | 0.892 | 8.272 | 86.0 | 0.797 |
| QWen 3.8 Next (125B) High | Jev | Focus | 85.176 | 12.761 | 79.575 | 0.851 | 4.762 | 90.0 | 0.723 |
| QWen 3.8 Next (125B) High | Jev | Ubiquity | 82.892 | 8.136 | 32.661 | 0.890 | 3.774 | 94.0 | 0.860 |
| QWen 3.8 Next (125B) High | Jev | Overall | 83.038 | 0.620 | 3.798 | 0.971 | 2.185 | — | — |
| QWen 3.8 Next (125B) High | LLM_only | Integrity | 98.148 | 0.000 | 0.000 | 1.000 | 0.000 | 100.0 | 1.000 |
| QWen 3.8 Next (125B) High | LLM_only | Essentiality | 89.630 | 1.646 | 14.815 | 0.970 | 1.481 | 98.0 | 0.930 |
| QWen 3.8 Next (125B) High | LLM_only | Singularity | 67.963 | 3.532 | 115.123 | 0.865 | 7.654 | 90.0 | 0.845 |
| QWen 3.8 Next (125B) High | LLM_only | Uniqueness | 80.265 | 3.359 | 30.234 | 0.969 | 2.116 | 96.0 | 0.919 |
| QWen 3.8 Next (125B) High | LLM_only | Completeness | 95.926 | 10.288 | 51.440 | 0.406 | 3.704 | 94.0 | 0.479 |
| QWen 3.8 Next (125B) High | LLM_only | Clarity | 81.693 | 0.840 | 7.559 | 0.988 | 1.058 | 98.0 | 0.953 |
| QWen 3.8 Next (125B) High | LLM_only | Focus | 86.252 | 61.785 | 271.647 | 0.355 | 12.734 | 80.0 | 0.423 |
| QWen 3.8 Next (125B) High | LLM_only | Ubiquity | 88.025 | 4.161 | 25.103 | 0.921 | 2.716 | 96.0 | 0.874 |
| QWen 3.8 Next (125B) High | LLM_only | Overall | 85.988 | 0.464 | 6.204 | 0.949 | 2.703 | — | — |

## 1.2 Tokens, time and observed charges

LLM usage comes from the final chat usage summary. Jev charge is the exact JSON value, cross-checked against executed-call chat lines where available. It excludes self-tests. k/m token displays are rounded approximations. Codex times are reported session durations; Claude wall times can include idle/interaction time. API duration is not available in the Codex summaries. Charges are the tools’ historical estimates, not independently verified invoices; Claude flags unknown-model pricing. Input and cached counters are preserved separately as reported, with no assumption that their definitions match across clients.

| Model | Skill | Run | Input tokens | Output tokens | Cached tokens | Wall/session min | API min | LLM USD | Jev USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DeepSeek v4.1 Flash High | Jev | 1 | 53,800 | 94,100 | 955,400 | 15.60 | 5.40 | 3.100000 | 0.085916 |
| DeepSeek v4.1 Flash High | Jev | 2 | 215,300 | 94,800 | 401,700 | 15.87 | 9.13 | 3.650000 | 0.085916 |
| DeepSeek v4.1 Flash High | Jev | 3 | 51,900 | 40,000 | 752,400 | 22.68 | 2.33 | 1.630000 | 0.085916 |
| DeepSeek v4.1 Flash High | LLM_only | 1 | 485,900 | 137,400 | 5,700,000 | 11.10 | 7.62 | 8.700000 | 0.000000 |
| DeepSeek v4.1 Flash High | LLM_only | 2 | 118,800 | 68,300 | 5,300,000 | 9.55 | 3.80 | 4.970000 | 0.000000 |
| DeepSeek v4.1 Flash High | LLM_only | 3 | 93,400 | 112,000 | 8,900,000 | 7.83 | 5.87 | 7.700000 | 0.000000 |
| QWen 3.8 Next (125B) High | Jev | 1 | 548,400 | 39,300 | 0 | 27.87 | 24.40 | 3.730000 | 0.085916 |
| QWen 3.8 Next (125B) High | Jev | 2 | 641,300 | 41,200 | 0 | 28.82 | 25.00 | 4.240000 | 0.085916 |
| QWen 3.8 Next (125B) High | Jev | 3 | 437,400 | 28,000 | 0 | 21.63 | 17.35 | 2.890000 | 0.085916 |
| QWen 3.8 Next (125B) High | LLM_only | 1 | 5,000,000 | 53,600 | 0 | 84.70 | 44.82 | 26.240000 | 0.000000 |
| QWen 3.8 Next (125B) High | LLM_only | 2 | 5,700,000 | 68,700 | 0 | 83.02 | 60.42 | 30.320000 | 0.000000 |
| QWen 3.8 Next (125B) High | LLM_only | 3 | 6,100,000 | 82,000 | 0 | 80.98 | 64.22 | 32.670000 | 0.000000 |
| GPT 6.1 Sol High | Jev | 1 | NA | NA | NA | NA | NA | NA | 0.085916 |
| GPT 6.1 Sol High | Jev | 2 | 75,597 | 7,253 | 436,096 | 5.20 | NA | 0.267334 | 0.085916 |
| GPT 6.1 Sol High | Jev | 3 | 38,667 | 7,378 | 375,680 | 5.20 | NA | 0.188682 | 0.085841 |
| GPT 6.1 Sol High | LLM_only | 1 | 107,485 | 9,018 | 1,589,632 | 5.70 | NA | 0.464113 | 0.000000 |
| GPT 6.1 Sol High | LLM_only | 2 | 130,765 | 7,783 | 1,516,032 | 5.40 | NA | 0.490963 | 0.000000 |
| GPT 6.1 Sol High | LLM_only | 3 | 72,552 | 9,770 | 1,146,880 | 5.10 | NA | 0.357492 | 0.000000 |

## 1.3 Mean resource use

Cells show mean (observed runs/3). Means use observed runs only; no zero is substituted for missing usage. GPT Sol + Jev has two LLM usage summaries. Total cost adds LLM and Jev charges within the same observed run before averaging. Times are seconds. Session cost comparisons across clients are provisional because billing and token definitions differ. Claude reports zero cache writes; Codex’s extracted summaries omit that counter.

| Model | Skill | Input tokens | Output tokens | Cached tokens | Wall/session s | API s | LLM USD | Jev USD | Total USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GPT 6.1 Sol High | Jev | 57,132.00 (2/3) | 7,315.50 (2/3) | 405,888.00 (2/3) | 312.00 (2/3) | NA (0/3) | 0.228008 (2/3) | 0.085891 (3/3) | 0.313886 (2/3) |
| GPT 6.1 Sol High | LLM_only | 103,600.67 (3/3) | 8,857.00 (3/3) | 1,417,514.67 (3/3) | 324.00 (3/3) | NA (0/3) | 0.437523 (3/3) | 0.000000 (3/3) | 0.437523 (3/3) |
| DeepSeek v4.1 Flash High | Jev | 107,000.00 (3/3) | 76,300.00 (3/3) | 703,166.67 (3/3) | 1,083.00 (3/3) | 337.33 (3/3) | 2.793333 (3/3) | 0.085916 (3/3) | 2.879249 (3/3) |
| DeepSeek v4.1 Flash High | LLM_only | 232,700.00 (3/3) | 105,900.00 (3/3) | 6,633,333.33 (3/3) | 569.67 (3/3) | 345.67 (3/3) | 7.123333 (3/3) | 0.000000 (3/3) | 7.123333 (3/3) |
| QWen 3.8 Next (125B) High | Jev | 542,366.67 (3/3) | 36,166.67 (3/3) | 0.00 (3/3) | 1,566.33 (3/3) | 1,335.00 (3/3) | 3.620000 (3/3) | 0.085916 (3/3) | 3.705916 (3/3) |
| QWen 3.8 Next (125B) High | LLM_only | 5,600,000.00 (3/3) | 68,100.00 (3/3) | 0.00 (3/3) | 4,974.00 (3/3) | 3,389.00 (3/3) | 29.743333 (3/3) | 0.000000 (3/3) | 29.743333 (3/3) |

<details>
<summary>Resource-use sample variances (tokens², seconds² or USD²)</summary>

| Model | Skill | Resource | Variance |
| --- | --- | --- | --- |
| GPT 6.1 Sol High | Jev | input | 681,912,450.00 |
| GPT 6.1 Sol High | Jev | output | 7,812.50 |
| GPT 6.1 Sol High | Jev | cached | 1,825,046,528.00 |
| GPT 6.1 Sol High | Jev | wall | 0.00 |
| GPT 6.1 Sol High | Jev | api | NA |
| GPT 6.1 Sol High | Jev | cost | 0.003093 |
| GPT 6.1 Sol High | LLM_only | input | 858,504,376.33 |
| GPT 6.1 Sol High | LLM_only | output | 1,006,483.00 |
| GPT 6.1 Sol High | LLM_only | cached | 56,286,582,101.33 |
| GPT 6.1 Sol High | LLM_only | wall | 324.00 |
| GPT 6.1 Sol High | LLM_only | api | NA |
| GPT 6.1 Sol High | LLM_only | cost | 0.004984 |
| DeepSeek v4.1 Flash High | Jev | input | 8,797,570,000.00 |
| DeepSeek v4.1 Flash High | Jev | output | 988,390,000.00 |
| DeepSeek v4.1 Flash High | Jev | cached | 78,463,863,333.33 |
| DeepSeek v4.1 Flash High | Jev | wall | 58,027.00 |
| DeepSeek v4.1 Flash High | Jev | api | 41,749.33 |
| DeepSeek v4.1 Flash High | Jev | cost | 1.090633 |
| DeepSeek v4.1 Flash High | LLM_only | input | 48,243,970,000.00 |
| DeepSeek v4.1 Flash High | LLM_only | output | 1,221,610,000.00 |
| DeepSeek v4.1 Flash High | LLM_only | cached | 3,893,333,333,333.33 |
| DeepSeek v4.1 Flash High | LLM_only | wall | 9,612.33 |
| DeepSeek v4.1 Flash High | LLM_only | api | 13,140.33 |
| DeepSeek v4.1 Flash High | LLM_only | cost | 3.727633 |
| QWen 3.8 Next (125B) High | Jev | input | 10,421,103,333.33 |
| QWen 3.8 Next (125B) High | Jev | output | 50,923,333.33 |
| QWen 3.8 Next (125B) High | Jev | cached | 0.00 |
| QWen 3.8 Next (125B) High | Jev | wall | 54,814.33 |
| QWen 3.8 Next (125B) High | Jev | api | 65,151.00 |
| QWen 3.8 Next (125B) High | Jev | cost | 0.464700 |
| QWen 3.8 Next (125B) High | LLM_only | input | 310,000,000,000.00 |
| QWen 3.8 Next (125B) High | LLM_only | output | 201,910,000.00 |
| QWen 3.8 Next (125B) High | LLM_only | cached | 0.00 |
| QWen 3.8 Next (125B) High | LLM_only | wall | 12,469.00 |
| QWen 3.8 Next (125B) High | LLM_only | api | 380,496.00 |
| QWen 3.8 Next (125B) High | LLM_only | cost | 10.585633 |

</details>

## 1.4 Jev processing and LLM handoff

Counts refer to bounded questions, not feature files or scenarios. Jev-decided = correct + violated. Undecided includes diagnostic role checks and moot provider checks that do not require LLM resolution; section 4.1 reconciles every run. Every run has 135 rule items. LLM_only reports 2,677 LLM items per run. Jev has three samples per call; those internal samples are distinct from the three independent skill runs.

| Model | Run | Calls | Failed calls | Items | Correct | Violated | Decided | Undecided | Sent to LLM | Jev input tokens | Jev seconds | Jev USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DeepSeek v4.1 Flash High | 1 | 939 | 0 | 2677 | 2302 | 219 | 2521 | 156 | 147 | 2045622 | 50.49 | 0.085916 |
| DeepSeek v4.1 Flash High | 2 | 939 | 0 | 2677 | 2303 | 223 | 2526 | 151 | 142 | 2045622 | 50.54 | 0.085916 |
| DeepSeek v4.1 Flash High | 3 | 939 | 0 | 2677 | 2306 | 219 | 2525 | 152 | 143 | 2045622 | 50.18 | 0.085916 |
| QWen 3.8 Next (125B) High | 1 | 939 | 0 | 2677 | 2303 | 219 | 2522 | 155 | 145 | 2045622 | 52.00 | 0.085916 |
| QWen 3.8 Next (125B) High | 2 | 939 | 0 | 2677 | 2304 | 221 | 2525 | 152 | 144 | 2045622 | 52.23 | 0.085916 |
| QWen 3.8 Next (125B) High | 3 | 939 | 0 | 2677 | 2303 | 223 | 2526 | 151 | 144 | 2045622 | 51.65 | 0.085916 |
| GPT 6.1 Sol High | 1 | 939 | 0 | 2677 | 2304 | 218 | 2522 | 155 | 146 | 2045622 | 49.06 | 0.085916 |
| GPT 6.1 Sol High | 2 | 939 | 0 | 2677 | 2301 | 220 | 2521 | 156 | 147 | 2045622 | 50.46 | 0.085916 |
| GPT 6.1 Sol High | 3 | 939 | 1 | 2677 | 2304 | 219 | 2523 | 154 | 145 | 2043829 | 49.58 | 0.085841 |

<details>
<summary>1.5 Mean Jev work and variance</summary>

Three observed runs for every row. Across all Jev runs, LLM semantic-item reduction is 94.59%. This measures question volume, not total token or elapsed-time savings.

| Model | Metric | Mean | Sample variance |
| --- | --- | --- | --- |
| GPT 6.1 Sol High | items | 2,677.00 | 0.00 |
| GPT 6.1 Sol High | correct | 2,303.00 | 3.00 |
| GPT 6.1 Sol High | violated | 219.00 | 1.00 |
| GPT 6.1 Sol High | decided | 2,522.00 | 1.00 |
| GPT 6.1 Sol High | undecided | 155.00 | 1.00 |
| GPT 6.1 Sol High | items_for_llm | 146.00 | 1.00 |
| GPT 6.1 Sol High | calls | 939.00 | 0.00 |
| GPT 6.1 Sol High | failed_calls | 0.33 | 0.33 |
| GPT 6.1 Sol High | input_tokens | 2,045,024.33 | 1,071,616.33 |
| GPT 6.1 Sol High | wall_seconds | 49.70 | 0.50 |
| GPT 6.1 Sol High | cost_usd | 0.085891 | 0.000000 |
| DeepSeek v4.1 Flash High | items | 2,677.00 | 0.00 |
| DeepSeek v4.1 Flash High | correct | 2,303.67 | 4.33 |
| DeepSeek v4.1 Flash High | violated | 220.33 | 5.33 |
| DeepSeek v4.1 Flash High | decided | 2,524.00 | 7.00 |
| DeepSeek v4.1 Flash High | undecided | 153.00 | 7.00 |
| DeepSeek v4.1 Flash High | items_for_llm | 144.00 | 7.00 |
| DeepSeek v4.1 Flash High | calls | 939.00 | 0.00 |
| DeepSeek v4.1 Flash High | failed_calls | 0.00 | 0.00 |
| DeepSeek v4.1 Flash High | input_tokens | 2,045,622.00 | 0.00 |
| DeepSeek v4.1 Flash High | wall_seconds | 50.40 | 0.04 |
| DeepSeek v4.1 Flash High | cost_usd | 0.085916 | 0.000000 |
| QWen 3.8 Next (125B) High | items | 2,677.00 | 0.00 |
| QWen 3.8 Next (125B) High | correct | 2,303.33 | 0.33 |
| QWen 3.8 Next (125B) High | violated | 221.00 | 4.00 |
| QWen 3.8 Next (125B) High | decided | 2,524.33 | 4.33 |
| QWen 3.8 Next (125B) High | undecided | 152.67 | 4.33 |
| QWen 3.8 Next (125B) High | items_for_llm | 144.33 | 0.33 |
| QWen 3.8 Next (125B) High | calls | 939.00 | 0.00 |
| QWen 3.8 Next (125B) High | failed_calls | 0.00 | 0.00 |
| QWen 3.8 Next (125B) High | input_tokens | 2,045,622.00 | 0.00 |
| QWen 3.8 Next (125B) High | wall_seconds | 51.96 | 0.09 |
| QWen 3.8 Next (125B) High | cost_usd | 0.085916 | 0.000000 |

</details>

## 1.6 Jev decisions before LLM resolution

Nominal agreement on all 2,677 original correct/violated/undecided bands, matched by item ID. This includes 184 diagnostic role records, which retain bands and mean probability vectors but not per-sample scalar p_samples. The earlier report incorrectly excluded those roles by requiring p_samples; the export itself was complete for bands. This evaluates Jev question decisions, not a separate Jev-only scenario score. The nine-run row pools repeated Jev execution associated with all three LLM groups, not nine independent Jev models.

| Run group | Runs | Common exported questions | Unanimous band % | Fleiss κ |
| --- | --- | --- | --- | --- |
| GPT 6.1 Sol High | 3 | 2677 | 99.03 | 0.974 |
| DeepSeek v4.1 Flash High | 3 | 2677 | 99.10 | 0.976 |
| QWen 3.8 Next (125B) High | 3 | 2677 | 98.99 | 0.973 |
| All nine Jev runs | 9 | 2677 | 98.24 | 0.973 |

## 2. Agreement between models using their three-run means

First average each model’s three runs within each file and attribute. Then compare the three model profiles. Var(model mean) is variance of their corpus averages; mean file variance measures model differences within matched files. Averaging repetitions can increase agreement; this table evaluates the mean-output protocol, while section 1 evaluates single-run stability.

| Skill | Attribute | Mean % | Var(model mean) pp² | Mean file variance pp² | ICC(A,1) |
| --- | --- | --- | --- | --- | --- |
| Jev | Integrity | 98.148 | 0.000 | 0.000 | 1.000 |
| Jev | Essentiality | 88.148 | 0.000 | 0.000 | 1.000 |
| Jev | Singularity | 65.444 | 0.877 | 17.106 | 0.978 |
| Jev | Uniqueness | 93.580 | 5.121 | 46.091 | 0.885 |
| Jev | Completeness | 86.138 | 0.000 | 0.000 | 1.000 |
| Jev | Clarity | 63.395 | 52.184 | 87.167 | 0.895 |
| Jev | Focus | 84.265 | 0.640 | 21.439 | 0.957 |
| Jev | Ubiquity | 85.232 | 4.176 | 13.676 | 0.941 |
| Jev | Overall | 83.044 | 0.396 | 2.592 | 0.980 |
| LLM_only | Integrity | 98.148 | 0.000 | 0.000 | 1.000 |
| LLM_only | Essentiality | 90.123 | 0.183 | 1.646 | 0.997 |
| LLM_only | Singularity | 68.374 | 7.172 | 87.186 | 0.896 |
| LLM_only | Uniqueness | 88.166 | 108.973 | 372.881 | 0.425 |
| LLM_only | Completeness | 96.337 | 1.102 | 33.242 | 0.470 |
| LLM_only | Clarity | 85.315 | 33.875 | 86.575 | 0.820 |
| LLM_only | Focus | 87.951 | 6.172 | 144.809 | 0.483 |
| LLM_only | Ubiquity | 90.000 | 4.451 | 40.055 | 0.807 |
| LLM_only | Overall | 88.052 | 3.731 | 14.517 | 0.836 |

## 2.1 Which models judge alike?

All model pairs, based on matched nine-file consensus profiles. Bias = first model − second model. Var(difference) measures how the model gap changes across files, in addition to its average shift.

| Skill | Model pair | Attribute | Spearman ρ | ICC(A,1) | MAE pp | Bias pp | Var(difference) pp² |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Jev | GPT 6.1 Sol High vs DeepSeek v4.1 Flash High | Integrity | 1.000 | 1.000 | 0.000 | 0.000 | 0.000 |
| Jev | GPT 6.1 Sol High vs DeepSeek v4.1 Flash High | Essentiality | 1.000 | 1.000 | 0.000 | 0.000 | 0.000 |
| Jev | GPT 6.1 Sol High vs DeepSeek v4.1 Flash High | Singularity | 0.996 | 0.983 | 2.628 | -0.335 | 28.788 |
| Jev | GPT 6.1 Sol High vs DeepSeek v4.1 Flash High | Uniqueness | 1.000 | 0.800 | 4.444 | 4.444 | 177.778 |
| Jev | GPT 6.1 Sol High vs DeepSeek v4.1 Flash High | Completeness | 1.000 | 1.000 | 0.000 | 0.000 | 0.000 |
| Jev | GPT 6.1 Sol High vs DeepSeek v4.1 Flash High | Clarity | 0.804 | 0.804 | 14.444 | -14.444 | 154.012 |
| Jev | GPT 6.1 Sol High vs DeepSeek v4.1 Flash High | Focus | 0.980 | 0.930 | 3.968 | -0.265 | 79.995 |
| Jev | GPT 6.1 Sol High vs DeepSeek v4.1 Flash High | Ubiquity | 0.915 | 0.970 | 2.011 | 0.529 | 13.631 |
| Jev | GPT 6.1 Sol High vs DeepSeek v4.1 Flash High | Overall | 0.983 | 0.966 | 2.648 | -1.259 | 8.313 |
| Jev | GPT 6.1 Sol High vs QWen 3.8 Next (125B) High | Integrity | 1.000 | 1.000 | 0.000 | 0.000 | 0.000 |
| Jev | GPT 6.1 Sol High vs QWen 3.8 Next (125B) High | Essentiality | 1.000 | 1.000 | 0.000 | 0.000 | 0.000 |
| Jev | GPT 6.1 Sol High vs QWen 3.8 Next (125B) High | Singularity | 0.970 | 0.990 | 1.764 | -1.764 | 14.767 |
| Jev | GPT 6.1 Sol High vs QWen 3.8 Next (125B) High | Uniqueness | 1.000 | 0.960 | 1.481 | 1.481 | 19.753 |
| Jev | GPT 6.1 Sol High vs QWen 3.8 Next (125B) High | Completeness | 1.000 | 1.000 | 0.000 | 0.000 | 0.000 |
| Jev | GPT 6.1 Sol High vs QWen 3.8 Next (125B) High | Clarity | 0.966 | 0.950 | 6.958 | -6.958 | 31.582 |
| Jev | GPT 6.1 Sol High vs QWen 3.8 Next (125B) High | Focus | 0.980 | 0.954 | 2.734 | -1.499 | 46.681 |
| Jev | GPT 6.1 Sol High vs QWen 3.8 Next (125B) High | Ubiquity | 0.943 | 0.935 | 3.774 | 3.774 | 21.855 |
| Jev | GPT 6.1 Sol High vs QWen 3.8 Next (125B) High | Overall | 0.967 | 0.987 | 1.330 | -0.621 | 2.997 |
| Jev | DeepSeek v4.1 Flash High vs QWen 3.8 Next (125B) High | Integrity | 1.000 | 1.000 | 0.000 | 0.000 | 0.000 |
| Jev | DeepSeek v4.1 Flash High vs QWen 3.8 Next (125B) High | Essentiality | 1.000 | 1.000 | 0.000 | 0.000 | 0.000 |
| Jev | DeepSeek v4.1 Flash High vs QWen 3.8 Next (125B) High | Singularity | 0.966 | 0.962 | 4.392 | -1.429 | 65.986 |
| Jev | DeepSeek v4.1 Flash High vs QWen 3.8 Next (125B) High | Uniqueness | 1.000 | 0.923 | 2.963 | -2.963 | 79.012 |
| Jev | DeepSeek v4.1 Flash High vs QWen 3.8 Next (125B) High | Completeness | 1.000 | 1.000 | 0.000 | 0.000 | 0.000 |
| Jev | DeepSeek v4.1 Flash High vs QWen 3.8 Next (125B) High | Clarity | 0.872 | 0.939 | 7.487 | 7.487 | 50.542 |
| Jev | DeepSeek v4.1 Flash High vs QWen 3.8 Next (125B) High | Focus | 1.000 | 0.987 | 1.235 | -1.235 | 13.717 |
| Jev | DeepSeek v4.1 Flash High vs QWen 3.8 Next (125B) High | Ubiquity | 0.965 | 0.923 | 3.245 | 3.245 | 28.641 |
| Jev | DeepSeek v4.1 Flash High vs QWen 3.8 Next (125B) High | Overall | 0.983 | 0.987 | 1.502 | 0.638 | 3.512 |
| LLM_only | GPT 6.1 Sol High vs DeepSeek v4.1 Flash High | Integrity | 1.000 | 1.000 | 0.000 | 0.000 | 0.000 |
| LLM_only | GPT 6.1 Sol High vs DeepSeek v4.1 Flash High | Essentiality | 1.000 | 1.000 | 0.000 | 0.000 | 0.000 |
| LLM_only | GPT 6.1 Sol High vs DeepSeek v4.1 Flash High | Singularity | 0.775 | 0.808 | 9.753 | 5.309 | 344.067 |
| LLM_only | GPT 6.1 Sol High vs DeepSeek v4.1 Flash High | Uniqueness | NA | -0.000 | 15.767 | 15.767 | 761.250 |
| LLM_only | GPT 6.1 Sol High vs DeepSeek v4.1 Flash High | Completeness | 0.425 | 0.480 | 4.444 | 1.975 | 78.326 |
| LLM_only | GPT 6.1 Sol High vs DeepSeek v4.1 Flash High | Clarity | 1.000 | 0.708 | 9.806 | -9.806 | 167.005 |
| LLM_only | GPT 6.1 Sol High vs DeepSeek v4.1 Flash High | Focus | 0.607 | 0.268 | 9.929 | -4.004 | 482.878 |
| LLM_only | GPT 6.1 Sol High vs DeepSeek v4.1 Flash High | Ubiquity | 0.748 | 0.830 | 2.469 | 2.469 | 54.870 |
| LLM_only | GPT 6.1 Sol High vs DeepSeek v4.1 Flash High | Overall | 0.650 | 0.770 | 4.030 | 1.464 | 34.140 |
| LLM_only | GPT 6.1 Sol High vs QWen 3.8 Next (125B) High | Integrity | 1.000 | 1.000 | 0.000 | 0.000 | 0.000 |
| LLM_only | GPT 6.1 Sol High vs QWen 3.8 Next (125B) High | Essentiality | 0.868 | 0.995 | 0.741 | 0.741 | 4.938 |
| LLM_only | GPT 6.1 Sol High vs QWen 3.8 Next (125B) High | Singularity | 0.902 | 0.949 | 4.753 | 3.272 | 87.071 |
| LLM_only | GPT 6.1 Sol High vs QWen 3.8 Next (125B) High | Uniqueness | NA | 0.000 | 19.735 | 19.735 | 957.773 |
| LLM_only | GPT 6.1 Sol High vs QWen 3.8 Next (125B) High | Completeness | 0.615 | 0.331 | 2.840 | 1.605 | 50.960 |
| LLM_only | GPT 6.1 Sol High vs QWen 3.8 Next (125B) High | Clarity | 1.000 | 0.998 | 0.529 | 0.529 | 2.520 |
| LLM_only | GPT 6.1 Sol High vs QWen 3.8 Next (125B) High | Focus | 0.743 | 0.494 | 10.071 | 0.547 | 322.620 |
| LLM_only | GPT 6.1 Sol High vs QWen 3.8 Next (125B) High | Ubiquity | 0.900 | 0.800 | 4.198 | 4.198 | 84.499 |
| LLM_only | GPT 6.1 Sol High vs QWen 3.8 Next (125B) High | Overall | 0.937 | 0.817 | 3.828 | 3.828 | 22.022 |
| LLM_only | DeepSeek v4.1 Flash High vs QWen 3.8 Next (125B) High | Integrity | 1.000 | 1.000 | 0.000 | 0.000 | 0.000 |
| LLM_only | DeepSeek v4.1 Flash High vs QWen 3.8 Next (125B) High | Essentiality | 0.868 | 0.995 | 0.741 | 0.741 | 4.938 |
| LLM_only | DeepSeek v4.1 Flash High vs QWen 3.8 Next (125B) High | Singularity | 0.933 | 0.935 | 6.235 | -2.037 | 108.951 |
| LLM_only | DeepSeek v4.1 Flash High vs QWen 3.8 Next (125B) High | Uniqueness | 1.000 | 0.959 | 3.968 | 3.968 | 62.358 |
| LLM_only | DeepSeek v4.1 Flash High vs QWen 3.8 Next (125B) High | Completeness | 0.841 | 0.522 | 4.568 | -0.370 | 87.654 |
| LLM_only | DeepSeek v4.1 Flash High vs QWen 3.8 Next (125B) High | Clarity | 1.000 | 0.686 | 10.335 | 10.335 | 186.196 |
| LLM_only | DeepSeek v4.1 Flash High vs QWen 3.8 Next (125B) High | Focus | 0.796 | 0.730 | 7.513 | 4.550 | 130.304 |
| LLM_only | DeepSeek v4.1 Flash High vs QWen 3.8 Next (125B) High | Ubiquity | 0.900 | 0.798 | 4.198 | 1.728 | 100.960 |
| LLM_only | DeepSeek v4.1 Flash High vs QWen 3.8 Next (125B) High | Overall | 0.828 | 0.901 | 2.982 | 2.364 | 16.643 |

## 2.2 Difference between skills

Jev minus LLM_only after averaging repetitions. Across models gives each model equal weight; no run-number pairing across skills is assumed.

| Model | Attribute | Jev mean % | LLM_only mean % | Bias pp | Var(difference) pp² | Spearman ρ | ICC(A,1) | MAE pp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GPT 6.1 Sol High | Integrity | 98.148 | 98.148 | 0.000 | 0.000 | 1.000 | 1.000 | 0.000 |
| GPT 6.1 Sol High | Essentiality | 88.148 | 90.370 | -2.222 | 44.444 | 0.818 | 0.956 | 2.222 |
| GPT 6.1 Sol High | Singularity | 64.744 | 71.235 | -6.490 | 285.862 | 0.792 | 0.828 | 7.972 |
| GPT 6.1 Sol High | Uniqueness | 95.556 | 100.000 | -4.444 | 177.778 | NA | 0.000 | 4.444 |
| GPT 6.1 Sol High | Completeness | 86.138 | 97.531 | -11.393 | 618.882 | 0.184 | 0.022 | 13.862 |
| GPT 6.1 Sol High | Clarity | 56.261 | 82.222 | -25.961 | 222.248 | 0.843 | 0.555 | 25.961 |
| GPT 6.1 Sol High | Focus | 83.677 | 86.799 | -3.122 | 325.800 | 0.840 | 0.634 | 9.471 |
| GPT 6.1 Sol High | Ubiquity | 86.667 | 92.222 | -5.556 | 72.222 | 0.826 | 0.768 | 5.556 |
| GPT 6.1 Sol High | Overall | 82.417 | 89.816 | -7.399 | 36.279 | 0.917 | 0.608 | 7.399 |
| DeepSeek v4.1 Flash High | Integrity | 98.148 | 98.148 | 0.000 | 0.000 | 1.000 | 1.000 | 0.000 |
| DeepSeek v4.1 Flash High | Essentiality | 88.148 | 90.370 | -2.222 | 44.444 | 0.818 | 0.956 | 2.222 |
| DeepSeek v4.1 Flash High | Singularity | 65.079 | 65.926 | -0.847 | 37.976 | 0.979 | 0.977 | 3.563 |
| DeepSeek v4.1 Flash High | Uniqueness | 91.111 | 84.233 | 6.878 | 187.705 | 0.651 | 0.857 | 6.878 |
| DeepSeek v4.1 Flash High | Completeness | 86.138 | 95.556 | -9.418 | 560.191 | 0.624 | 0.227 | 9.418 |
| DeepSeek v4.1 Flash High | Clarity | 70.705 | 92.028 | -21.323 | 380.209 | 0.821 | 0.448 | 21.323 |
| DeepSeek v4.1 Flash High | Focus | 83.942 | 90.802 | -6.861 | 169.651 | 0.900 | 0.770 | 6.861 |
| DeepSeek v4.1 Flash High | Ubiquity | 86.138 | 89.753 | -3.616 | 64.209 | 0.731 | 0.804 | 4.850 |
| DeepSeek v4.1 Flash High | Overall | 83.676 | 88.352 | -4.676 | 27.368 | 0.800 | 0.817 | 5.015 |
| QWen 3.8 Next (125B) High | Integrity | 98.148 | 98.148 | 0.000 | 0.000 | 1.000 | 1.000 | 0.000 |
| QWen 3.8 Next (125B) High | Essentiality | 88.148 | 89.630 | -1.481 | 19.753 | 0.994 | 0.980 | 1.481 |
| QWen 3.8 Next (125B) High | Singularity | 66.508 | 67.963 | -1.455 | 113.300 | 0.932 | 0.937 | 5.159 |
| QWen 3.8 Next (125B) High | Uniqueness | 94.074 | 80.265 | 13.810 | 470.295 | 0.651 | 0.569 | 13.810 |
| QWen 3.8 Next (125B) High | Completeness | 86.138 | 95.926 | -9.788 | 595.553 | 0.453 | 0.095 | 11.023 |
| QWen 3.8 Next (125B) High | Clarity | 63.219 | 81.693 | -18.474 | 196.762 | 0.917 | 0.693 | 18.474 |
| QWen 3.8 Next (125B) High | Focus | 85.176 | 86.252 | -1.076 | 99.835 | 0.910 | 0.872 | 4.850 |
| QWen 3.8 Next (125B) High | Ubiquity | 82.892 | 88.025 | -5.132 | 66.427 | 0.836 | 0.856 | 5.132 |
| QWen 3.8 Next (125B) High | Overall | 83.038 | 85.988 | -2.950 | 11.210 | 0.996 | 0.926 | 3.598 |
| Across models | Integrity | 98.148 | 98.148 | 0.000 | 0.000 | 1.000 | 1.000 | 0.000 |
| Across models | Essentiality | 88.148 | 90.123 | -1.975 | 35.117 | 0.994 | 0.965 | 1.975 |
| Across models | Singularity | 65.444 | 68.374 | -2.931 | 81.893 | 0.921 | 0.948 | 4.741 |
| Across models | Uniqueness | 93.580 | 88.166 | 5.414 | 146.564 | 0.651 | 0.790 | 6.402 |
| Across models | Completeness | 86.138 | 96.337 | -10.200 | 567.438 | 0.476 | 0.122 | 11.434 |
| Across models | Clarity | 63.395 | 85.315 | -21.919 | 205.232 | 0.913 | 0.592 | 21.919 |
| Across models | Focus | 84.265 | 87.951 | -3.686 | 125.390 | 0.873 | 0.815 | 6.355 |
| Across models | Ubiquity | 85.232 | 90.000 | -4.768 | 42.916 | 0.817 | 0.855 | 4.768 |
| Across models | Overall | 83.044 | 88.052 | -5.008 | 19.868 | 0.967 | 0.814 | 5.132 |

## 3. Comparison with the two human experts

The primary conceptual comparisons are QABAGE Clarity ↔ human clarity and QABAGE Singularity ↔ human singularity. Clarity overlaps partially and Singularity is the closest conceptual match; neither has identical scoring rules. Human completeness concerns source coverage, while QABAGE Completeness concerns internal references and starting state, so it has no validated human agreement comparison. Relevance, coverage and hallucination counts also have no QABAGE counterpart. Focus overlaps one aspect of human clarity and is not separately rated; no synthetic mapping is introduced for the other attributes. No Overall QABAGE–human quality agreement is computed.

## 3.1 Human–human baseline

Nine selected files, native 1–5 scale. Variances are rating-points². Quadratic weighted Cohen κ uses the original integer dimension ratings. Human–human agreement is a reference, not a mathematical ceiling on model–human agreement.

| Dimension | A mean | B mean | A variance | B variance | Var(A−B) | Spearman ρ | ICC(A,1) | MAE | Weighted κ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| relevance | 4.889 | 4.778 | 0.111 | 0.194 | 0.111 | 0.661 | 0.636 | 0.111 | 0.609 |
| clarity | 4.333 | 4.556 | 0.500 | 0.278 | 0.194 | 0.806 | 0.724 | 0.222 | 0.700 |
| completeness | 4.333 | 4.333 | 0.250 | 1.250 | 1.000 | 0.488 | 0.360 | 0.667 | 0.333 |
| singularity | 4.333 | 4.889 | 0.750 | 0.111 | 0.778 | 0.227 | 0.077 | 0.556 | 0.069 |

## 3.2 Model and skill means versus each expert

Primary comparison: Spearman rank correlation on nine matched files. Δρ subtracts the human A–B correlation for the same dimension; it is a descriptive difference, not a significance test. All-model skill profiles average nine runs; both-skills profile averages all 18. A+B mean is a consensus reference, not an independent third expert. 95% percentile intervals use a paired bootstrap stratified by input type (2,000 replicates); parentheses give defined/attempted replicates. These small-sample diagnostics do not reproduce the constrained original sampling design.

| Model / skill | Attribute | Human reference | Spearman ρ | Δρ vs A–B | 95% bootstrap interval |
| --- | --- | --- | --- | --- | --- |
| GPT 6.1 Sol High / Jev | Clarity | A | 0.330 | -0.476 | [-0.448, 0.850] (1999/2000) |
| GPT 6.1 Sol High / Jev | Clarity | B | 0.391 | -0.415 | [-0.187, 0.759] (1999/2000) |
| GPT 6.1 Sol High / Jev | Clarity | A+B mean | 0.392 | -0.415 | [-0.363, 0.871] (1997/2000) |
| GPT 6.1 Sol High / Jev | Singularity | A | 0.551 | 0.324 | [-0.487, 0.947] (2000/2000) |
| GPT 6.1 Sol High / Jev | Singularity | B | 0.206 | -0.021 | [-0.109, 0.524] (1381/2000) |
| GPT 6.1 Sol High / Jev | Singularity | A+B mean | 0.571 | 0.343 | [-0.286, 0.885] (2000/2000) |
| GPT 6.1 Sol High / LLM_only | Clarity | A | 0.440 | -0.366 | [-0.484, 0.930] (1998/2000) |
| GPT 6.1 Sol High / LLM_only | Clarity | B | 0.474 | -0.332 | [-0.146, 0.953] (1997/2000) |
| GPT 6.1 Sol High / LLM_only | Clarity | A+B mean | 0.495 | -0.311 | [-0.299, 0.959] (2000/2000) |
| GPT 6.1 Sol High / LLM_only | Singularity | A | 0.657 | 0.429 | [-0.126, 0.960] (2000/2000) |
| GPT 6.1 Sol High / LLM_only | Singularity | B | 0.279 | 0.051 | [0.105, 0.603] (1388/2000) |
| GPT 6.1 Sol High / LLM_only | Singularity | A+B mean | 0.682 | 0.455 | [-0.041, 0.889] (2000/2000) |
| DeepSeek v4.1 Flash High / Jev | Clarity | A | 0.373 | -0.433 | [-0.415, 0.917] (1999/2000) |
| DeepSeek v4.1 Flash High / Jev | Clarity | B | 0.487 | -0.320 | [-0.106, 0.854] (1999/2000) |
| DeepSeek v4.1 Flash High / Jev | Clarity | A+B mean | 0.457 | -0.349 | [-0.317, 0.960] (1997/2000) |
| DeepSeek v4.1 Flash High / Jev | Singularity | A | 0.553 | 0.326 | [-0.308, 0.938] (2000/2000) |
| DeepSeek v4.1 Flash High / Jev | Singularity | B | 0.207 | -0.020 | [-0.109, 0.551] (1407/2000) |
| DeepSeek v4.1 Flash High / Jev | Singularity | A+B mean | 0.573 | 0.346 | [-0.132, 0.889] (2000/2000) |
| DeepSeek v4.1 Flash High / LLM_only | Clarity | A | 0.440 | -0.366 | [-0.378, 0.926] (1999/2000) |
| DeepSeek v4.1 Flash High / LLM_only | Clarity | B | 0.474 | -0.332 | [-0.146, 0.953] (1996/2000) |
| DeepSeek v4.1 Flash High / LLM_only | Clarity | A+B mean | 0.495 | -0.311 | [-0.299, 0.962] (2000/2000) |
| DeepSeek v4.1 Flash High / LLM_only | Singularity | A | 0.616 | 0.389 | [-0.177, 0.947] (2000/2000) |
| DeepSeek v4.1 Flash High / LLM_only | Singularity | B | 0.206 | -0.021 | [-0.109, 0.524] (1416/2000) |
| DeepSeek v4.1 Flash High / LLM_only | Singularity | A+B mean | 0.627 | 0.400 | [-0.121, 0.885] (2000/2000) |
| QWen 3.8 Next (125B) High / Jev | Clarity | A | 0.330 | -0.476 | [-0.479, 0.906] (1999/2000) |
| QWen 3.8 Next (125B) High / Jev | Clarity | B | 0.391 | -0.415 | [-0.214, 0.877] (1999/2000) |
| QWen 3.8 Next (125B) High / Jev | Clarity | A+B mean | 0.392 | -0.415 | [-0.373, 0.925] (1999/2000) |
| QWen 3.8 Next (125B) High / Jev | Singularity | A | 0.586 | 0.359 | [-0.270, 0.918] (2000/2000) |
| QWen 3.8 Next (125B) High / Jev | Singularity | B | 0.207 | -0.020 | [-0.109, 0.531] (1423/2000) |
| QWen 3.8 Next (125B) High / Jev | Singularity | A+B mean | 0.601 | 0.374 | [-0.123, 0.885] (2000/2000) |
| QWen 3.8 Next (125B) High / LLM_only | Clarity | A | 0.440 | -0.366 | [-0.414, 0.930] (1997/2000) |
| QWen 3.8 Next (125B) High / LLM_only | Clarity | B | 0.474 | -0.332 | [-0.116, 0.953] (1994/2000) |
| QWen 3.8 Next (125B) High / LLM_only | Clarity | A+B mean | 0.495 | -0.311 | [-0.270, 0.962] (1998/2000) |
| QWen 3.8 Next (125B) High / LLM_only | Singularity | A | 0.616 | 0.389 | [-0.190, 0.960] (2000/2000) |
| QWen 3.8 Next (125B) High / LLM_only | Singularity | B | 0.275 | 0.048 | [0.104, 0.577] (1404/2000) |
| QWen 3.8 Next (125B) High / LLM_only | Singularity | A+B mean | 0.646 | 0.418 | [-0.121, 0.889] (2000/2000) |
| All models / Jev | Clarity | A | 0.329 | -0.478 | [-0.538, 0.906] (2000/2000) |
| All models / Jev | Clarity | B | 0.433 | -0.373 | [-0.105, 0.877] (1996/2000) |
| All models / Jev | Clarity | A+B mean | 0.408 | -0.399 | [-0.370, 0.930] (1999/2000) |
| All models / Jev | Singularity | A | 0.551 | 0.324 | [-0.442, 0.947] (2000/2000) |
| All models / Jev | Singularity | B | 0.206 | -0.021 | [-0.109, 0.531] (1427/2000) |
| All models / Jev | Singularity | A+B mean | 0.571 | 0.343 | [-0.229, 0.885] (2000/2000) |
| All models / LLM_only | Clarity | A | 0.440 | -0.366 | [-0.433, 0.930] (1999/2000) |
| All models / LLM_only | Clarity | B | 0.474 | -0.332 | [-0.116, 0.953] (1999/2000) |
| All models / LLM_only | Clarity | A+B mean | 0.495 | -0.311 | [-0.304, 0.973] (1999/2000) |
| All models / LLM_only | Singularity | A | 0.645 | 0.418 | [-0.123, 0.960] (2000/2000) |
| All models / LLM_only | Singularity | B | 0.274 | 0.047 | [0.104, 0.562] (1432/2000) |
| All models / LLM_only | Singularity | A+B mean | 0.671 | 0.444 | [-0.121, 0.889] (2000/2000) |
| Both skills / all models | Clarity | A | 0.329 | -0.478 | [-0.555, 0.915] (1999/2000) |
| Both skills / all models | Clarity | B | 0.433 | -0.373 | [-0.105, 0.877] (1995/2000) |
| Both skills / all models | Clarity | A+B mean | 0.408 | -0.399 | [-0.362, 0.925] (2000/2000) |
| Both skills / all models | Singularity | A | 0.581 | 0.354 | [-0.442, 0.956] (2000/2000) |
| Both skills / all models | Singularity | B | 0.274 | 0.047 | [0.104, 0.562] (1407/2000) |
| Both skills / all models | Singularity | A+B mean | 0.615 | 0.388 | [-0.124, 0.889] (2000/2000) |

## 3.3 Exploratory absolute agreement after scale conversion

**Exploratory only:** transform each file pass rate p to 1 + 4p/100. This aligns numeric endpoints without validating equivalence to anchored human ratings. Variances are now rating-points². ΔVar subtracts the variance of A−B differences; ΔICC subtracts A–B ICC for the same dimension. These are descriptive gaps without significance claims. Weighted κ rounds both transformed scores and human consensus to 1–5 integers using Python ties-to-even; rounding loses information. Do not interpret these values as validation of a human proxy.

| Model / skill | Attribute | Human | Converted mean | Model variance | Human variance | Var(difference) | ΔVar vs A–B | Bias | MAE | ICC(A,1) | ΔICC vs A–B | Weighted κ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GPT 6.1 Sol High / Jev | Clarity | A | 3.250 | 1.166 | 0.500 | 1.032 | 0.838 | -1.083 | 1.132 | 0.233 | -0.491 | 0.189 |
| GPT 6.1 Sol High / Jev | Clarity | B | 3.250 | 1.166 | 0.278 | 0.957 | 0.763 | -1.305 | 1.330 | 0.160 | -0.564 | 0.136 |
| GPT 6.1 Sol High / Jev | Clarity | A+B mean | 3.250 | 1.166 | 0.340 | 0.946 | 0.752 | -1.194 | 1.219 | 0.198 | -0.526 | 0.088 |
| GPT 6.1 Sol High / Jev | Singularity | A | 3.590 | 1.217 | 0.750 | 0.715 | -0.062 | -0.744 | 0.966 | 0.513 | 0.436 | 0.509 |
| GPT 6.1 Sol High / Jev | Singularity | B | 3.590 | 1.217 | 0.111 | 1.180 | 0.402 | -1.299 | 1.299 | 0.051 | -0.026 | 0.072 |
| GPT 6.1 Sol High / Jev | Singularity | A+B mean | 3.590 | 1.217 | 0.236 | 0.753 | -0.024 | -1.021 | 1.132 | 0.290 | 0.213 | 0.245 |
| GPT 6.1 Sol High / LLM_only | Clarity | A | 4.289 | 0.929 | 0.500 | 0.796 | 0.601 | -0.044 | 0.563 | 0.472 | -0.252 | 0.400 |
| GPT 6.1 Sol High / LLM_only | Clarity | B | 4.289 | 0.929 | 0.278 | 0.818 | 0.623 | -0.267 | 0.563 | 0.328 | -0.396 | 0.308 |
| GPT 6.1 Sol High / LLM_only | Clarity | A+B mean | 4.289 | 0.929 | 0.340 | 0.758 | 0.564 | -0.156 | 0.563 | 0.423 | -0.301 | 0.160 |
| GPT 6.1 Sol High / LLM_only | Singularity | A | 3.849 | 1.526 | 0.750 | 0.635 | -0.143 | -0.484 | 0.706 | 0.673 | 0.596 | 0.571 |
| GPT 6.1 Sol High / LLM_only | Singularity | B | 3.849 | 1.526 | 0.111 | 1.424 | 0.647 | -1.040 | 1.040 | 0.083 | 0.006 | 0.086 |
| GPT 6.1 Sol High / LLM_only | Singularity | A+B mean | 3.849 | 1.526 | 0.236 | 0.835 | 0.057 | -0.762 | 0.873 | 0.412 | 0.335 | 0.299 |
| DeepSeek v4.1 Flash High / Jev | Clarity | A | 3.828 | 1.352 | 0.500 | 1.073 | 0.878 | -0.505 | 0.900 | 0.392 | -0.332 | 0.291 |
| DeepSeek v4.1 Flash High / Jev | Clarity | B | 3.828 | 1.352 | 0.278 | 1.065 | 0.870 | -0.727 | 0.900 | 0.277 | -0.447 | 0.220 |
| DeepSeek v4.1 Flash High / Jev | Clarity | A+B mean | 3.828 | 1.352 | 0.340 | 1.020 | 0.826 | -0.616 | 0.900 | 0.343 | -0.381 | 0.100 |
| DeepSeek v4.1 Flash High / Jev | Singularity | A | 3.603 | 1.170 | 0.750 | 0.649 | -0.129 | -0.730 | 0.952 | 0.534 | 0.457 | 0.377 |
| DeepSeek v4.1 Flash High / Jev | Singularity | B | 3.603 | 1.170 | 0.111 | 1.131 | 0.353 | -1.286 | 1.286 | 0.054 | -0.023 | 0.048 |
| DeepSeek v4.1 Flash High / Jev | Singularity | A+B mean | 3.603 | 1.170 | 0.236 | 0.695 | -0.083 | -1.008 | 1.119 | 0.303 | 0.226 | 0.140 |
| DeepSeek v4.1 Flash High / LLM_only | Clarity | A | 4.681 | 0.285 | 0.500 | 0.313 | 0.119 | 0.348 | 0.496 | 0.542 | -0.182 | 0.444 |
| DeepSeek v4.1 Flash High / LLM_only | Clarity | B | 4.681 | 0.285 | 0.278 | 0.331 | 0.137 | 0.126 | 0.407 | 0.428 | -0.296 | 0.211 |
| DeepSeek v4.1 Flash High / LLM_only | Clarity | A+B mean | 4.681 | 0.285 | 0.340 | 0.274 | 0.079 | 0.237 | 0.407 | 0.541 | -0.183 | 0.100 |
| DeepSeek v4.1 Flash High / LLM_only | Singularity | A | 3.637 | 1.272 | 0.750 | 0.644 | -0.133 | -0.696 | 0.869 | 0.566 | 0.489 | 0.509 |
| DeepSeek v4.1 Flash High / LLM_only | Singularity | B | 3.637 | 1.272 | 0.111 | 1.224 | 0.446 | -1.252 | 1.252 | 0.057 | -0.020 | 0.072 |
| DeepSeek v4.1 Flash High / LLM_only | Singularity | A+B mean | 3.637 | 1.272 | 0.236 | 0.740 | -0.038 | -0.974 | 1.036 | 0.324 | 0.247 | 0.245 |
| QWen 3.8 Next (125B) High / Jev | Clarity | A | 3.529 | 1.219 | 0.500 | 1.032 | 0.838 | -0.805 | 1.051 | 0.305 | -0.419 | 0.222 |
| QWen 3.8 Next (125B) High / Jev | Clarity | B | 3.529 | 1.219 | 0.278 | 0.985 | 0.791 | -1.027 | 1.150 | 0.209 | -0.515 | 0.172 |
| QWen 3.8 Next (125B) High / Jev | Clarity | A+B mean | 3.529 | 1.219 | 0.340 | 0.960 | 0.766 | -0.916 | 1.051 | 0.261 | -0.463 | 0.038 |
| QWen 3.8 Next (125B) High / Jev | Singularity | A | 3.660 | 1.397 | 0.750 | 0.789 | 0.012 | -0.673 | 0.895 | 0.540 | 0.463 | 0.509 |
| QWen 3.8 Next (125B) High / Jev | Singularity | B | 3.660 | 1.397 | 0.111 | 1.343 | 0.565 | -1.229 | 1.229 | 0.058 | -0.019 | 0.072 |
| QWen 3.8 Next (125B) High / Jev | Singularity | A+B mean | 3.660 | 1.397 | 0.236 | 0.872 | 0.094 | -0.951 | 1.062 | 0.312 | 0.235 | 0.245 |
| QWen 3.8 Next (125B) High / LLM_only | Clarity | A | 4.268 | 0.963 | 0.500 | 0.813 | 0.619 | -0.066 | 0.584 | 0.472 | -0.252 | 0.400 |
| QWen 3.8 Next (125B) High / LLM_only | Clarity | B | 4.268 | 0.963 | 0.278 | 0.825 | 0.631 | -0.288 | 0.584 | 0.337 | -0.387 | 0.351 |
| QWen 3.8 Next (125B) High / LLM_only | Clarity | A+B mean | 4.268 | 0.963 | 0.340 | 0.771 | 0.576 | -0.177 | 0.584 | 0.426 | -0.298 | 0.217 |
| QWen 3.8 Next (125B) High / LLM_only | Singularity | A | 3.719 | 1.244 | 0.750 | 0.550 | -0.228 | -0.615 | 0.837 | 0.625 | 0.548 | 0.571 |
| QWen 3.8 Next (125B) High / LLM_only | Singularity | B | 3.719 | 1.244 | 0.111 | 1.176 | 0.398 | -1.170 | 1.170 | 0.069 | -0.008 | 0.080 |
| QWen 3.8 Next (125B) High / LLM_only | Singularity | A+B mean | 3.719 | 1.244 | 0.236 | 0.668 | -0.110 | -0.893 | 1.004 | 0.369 | 0.292 | 0.277 |
| All models / Jev | Clarity | A | 3.536 | 1.204 | 0.500 | 1.004 | 0.809 | -0.798 | 1.028 | 0.314 | -0.410 | 0.264 |
| All models / Jev | Clarity | B | 3.536 | 1.204 | 0.278 | 0.961 | 0.766 | -1.020 | 1.127 | 0.216 | -0.508 | 0.229 |
| All models / Jev | Clarity | A+B mean | 3.536 | 1.204 | 0.340 | 0.934 | 0.739 | -0.909 | 1.028 | 0.269 | -0.455 | 0.089 |
| All models / Jev | Singularity | A | 3.618 | 1.242 | 0.750 | 0.698 | -0.079 | -0.716 | 0.938 | 0.533 | 0.456 | 0.509 |
| All models / Jev | Singularity | B | 3.618 | 1.242 | 0.111 | 1.198 | 0.421 | -1.271 | 1.271 | 0.054 | -0.022 | 0.072 |
| All models / Jev | Singularity | A+B mean | 3.618 | 1.242 | 0.236 | 0.754 | -0.024 | -0.993 | 1.104 | 0.304 | 0.227 | 0.245 |
| All models / LLM_only | Clarity | A | 4.413 | 0.662 | 0.500 | 0.577 | 0.383 | 0.079 | 0.472 | 0.530 | -0.194 | 0.400 |
| All models / LLM_only | Clarity | B | 4.413 | 0.662 | 0.278 | 0.595 | 0.400 | -0.143 | 0.472 | 0.386 | -0.338 | 0.308 |
| All models / LLM_only | Clarity | A+B mean | 4.413 | 0.662 | 0.340 | 0.537 | 0.343 | -0.032 | 0.472 | 0.493 | -0.231 | 0.160 |
| All models / LLM_only | Singularity | A | 3.735 | 1.251 | 0.750 | 0.514 | -0.264 | -0.598 | 0.804 | 0.646 | 0.569 | 0.640 |
| All models / LLM_only | Singularity | B | 3.735 | 1.251 | 0.111 | 1.179 | 0.401 | -1.154 | 1.154 | 0.072 | -0.005 | 0.095 |
| All models / LLM_only | Singularity | A+B mean | 3.735 | 1.251 | 0.236 | 0.652 | -0.126 | -0.876 | 0.971 | 0.383 | 0.306 | 0.338 |
| Both skills / all models | Clarity | A | 3.974 | 0.851 | 0.500 | 0.708 | 0.514 | -0.359 | 0.697 | 0.459 | -0.266 | 0.400 |
| Both skills / all models | Clarity | B | 3.974 | 0.851 | 0.278 | 0.696 | 0.501 | -0.581 | 0.746 | 0.312 | -0.412 | 0.267 |
| Both skills / all models | Clarity | A+B mean | 3.974 | 0.851 | 0.340 | 0.653 | 0.459 | -0.470 | 0.697 | 0.401 | -0.323 | 0.143 |
| Both skills / all models | Singularity | A | 3.676 | 1.214 | 0.750 | 0.573 | -0.205 | -0.657 | 0.871 | 0.596 | 0.519 | 0.640 |
| Both skills / all models | Singularity | B | 3.676 | 1.214 | 0.111 | 1.156 | 0.378 | -1.213 | 1.213 | 0.063 | -0.014 | 0.095 |
| Both skills / all models | Singularity | A+B mean | 3.676 | 1.214 | 0.236 | 0.670 | -0.108 | -0.935 | 1.038 | 0.347 | 0.270 | 0.338 |

## 3.4 Sensitivity to previous gold-authoring exposure

Exclude R003 because its source appears in the saved gold selection, indicating previous reference-authoring exposure by the annotators. Report the change in rank correlation on the remaining files; this is a sensitivity analysis, not a second independent dataset.

| Model / skill | Attribute | Human | Files | Spearman ρ | Change from full sample |
| --- | --- | --- | --- | --- | --- |
| GPT 6.1 Sol High / Jev | Clarity | A | 8 | 0.367 | 0.037 |
| GPT 6.1 Sol High / Jev | Clarity | B | 8 | 0.384 | -0.007 |
| GPT 6.1 Sol High / Jev | Clarity | A+B mean | 8 | 0.428 | 0.036 |
| GPT 6.1 Sol High / Jev | Singularity | A | 8 | 0.582 | 0.031 |
| GPT 6.1 Sol High / Jev | Singularity | B | 8 | 0.166 | -0.040 |
| GPT 6.1 Sol High / Jev | Singularity | A+B mean | 8 | 0.597 | 0.026 |
| GPT 6.1 Sol High / LLM_only | Clarity | A | 8 | 0.389 | -0.051 |
| GPT 6.1 Sol High / LLM_only | Clarity | B | 8 | 0.407 | -0.067 |
| GPT 6.1 Sol High / LLM_only | Clarity | A+B mean | 8 | 0.453 | -0.042 |
| GPT 6.1 Sol High / LLM_only | Singularity | A | 8 | 0.712 | 0.055 |
| GPT 6.1 Sol High / LLM_only | Singularity | B | 8 | 0.254 | -0.025 |
| GPT 6.1 Sol High / LLM_only | Singularity | A+B mean | 8 | 0.735 | 0.053 |
| DeepSeek v4.1 Flash High / Jev | Clarity | A | 8 | 0.277 | -0.096 |
| DeepSeek v4.1 Flash High / Jev | Clarity | B | 8 | 0.387 | -0.100 |
| DeepSeek v4.1 Flash High / Jev | Clarity | A+B mean | 8 | 0.380 | -0.077 |
| DeepSeek v4.1 Flash High / Jev | Singularity | A | 8 | 0.586 | 0.032 |
| DeepSeek v4.1 Flash High / Jev | Singularity | B | 8 | 0.167 | -0.040 |
| DeepSeek v4.1 Flash High / Jev | Singularity | A+B mean | 8 | 0.601 | 0.027 |
| DeepSeek v4.1 Flash High / LLM_only | Clarity | A | 8 | 0.389 | -0.051 |
| DeepSeek v4.1 Flash High / LLM_only | Clarity | B | 8 | 0.407 | -0.067 |
| DeepSeek v4.1 Flash High / LLM_only | Clarity | A+B mean | 8 | 0.453 | -0.042 |
| DeepSeek v4.1 Flash High / LLM_only | Singularity | A | 8 | 0.660 | 0.044 |
| DeepSeek v4.1 Flash High / LLM_only | Singularity | B | 8 | 0.166 | -0.040 |
| DeepSeek v4.1 Flash High / LLM_only | Singularity | A+B mean | 8 | 0.663 | 0.036 |
| QWen 3.8 Next (125B) High / Jev | Clarity | A | 8 | 0.367 | 0.037 |
| QWen 3.8 Next (125B) High / Jev | Clarity | B | 8 | 0.384 | -0.007 |
| QWen 3.8 Next (125B) High / Jev | Clarity | A+B mean | 8 | 0.428 | 0.036 |
| QWen 3.8 Next (125B) High / Jev | Singularity | A | 8 | 0.582 | -0.004 |
| QWen 3.8 Next (125B) High / Jev | Singularity | B | 8 | 0.166 | -0.041 |
| QWen 3.8 Next (125B) High / Jev | Singularity | A+B mean | 8 | 0.597 | -0.004 |
| QWen 3.8 Next (125B) High / LLM_only | Clarity | A | 8 | 0.389 | -0.051 |
| QWen 3.8 Next (125B) High / LLM_only | Clarity | B | 8 | 0.407 | -0.067 |
| QWen 3.8 Next (125B) High / LLM_only | Clarity | A+B mean | 8 | 0.453 | -0.042 |
| QWen 3.8 Next (125B) High / LLM_only | Singularity | A | 8 | 0.660 | 0.044 |
| QWen 3.8 Next (125B) High / LLM_only | Singularity | B | 8 | 0.249 | -0.026 |
| QWen 3.8 Next (125B) High / LLM_only | Singularity | A+B mean | 8 | 0.689 | 0.043 |
| All models / Jev | Clarity | A | 8 | 0.365 | 0.037 |
| All models / Jev | Clarity | B | 8 | 0.436 | 0.003 |
| All models / Jev | Clarity | A+B mean | 8 | 0.451 | 0.043 |
| All models / Jev | Singularity | A | 8 | 0.582 | 0.031 |
| All models / Jev | Singularity | B | 8 | 0.166 | -0.040 |
| All models / Jev | Singularity | A+B mean | 8 | 0.597 | 0.026 |
| All models / LLM_only | Clarity | A | 8 | 0.389 | -0.051 |
| All models / LLM_only | Clarity | B | 8 | 0.407 | -0.067 |
| All models / LLM_only | Clarity | A+B mean | 8 | 0.453 | -0.042 |
| All models / LLM_only | Singularity | A | 8 | 0.694 | 0.049 |
| All models / LLM_only | Singularity | B | 8 | 0.247 | -0.026 |
| All models / LLM_only | Singularity | A+B mean | 8 | 0.717 | 0.046 |
| Both skills / all models | Clarity | A | 8 | 0.365 | 0.037 |
| Both skills / all models | Clarity | B | 8 | 0.436 | 0.003 |
| Both skills / all models | Clarity | A+B mean | 8 | 0.451 | 0.043 |
| Both skills / all models | Singularity | A | 8 | 0.617 | 0.036 |
| Both skills / all models | Singularity | B | 8 | 0.247 | -0.026 |
| Both skills / all models | Singularity | A+B mean | 8 | 0.652 | 0.037 |

## 4. Matched corpus and provenance

The ZIP sampling manifest is present and its nine file SHA-256 values match the archived sampled features. Those features match the paper packet and saved raw outputs. All 18 exports match scenario titles and steps at recorded source lines, and their final verdict counts reproduce exported aggregates. Exports lack original input hashes, so this establishes exported-content identity rather than attesting every analyzed input byte. The archived sampling script specifies a constrained, seeded design; a default seed does not prove the seed used for the historical invocation.

| Rating ID | Input type | Source item | Scenarios | Previously in gold |
| --- | --- | --- | --- | --- |
| R003 | rfps | rfp_0007 | 6 | yes |
| R012 | user_stories | us_0006 | 5 | no |
| R013 | rfps | rfp_0021 | 6 | no |
| R016 | requirements | req_0016 | 5 | no |
| R023 | requirements | req_0022 | 7 | no |
| R031 | user_stories | us_0021 | 6 | no |
| R043 | requirements | req_0018 | 4 | no |
| R052 | user_stories | us_0018 | 6 | no |
| R063 | rfps | rfp_0022 | 5 | no |

## 4.1 Audit of provenance, retained records and handoff

The original exports and chats predate this comparison. The 184-record omission was an error in this analysis extractor: it required p_samples even though role questions use mean probability vectors. That error has been corrected; all 2,677 bands per Jev run are now included. It did not alter the scenario-rate tables. The directory was subsequently renamed to analysis; the generator now follows its containing directory instead of hardcoding initial_analysis.

The undecided items not routed to the LLM are accounted for exactly. Diagnostic roles are retained with a low-confidence flag and do not decide the main rule-based Integrity verdict. Moot establishes questions ask whether another scenario supplies a starting state; when the parent confidently says no unstated state is needed, that provider check cannot affect Completeness and is pruned. They are neither lost nor silently resolved by the LLM. The exact skipped count ranges from 7 to 10.

| Model | Run | Retained Jev records | All role records | Undecided diagnostic roles | Undecided moot providers | Sent to LLM | Total undecided |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DeepSeek v4.1 Flash High | 1 | 2677 | 184 | 2 | 7 | 147 | 156 |
| DeepSeek v4.1 Flash High | 2 | 2677 | 184 | 2 | 7 | 142 | 151 |
| DeepSeek v4.1 Flash High | 3 | 2677 | 184 | 2 | 7 | 143 | 152 |
| QWen 3.8 Next (125B) High | 1 | 2677 | 184 | 2 | 8 | 145 | 155 |
| QWen 3.8 Next (125B) High | 2 | 2677 | 184 | 1 | 7 | 144 | 152 |
| QWen 3.8 Next (125B) High | 3 | 2677 | 184 | 2 | 5 | 144 | 151 |
| GPT 6.1 Sol High | 1 | 2677 | 184 | 2 | 7 | 146 | 155 |
| GPT 6.1 Sol High | 2 | 2677 | 184 | 1 | 8 | 147 | 156 |
| GPT 6.1 Sol High | 3 | 2677 | 184 | 2 | 7 | 145 | 154 |

The routing policy is explicit in [decide.py](../../../qabage-gherkin-jev/scripts/decide.py) (finalize and prune_dependent), and [aggregate.py](../../../qabage-gherkin-jev/scripts/aggregate.py) excludes moot providers from state-establishment findings. This is expected behavior, but a blanket statement that the LLM resolves every undecided question would be inaccurate.

### Failed Jev call

GPT Sol + Jev run 3 has one failed **call sample**, containing five questions for R043.feature (F07). Each question retains two successful samples, so all 2,677 questions have an answer and unanswered_items remains zero. The duplicate and title questions were confidently correct; three provider questions were confidently violated (does_not_establish), so none of these five required LLM fallback. This follows finalize: use the successful samples; only zero-success questions are marked unanswered. The failure exception and sample ordinal were not retained in the final export and cannot be recovered from the chat summary.

| Model | Run | Question ID | Call ID | Successful samples | Failed samples | Retained probabilities | Band | Final evaluator |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GPT 6.1 Sol High | 3 | F07:SC02~SC03:duplicate | F07:SC02~SC03 | 2 | 1 | [0, 0] | correct | jev |
| GPT 6.1 Sol High | 3 | F07:SC02~SC03:titles_same | F07:SC02~SC03 | 2 | 1 | [0.04, 0.04] | correct | jev |
| GPT 6.1 Sol High | 3 | F07:SC02:S4<SC03:establishes | F07:SC02~SC03 | 2 | 1 | [1, 1] | violated | jev |
| GPT 6.1 Sol High | 3 | F07:SC03:S4<SC02:establishes | F07:SC02~SC03 | 2 | 1 | [1, 1] | violated | jev |
| GPT 6.1 Sol High | 3 | F07:SC03:S5<SC02:establishes | F07:SC02~SC03 | 2 | 1 | [1, 1] | violated | jev |

The [run-3 chat](../deininger-Sol_6.1_High-Jev-run_3/codex-session-01a139a7-0fd6-7fd2-9b8c-6309dedd6d13.md) reports the failure and explicitly says every item received a successful answer. A failed call is not the same unit as a failed question or an unanswered item.

### Ubiquity evaluator labels and the scope of traceability

Every LLM-only Deininger run contains passing Ubiquity verdicts incorrectly attributed to Jev. The supplied LLM aggregator hardcoded ["jev"] for the no-violation branch; the hybrid aggregator contained the same fallback. This pre-existing metadata bug does not change pass/fail scores. The local generators have been corrected to derive that branch’s evaluator list from the recorded suite term-pair decisions, or rule if there are no pairs. Historical JSON/Excel exports remain unchanged as evidence; the corrected attribution for the affected LLM-only verdicts is llm, supported by their retained suite pairs. Fresh exports made with the corrected code will carry that provenance.

| Model | Run | Incorrect Jev scenario labels | Actual term-pair evaluator | LLM item records | LLM records without reasons |
| --- | --- | --- | --- | --- | --- |
| DeepSeek v4.1 Flash High | 1 | 46 | llm | 2677 | 2635 |
| DeepSeek v4.1 Flash High | 2 | 44 | llm | 2677 | 2620 |
| DeepSeek v4.1 Flash High | 3 | 44 | llm | 2677 | 2620 |
| QWen 3.8 Next (125B) High | 1 | 45 | llm | 2677 | 2607 |
| QWen 3.8 Next (125B) High | 2 | 43 | llm | 2677 | 2608 |
| QWen 3.8 Next (125B) High | 3 | 44 | llm | 2677 | 2611 |
| GPT 6.1 Sol High | 1 | 46 | llm | 2677 | 2626 |
| GPT 6.1 Sol High | 2 | 46 | llm | 2677 | 2618 |
| GPT 6.1 Sol High | 3 | 46 | llm | 2677 | 2626 |

There is also a real limit to the broader “every decision traces to a rule, a probability or a reason” claim. LLM-only is configured with reasons=defects; passing labels, diagnostic roles and establishes checks need not have reasons. All have retained labels/evaluators, but a label alone is not a probability or an explanation. The honest claim is: exported decisions retain rule evidence, Jev band/probability evidence, or LLM labels with reasons where required by the policy. A stronger all-decision explanation guarantee requires a prospective logging change; absent reasons cannot be reconstructed as historical evidence.

### Uniqueness: confirmed disagreements and what remains unvalidated

These pairs are flagged by DeepSeek LLM-only in at least two runs but not by the DeepSeek hybrid majority. The shown Jev probability and band are from hybrid run 1; all three hybrid decisions are counted. The pair questions exist in both skills: these cases are evaluator disagreements, not missing pair candidates. Confident correct bands bypass LLM review, which explains why changing the answering LLM cannot repair these particular hybrid outcomes.

| Corpus | Feature | Pair | LLM-only duplicate votes | Hybrid duplicate votes | Run-1 P(duplicate) | Run-1 band | Reviewer evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Deininger | R023.feature | F05:SC06~SC07:duplicate | 3/3 | 0/3 | 0.2633 | correct | No Uniqueness labels |
| Deininger | R052.feature | F08:SC01~SC04:duplicate | 2/3 | 0/3 | 0.1567 | correct | No Uniqueness labels |
| Deininger | R052.feature | F08:SC01~SC05:duplicate | 2/3 | 0/3 | 0.2433 | correct | No Uniqueness labels |
| Deininger | R052.feature | F08:SC04~SC05:duplicate | 2/3 | 0/3 | 0.2367 | correct | No Uniqueness labels |
| QABAGE-v2 | can_be_configured.feature | F05:SC01~SC02:duplicate | 2/3 | 0/3 | 0.2467 | correct | Data.xlsx H19=no, H20=no (mapped title/body similarity 0.994, 0.994) |
| QABAGE-v2 | multiple_site_support.feature | F16:SC01~SC03:duplicate | 3/3 | 0/3 | 0.2 | correct | Data.xlsx H24=no, H26=no (mapped title/body similarity 1.0, 1.0) |

The other QABAGE corpus supplies reviewer Uniqueness labels for the two displayed additional pairs; the saved row mapping uses title/body similarity, not a direct pair annotation. Deininger has no reviewer Uniqueness labels, so duplicate recall against its experts cannot be calculated. The current disagreements are candidate errors, not a held-out improvement result. No duplicate thresholds or prompts were tuned to these examples. A prospective improvement should be frozen using a development set, then compared on separate, independently annotated held-out pairs, reporting duplicate precision and recall as well as LLM workload. These already-inspected examples cannot serve as an untouched holdout.

### Human rubric alignment

The often-quoted Singularity κ≈0.069 is **human A versus human B** on the nine Deininger whole-output ratings, not QABAGE-versus-human agreement. Low agreement and ceiling-heavy scores make this a weak reference, but that statistic alone does not establish the cause or prove all validation impossible. The paper rubric asks one behavior per scenario; the QABAGE implementation separately evaluates multi-purpose events, chained When/Then blocks and separable Then results. Essentiality also has its own action-count rules. Align and pilot those constructs before collecting new QABAGE labels; keep the original paper labels unchanged and restrict the present comparison to the correspondences already disclosed. New labels should identify scenario/step/pair units, support a verdict with cited text, and distinguish distinct outcomes, data-only duplicates and meaningful precondition differences. Independently blinded agreement should be assessed before adjudication. Completeness source coverage must remain separate from QABAGE internal completeness.

### Limits on interpretation

Three repeats describe observed stability; they cannot establish strict determinism or guarantee future behavior. File averaging can hide scenario-level disagreement, which is why section 1 also reports verdict agreement. Shared deterministic rules and, in the Jev skill, a shared Jev model can increase agreement independently of LLM similarity. Historical Ubiquity provenance errors are audited above and are not evidence of billed Jev calls. All score calculations use final verdicts rather than provenance labels. Jev-band diagnostics now include every exported question. Human validation remains limited to two partially corresponding constructs, nine outputs and high human scores with ties. No significance tests, universal model ranking or cross-attribute reliability claim is made.

### Reproduce this single report

```sh
python3 evaluation/Deininger_et_Slany_2026/analysis/evaluate_all_runs.py
```

Python 3.10+ and the standard library suffice. Paths resolve relative to the script, so an absolute script path works from any directory. `--root` accepts another Deininger directory; `--output` changes the Markdown destination; `--human-mode rank` omits the exploratory converted-scale table. The script reads JSON verdicts and CSV reviewer ratings, scans `.md` and `.txt` chats, validates joins and counts, computes all tables, and writes only one Markdown file. The optional other-corpus audit reads sibling QABAGE-v2 DeepSeek exports and reviewer mapping/Data.xlsx when present. It does not modify inputs or regenerate legacy artifacts. All arithmetic uses unrounded counts; tables round only at presentation. Bootstrap seed is 20261014. No clock timestamp or machine-specific path is embedded, so identical available inputs, options and Python behavior yield identical output bytes.

<details>
<summary>Input and generator SHA-256</summary>

| Relative path | SHA-256 |
| --- | --- |
| ../Deininger_et_Slany_2026-features_sample_50.zip | b9ead2cf517e89f5d42e968e11a448a7fa6afdb59b9d6a8bf30a15451c7c4c95 |
| ../Wautelet_et_al._2023/DeepSeek-llm_eval_run_1/qabage-DeepSeek-llm_eval_run_1.json | 8387f1968a837c2194ddb423df2f4ee94e2adb605db9656c7e84fcd485e3582e |
| ../Wautelet_et_al._2023/DeepSeek-llm_eval_run_2/qabage-DeepSeek-llm_eval_run_2.json | 711522e4c6a14696b66b53f8c35c158c4203dfaf547a059c1ff5a53f31a2daeb |
| ../Wautelet_et_al._2023/DeepSeek-llm_eval_run_3/qabage-DeepSeek-llm_eval_run_3.json | 0992b7df542c69a4c81233268aed70901075328ad38d25b8ae0c9c78ee1b646c |
| ../Wautelet_et_al._2023/analysis/inputs/Data.xlsx | ab97a97ab04131c0f4e14587a100ae97d42a92d6fd1a23f011660ec023d8f41a |
| ../Wautelet_et_al._2023/analysis/metrics.json | 47c5a8cc6ccb608e3ff4a4118be354e4841321b463ad3296c80f9a47fd5a3114 |
| ../Wautelet_et_al._2023/deepseek-4.1-flash-jev_eval_run_1/qabage_run_1.json | 582c1a865a91dccc88d239baa0aeea4dddabb136d3e318726cd7bb5a30b3ead7 |
| ../Wautelet_et_al._2023/deepseek-4.1-flash-jev_eval_run_2/qabage_run_2.json | b976a4d214457c5165de6cb4c50fcefdf7d0eac59508865ff527995be8359e93 |
| ../Wautelet_et_al._2023/deepseek-4.1-flash-jev_eval_run_3/qabage_run_3.json | 6a5aa2d17078dad8a8774851634eebb7afd2ad4b75e2b3c7ad400066a660d0ef |
| analysis/evaluate_all_runs.py | fd5940addf06fa14cfb28e93ebffe7ae6c2eb05a84cd513077146f8ceca11e2f |
| analysis/inputs/calibration_key.csv | 11db62d57ada7e9012a1a99a5a796cda337ce4537610dff75e676282f2f7613b |
| analysis/inputs/calibration_packet.md | 7d7b2cac174bf3f3c075422ea8b7bec80feaeb87431ff1231277809c5afaf8f9 |
| analysis/inputs/gold_selection.csv | b783f7b683473ba7cd92b636fd440502afdc22802ce75adc0b061294fd6f6ef0 |
| analysis/inputs/human_A.csv | ee0ac70f5bd5d1c36b0c1aa2095269cf20b950f9d72b0ee53ca9d17d715dd1f5 |
| analysis/inputs/human_B.csv | 5cbd571dff05928d651df3ca85b3ae9ff444267fca048e80ebbd74b15057fc81 |
| analysis/inputs/human_rubric.md | b305bea4aea47935a828cd048863d19e76a22b46e7b7ca43cd9c8638c1c52716 |
| analysis/inputs/raw/0dfb67dd8abd0073.json | 6cd2fc3099b4c90d3db5e2235096d381a64db124df06f33e2c743b8a15cf9f8a |
| analysis/inputs/raw/0e281a2dccd8f262.json | 47ecec17c61264cdd06b3131df30963f51a13dba107ca54edd7e53dedd8bfb90 |
| analysis/inputs/raw/41cfc1bf3c460bc5.json | 2d7e9a1a94f0a9241988b19ed0185fdc3b1f6dcccb834a3379557167db801a86 |
| analysis/inputs/raw/4b413734b0feb221.json | b8aaaeadfda5bf971f1b9ac196cdd6f573c5b94730cbe6e085f846324e2e0eff |
| analysis/inputs/raw/a4b8bff85a3c40f2.json | fab4e97bb11a7482737ad3dd11deb2c75e42224d00f7456ba7b5944977fc1730 |
| analysis/inputs/raw/a8d80693ee27f45f.json | 8ba1e8afbce22c7e65030eaf0e6361f44e3d476958d324506d30eb9ac976e73e |
| analysis/inputs/raw/a90d07301868d29b.json | dabf924438bdd2f0023c9a02549249f1c39aaa16e9c076699abb30bafb82a9db |
| analysis/inputs/raw/cbc1dffa71dbee58.json | 39e7d0af8db5f9cbe3c61e1662cc1351daa1a85922b5d619cd9d9aacf283c7ee |
| analysis/inputs/raw/da478693c696e8b2.json | f975be6c8868ef58bcfea4a5a3c10fc9a15302dfcd8e444a934ecab3702a77a4 |
| deininger-DeepSeek_v4.1_Flash_High-Jev-run_1/2026-10-14-091701-command-messageqabage-gherkin-jevcommand-mess.txt | 1aa43a81bf91607160fc30792836cb847ee161576a28d74dd73439fa00672b6a |
| deininger-DeepSeek_v4.1_Flash_High-Jev-run_1/qabage.json | 6d59f079321858549f300d30849b7db84360d9763e559b20d6bacc7b1db9ce5a |
| deininger-DeepSeek_v4.1_Flash_High-Jev-run_2/2026-10-14-091737-command-messageqabage-gherkin-jevcommand-mess.txt | 3f1226d64ca7ed39969a5ee4edfc0d2d167d4053f9d47ce773e1184620bd1303 |
| deininger-DeepSeek_v4.1_Flash_High-Jev-run_2/qabage.json | 805c46822c7893c10fd6987ce9f3edcf75728b81e2ae408bb0a74db69cf69248 |
| deininger-DeepSeek_v4.1_Flash_High-Jev-run_3/2026-10-14-092429-command-messageqabage-gherkin-jevcommand-mess.txt | 734ef85ff286fdf314b1dd4d00bdd8b5628190197d1b31acce304f9a150de7b5 |
| deininger-DeepSeek_v4.1_Flash_High-Jev-run_3/qabage.json | b96289be21cfc44e9489c031564f1a8d1a38c4655c51f1d0677b04f55dd28876 |
| deininger-DeepSeek_v4.1_Flash_High-LLM_only-run_1/2026-10-14-094047-command-messageqabage-gherkin-llmcommand-mess.txt | 335bfc15b11e94813cf6317c2f29b3a967a504bbd8fed91cc4ee252fcf410f48 |
| deininger-DeepSeek_v4.1_Flash_High-LLM_only-run_1/qabage.json | 0a683e4cd12fd04ae9fd5a991690da9baade20360e285d4104cd0603be3407da |
| deininger-DeepSeek_v4.1_Flash_High-LLM_only-run_2/2026-10-14-093939-command-messageqabage-gherkin-llmcommand-mess.txt | f6bb6608fdb5afe6208479ea68b5947889c71ecab8c15caf8e8e2801946997b1 |
| deininger-DeepSeek_v4.1_Flash_High-LLM_only-run_2/qabage.json | a0b9aa9caea8db8bd77214d395673b9e7aec873c4c58a33771967d0dceff0519 |
| deininger-DeepSeek_v4.1_Flash_High-LLM_only-run_3/2026-10-14-093852-command-messageqabage-gherkin-llmcommand-mess.txt | 57e65044e00319f2251eae4bff716f24435d4e4ac7665b53467f3160bfd62c4d |
| deininger-DeepSeek_v4.1_Flash_High-LLM_only-run_3/qabage.json | 5d197467236de3aec3be63e597c2a03575737a8e314806ffe93e096390beaaf3 |
| deininger-QWen_3.8_Next_High-Jev-run_1/2026-10-14-083931-command-messageqabage-gherkin-jevcommand-mess.txt | a0e0dd0e5c0ada7a68b6d39d38b1c141f793e2488de49ebf7fc8d70e2f580947 |
| deininger-QWen_3.8_Next_High-Jev-run_1/qabage.json | 22d986932bdc5f080f366886e7a3b0334f0c0cc5b6972e969d8bb5b02688eae5 |
| deininger-QWen_3.8_Next_High-Jev-run_2/2026-10-14-084038-command-messageqabage-gherkin-jevcommand-mess.txt | c10e46044b479044e944554b3a0e92996b916dc53787c631cc3e277be5f486fa |
| deininger-QWen_3.8_Next_High-Jev-run_2/qabage.json | 2959828cefa9d4f9fe820479f71376dea135482828ddf0a0eabc5ee95ef57b4b |
| deininger-QWen_3.8_Next_High-Jev-run_3/2026-10-14-083338-command-messageqabage-gherkin-jevcommand-mess.txt | 7b7642465e7ae162eee0b249e9d913bd2ca83fa396f4fd98de18a589190b0c9a |
| deininger-QWen_3.8_Next_High-Jev-run_3/qabage.json | 0fa78b3c6c0dcf6e3b354440aff488fa656c7d5079634a1ca6fc72332ecf2e79 |
| deininger-QWen_3.8_Next_High-LLM_only-run_1/2026-10-14-075938-command-messageqabage-gherkin-llmcommand-mess.txt | 04b079ef53fccbeaa9de0973e3c92bf2c7b39c5826439a2d6d85ea5336ea2e93 |
| deininger-QWen_3.8_Next_High-LLM_only-run_1/qabage.json | b411d82233d77b89512519eb600fb125613f2c0de713934d480a996ea22059aa |
| deininger-QWen_3.8_Next_High-LLM_only-run_2/2026-10-14-075816-command-messageqabage-gherkin-llmcommand-mess.txt | 9e642406b8a79e82af8d78106fa4130e9d28f9e3b2c3e65477c9d42ab2fdee8b |
| deininger-QWen_3.8_Next_High-LLM_only-run_2/qabage.json | 86559b6b1f0fd4de0e06a8048136698dc739bf4610afdb997c1c9203b3497edb |
| deininger-QWen_3.8_Next_High-LLM_only-run_3/2026-10-14-075604-command-messageqabage-gherkin-llmcommand-mess.txt | 0ae4cf1268f2b30c18f95536865ffff51a1acb289d82459f9d9d5e6119005c2d |
| deininger-QWen_3.8_Next_High-LLM_only-run_3/qabage.json | fc63ba60538151732f16e71c05739fb51e228ead1e06438db702c1ddcfea4c46 |
| deininger-Sol_6.1_High-Jev-run_1/codex-session-01a13488-9178-7c73-91ec-7ebb09216c2d.md | d87fc63a1e4db2be9f9e531412d736e7f7200775e4d3af09443a24d6eaf76f47 |
| deininger-Sol_6.1_High-Jev-run_1/qabage.json | 6dcff3997e3638eac9bad0ade4fc695fdc5ccc3aa2b73593b1e3f280543908b3 |
| deininger-Sol_6.1_High-Jev-run_2/codex-session-01a139a6-e47b-71d2-912f-4471a95fe9e9.md | e9b89686d194700371ce6e0ffc02731225ff063aaf689c79acbdf6d21f109973 |
| deininger-Sol_6.1_High-Jev-run_2/qabage.json | 4c5f502feddf26871f6295ae760c4f7239b0efcf50289e6e31f18db9c7f4b94a |
| deininger-Sol_6.1_High-Jev-run_3/codex-session-01a139a7-0fd6-7fd2-9b8c-6309dedd6d13.md | 6343acc5519e6e3acc175ad6e3632fa40ab94fdd2d6f272d50642260a2a21a88 |
| deininger-Sol_6.1_High-Jev-run_3/qabage.json | b67dd3ea79379a75dd4f9056b5ac320255052c0b34116ecffb3d9591257d0422 |
| deininger-Sol_6.1_High-LLM_only-run_1/codex-session-01a13554-8295-7ec2-b62b-11c659232506.md | daa2aad1da299dd38d37ab7a2c044aa093fa764ea193659e927303ec6ac3aaec |
| deininger-Sol_6.1_High-LLM_only-run_1/qabage.json | c676063fd0a24d1f322d8bd6daf0f9821ca72591ffbffb78eecbecfc6116d60e |
| deininger-Sol_6.1_High-LLM_only-run_2/codex-session-01a13554-b913-76a1-84f2-d6804982a41d.md | 81b6fc504f3f2c41651755535415794479147d5a38e94dd4d7d2c1e3fd81efd9 |
| deininger-Sol_6.1_High-LLM_only-run_2/qabage.json | 4b454e1a0915980471efd50d342655d3bf3376a12553e97c8711bd1fdcc838ff |
| deininger-Sol_6.1_High-LLM_only-run_3/codex-session-01a13554-e668-70e2-85c4-0e413352874d.md | 996e06c2d7590a4ba418c75698ab4a34656cf892a94933edc00bbdc0403e083b |
| deininger-Sol_6.1_High-LLM_only-run_3/qabage.json | e64132ca9eb3c025dc25b9b1617bad5b6f0d677c9566d360dae78fc230be8c13 |

</details>
