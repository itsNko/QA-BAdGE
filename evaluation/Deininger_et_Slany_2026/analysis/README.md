# Deininger evaluation

Start with [evaluation.md](evaluation.md). It contains the complete analysis and
all tables for three LLMs, two skills and three repetitions per combination
(18 runs): repeat stability, model and skill agreement, resource use, Jev
processing and comparison with the two human reviewers.

## Files and directories

| Path | Purpose |
| --- | --- |
| `evaluation.md` | Generated report; the single result document to review. |
| `evaluate_all_runs.py` | Standalone Python script that extracts data, checks matching inputs, calculates statistics and generates the report. |
| `README.md` | This guide to the retained files and reproduction steps. |
| `inputs/` | Saved reference data needed to reproduce and audit the human comparison. |
| `inputs/human_A.csv` | Original ratings from human reviewer A. |
| `inputs/human_B.csv` | Original ratings from human reviewer B. |
| `inputs/human_rubric.md` | Definitions and scoring anchors used by the human reviewers; documents why some QABAGE attributes cannot be compared directly. |
| `inputs/calibration_key.csv` | Links reviewer rating IDs to source items, output hashes and generation metadata. |
| `inputs/calibration_packet.md` | Blinded packet containing the source requirements and generated Gherkin shown to the reviewers. |
| `inputs/gold_selection.csv` | Identifies sources previously used for human reference authoring; supports the report's exclusion sensitivity analysis. |
| `inputs/raw/` | Nine original generated-output JSON records, named by the hashes in the calibration key; verifies that the reviewed and evaluated content matches. |

The earlier pilot scripts, duplicate QABAGE exports and `results/` directory
have been removed. The retained reference inputs are read by the current script.

## Inputs outside this directory

These remain in the parent `Deininger/` directory and are required for reproduction:

| Path | Purpose |
| --- | --- |
| `../deininger-*-run_*/qabage.json` | Final verdicts, counts and Jev execution metadata for each of the 18 runs. |
| `../deininger-*-run_*/*.md` or `*.txt` | One chat extraction per run; supplies recorded LLM tokens, durations and charges, plus Jev charge cross-checks. |
| `../features_sample_50.zip` | Sample manifest and evaluated feature files; validates the nine-file, 50-scenario corpus and its file hashes. |

The run folders' Excel exports and `../reproduction.zip` are not read by this
script. They remain outside the scope of this directory cleanup.

## Regenerate the report

From the repository root:

```sh
python3 Deininger/analysis/evaluate_all_runs.py
```

From this directory:

```sh
python3 evaluate_all_runs.py
```

Python 3.10+ and the standard library are sufficient. No installation, API key,
model call or network connection is needed. The script locates its inputs
relative to its own location and writes only `evaluation.md` by default.
Regeneration replaces that report, so make lasting analysis changes in the
generator rather than editing the report directly.

Optional arguments:

| Argument | Effect |
| --- | --- |
| `--output PATH` | Writes the report to a different Markdown file. |
| `--root PATH` | Reads a different `Deininger/` directory with the same structure. |
| `--human-mode rank` | Omits the exploratory conversion of QABAGE percentages to the human 1–5 scale. |
| `--human-mode exploratory` | Default: includes rank comparisons and the explicitly exploratory absolute-agreement table. |

Identical inputs and options produce identical report bytes under the same
Python behavior. The report includes input and generator SHA-256 hashes and
uses a fixed seed for bootstrap intervals. Missing usage remains unavailable;
in particular, GPT Sol's first Jev run lacks an LLM usage summary. Human
agreement uses nine whole-file ratings, with Clarity and Singularity as the
two conceptual comparisons.

The report also contains a provenance audit reconciling Jev diagnostic records,
undecided items, provider pruning and the failed call sample. Historical exports
are preserved, including their documented Ubiquity evaluator-label bug. The
corrected local skill aggregators use recorded evaluators for future exports.

When available, the duplicate-detection audit additionally reads the sibling
`qabage-skill-v2/` DeepSeek run JSONs, its `analysis/metrics.json` reviewer row
mapping, and `qabage-skill-v1-deepseek/analysis/Data.xlsx`. Their hashes are
included in the report. The main Deininger analysis remains reproducible without
these optional other-corpus inputs; its report then omits that evidence.
