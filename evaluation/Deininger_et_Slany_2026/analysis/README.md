# Deininger evaluation analysis

Start with [evaluation.md](evaluation.md), the generated report for three answering
LLMs × two tools × three repetitions (18 runs), on nine files and 50 scenarios.
The [Wiki explanation](../../../wiki/Evaluation-Deininger.md) covers the design,
statistics, human-rubric correspondence, findings and limitations.

From repository root, regenerate to a separate destination:

```sh
python3 evaluation/Deininger_et_Slany_2026/analysis/evaluate_all_runs.py --output /tmp/qabage-deininger-reproduced.md
```

Python 3.10+ and the standard library suffice. No API key or network is needed.
Omitting `--output` replaces `evaluation.md`. Use `--human-mode rank` to omit the
exploratory conversion from scenario percentages to the human 1–5 scale.

| Input | Purpose |
| --- | --- |
| `../deininger-*-run_*/qabage.json` | Final verdicts and recorded Jev metadata for all 18 runs. |
| One `.md`/`.txt` transcript per run | Recorded agent usage, duration and charge estimates. |
| `../../Deininger_et_Slany_2026-features_sample_50.zip` | Selected input features, sampling manifest/record and candidate population. |
| `inputs/human_A.csv`, `human_B.csv` | Original reviewer ratings. |
| `inputs/human_rubric.md` | Source-based scoring definitions and anchors. |
| `inputs/calibration_key.csv`, `calibration_packet.md` | Generation/source mapping and blinded rating material. |
| `inputs/gold_selection.csv` | Prior gold-authoring exposure for sensitivity analysis. |
| `inputs/raw/` | Nine original generated-output records for content verification. |
| Sibling Wautelet corpus and its analysis inputs | Additional duplicate-disagreement audit and reviewer evidence, when present. |

Excel exports are retained for inspection but are not inputs to this generator.
The report includes SHA-256 hashes and a fixed-seed bootstrap. Missing usage is
kept unavailable. Historical evaluator-metadata errors remain in the original
exports and are explained in the provenance audit. Packaging repairs only input
paths, generated source links and reproduction instructions; result formulas and
original run outputs are unchanged.

See [Reproducing the analyses](../../../wiki/Reproducing-the-Analyses.md) for both
corpora and input extraction. Lasting changes to generated analysis belong in
`evaluate_all_runs.py`, followed by regeneration.
