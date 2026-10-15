# Wautelet evaluation analysis

Read [QABAGE_RUN_ANALYSIS.md](QABAGE_RUN_ANALYSIS.md) for the narrative and
[tables.md](tables.md) for the generated tables. The
[Wiki explanation](../../../wiki/Evaluation-Wautelet.md) describes the design,
findings and evidence limits. `QABAGE_SKILL_CHANGES.md` documents method and
corpus changes; `super-summary.md` is a brief interpretation.

The manifest identifies 18 run JSONs, the QWen usage transcripts, and the original
reviewer workbook at `inputs/Data.xlsx`, with SHA-256 checks. The workbook was
relocated into this retained input directory without changing its content/hash.

From repository root, with Python and openpyxl 3.1.5 available:

```sh
python3 evaluation/Wautelet_et_al._2023/analysis/qabage_compare_runs.py evaluation/Wautelet_et_al._2023/analysis/manifest.json --data-dir evaluation/Wautelet_et_al._2023 --out-dir /tmp/qabage-wautelet-reproduced
```

This regenerates `metrics.json` and `tables.md`, not the narrative reports. It
requires no model calls. Both generated files were reproduced byte for byte
during package documentation. See the [reproduction guide](../../../wiki/Reproducing-the-Analyses.md)
for environment setup and the other corpus.
