# Reproducing the analyses

These commands recompute statistics from saved exports. They do not contact Jev or an LLM and do not rerun inference. Run them from repository root. Use separate output paths to preserve retained reports while comparing regenerated results.

## 1. Wautelet tables and metrics

The comparison script needs Python and `openpyxl`. It reads the manifest-listed run JSONs, hashed QWen transcripts and `analysis/inputs/Data.xlsx`. The workbook SHA-256 is:

```text
ab97a97ab04131c0f4e14587a100ae97d42a92d6fd1a23f011660ec023d8f41a
```

The package preparation moved this exact workbook from `to_delete/` into the retained inputs and updated its manifest path without changing its bytes/hash.

If using a fresh analysis environment:

```sh
python3 -m venv .analysis-env
.analysis-env/bin/python -m pip install openpyxl==3.1.5
```

Then:

```sh
.analysis-env/bin/python evaluation/Wautelet_et_al._2023/analysis/qabage_compare_runs.py evaluation/Wautelet_et_al._2023/analysis/manifest.json --data-dir evaluation/Wautelet_et_al._2023 --out-dir /tmp/qabage-wautelet-reproduced
```

An existing Python environment containing openpyxl can be used instead. The script verifies run and reviewer hashes, calculates all eighteen-run comparisons, extracts QWen usage, and writes `metrics.json` and `tables.md`. It does **not** generate `QABAGE_RUN_ANALYSIS.md`, `QABAGE_SKILL_CHANGES.md` or `super-summary.md`; those are interpretive documents.

For this package, regenerated `metrics.json` and `tables.md` were checked to be byte-identical to the retained files. A hash mismatch should be investigated rather than bypassed by changing expected hashes.

## 2. Deininger report

Python 3.10+ and its standard library suffice; no third-party installation is needed:

```sh
python3 evaluation/Deininger_et_Slany_2026/analysis/evaluate_all_runs.py --output /tmp/qabage-deininger-reproduced.md
```

The script resolves inputs relative to its own location. It reads the sibling `evaluation/Deininger_et_Slany_2026-features_sample_50.zip`, 18 run JSONs/transcripts and retained reference inputs, verifies joins/counts, and writes one report. The sibling Wautelet exports, metrics mapping and reviewer workbook enable the additional duplicate audit. Without those optional other-corpus inputs, the main Deininger analysis is still available but that audit has less evidence.

Options:

| Option | Effect |
| --- | --- |
| `--output PATH` | Choose a destination; omitted means replace the retained `analysis/evaluation.md`. |
| `--root PATH` | Analyze another corpus directory with the same run/input layout; the legacy in-directory `features_sample_50.zip` layout is also accepted. |
| `--human-mode rank` | Omit the exploratory absolute-agreement scale conversion. |
| `--human-mode exploratory` | Default: include rank and explicitly exploratory converted-scale tables. |

The bootstrap uses fixed seed 20261014 and 2,000 replicates. The report includes input and generator hashes. Identical available inputs, options and Python behavior yield identical report bytes; a generator edit or added optional audit input changes the provenance/report even when the main result tables remain the same.

Packaging repaired the old archive and optional sibling-corpus paths in this generator, plus its generated reproduction command and source links. The statistical formulas and final run exports were not changed.

## 3. Extract the evaluated Gherkin only

The following creates new directories under `/tmp` and refuses to reuse existing ones. It omits macOS resource files and, for Deininger, selects only manifest-listed features:

```sh
python3 - <<'PY'
import csv
import io
from pathlib import Path
import zipfile

out = Path('/tmp/qabage-inputs-reproduced')
out.mkdir(exist_ok=False)
with zipfile.ZipFile('evaluation/Wautelet_et_al._2023-features.zip') as archive:
    target = out / 'wautelet'
    target.mkdir()
    for name in archive.namelist():
        if name.startswith('features/') and name.endswith('.feature'):
            (target / Path(name).name).write_bytes(archive.read(name))
with zipfile.ZipFile('evaluation/Deininger_et_Slany_2026-features_sample_50.zip') as archive:
    target = out / 'deininger'
    target.mkdir()
    rows = csv.DictReader(io.StringIO(archive.read('features_sample_50/sample_manifest.csv').decode()))
    for row in rows:
        name = row['feature_file']
        (target / name).write_bytes(archive.read('features_sample_50/' + name))
print(out)
PY
```

Expected assessment inputs are 29 Wautelet files and nine Deininger files. For new inference on Wautelet, reconstruct the 18-suite map from retained run metadata/map files and `suites.md`, including `status_code.feature` alone. For Deininger, use per-file scope. Both experiments exclude literals.

The Deininger archive also includes the sampler and all 72 candidate files. To audit selection in a fresh extracted workspace, pass the sampler explicit `--features-dir`, `--key` pointing at retained `calibration_key.csv`, a fresh `--output-dir`, and the saved parameters `--seed 7 --target 50 --max-extra 5`. Its default paths refer to the original upstream workspace. Selection reproduction is separate from the analysis generator's content/hash checks.

## 4. Repeat model inference

Follow [Installation and usage](Installation-and-Usage.md), preserve the selected source/package snapshot, and record model identifiers, harness version, effort, scope, literal policy, dependency versions, input hashes and scheduling. Use three independent runs per model/tool combination and three internal Jev samples for the retained design. Save session usage and use `--keep-work` to retain intermediate evidence.

A new inference run can differ because models and services are stochastic or change, and because the historical harness is not fully pinned. The retained Docker files need the adaptations described in [Repository and artifacts](Repository-and-Artifacts.md). Recalculating the saved analysis is the reproducible offline path; exact regeneration of provider responses is not guaranteed.
