# Repository and artifacts

The [repository](https://github.com/itsNko/QA-BAdGE) contains executable assessment skills, packaged snapshots, evaluation inputs and outputs, analysis programs, and this Wiki. The root README gives the directory tree. This page explains which artifacts serve which role.

## Source directories and packaged skills

| Artifact | Role |
| --- | --- |
| `qabage-gherkin-jev/` | Main hybrid implementation; `SKILL.md` describes the agent workflow, `references/` explains the method, and `scripts/` implements it. |
| `qabage-gherkin-llm/` | Comparison implementation with the same question definitions and deterministic assessment, using LLM answers for semantic items. Its packet format and execution workflow differ from the hybrid. |
| Root `*.skill` files | ZIP-format distributions of the skills. |
| Wautelet corpus `*.skill` files | Packaged snapshots retained with that experiment. |
| `wiki/` | Version-controlled Wiki source. GitHub serves a Wiki from a separate Git repository; see [publication instructions](Publishing-the-Wiki.md). |
| `to_delete/` | Working literature review and attribute-comparison notes used to prepare this documentation. No assessment or analysis command requires them. The Wiki is readable without them. |

The source directories and `.skill` files are **not byte-identical**. Inspection found a difference in `scripts/aggregate.py` in both tools: the source includes the correction for evaluator attribution on passing Ubiquity verdicts. The packaged files retain the earlier aggregation code. Use the source directories for new assessments with the correction, and identify the snapshot explicitly when recreating the historical implementation. Preserve the historical exports. [Outputs and interpretation](Outputs-and-Interpretation.md) explains the metadata issue.

## Evaluation directories

Both corpus directories retain one folder per model/tool/repetition. A run folder contains a final JSON export, `qabage.xlsx`, and an agent-session transcript (`.md` or `.txt`). Some Wautelet runs also retain a suite-map JSON. JSON naming varies between setups; the Wautelet manifest supplies exact paths.

| Directory or file | Interpretation |
| --- | --- |
| Wautelet `analysis/QABAGE_RUN_ANALYSIS.md` | Narrative analysis of the 18 runs. |
| Wautelet `analysis/tables.md` | Generated tables T0–T16 and reviewer mapping. |
| Wautelet `analysis/metrics.json` | Machine-readable calculations behind those tables. |
| Wautelet `analysis/manifest.json` | Run paths and SHA-256 hashes, reviewer workbook path/hash, and QWen execution provenance. |
| Wautelet `analysis/inputs/Data.xlsx` | Original reviewer workbook supplied with this package; its hash matches the manifest. |
| Wautelet `analysis/QABAGE_SKILL_CHANGES.md` | Redesign rationale, version history, corpus corrections and differences from the original CASE checker. |
| Wautelet `analysis/super-summary.md` | Brief interpretive discussion; use the full report and tables for numerical claims. |
| Deininger `analysis/evaluation.md` | Generated report: repeated-run and between-model agreement, resource use, human comparison and provenance audit. |
| Deininger `analysis/inputs/` | Human A/B ratings, calibration key and packet, rubric, previous gold-selection list, and nine original generated-output records. |
| `evaluation/*-features*.zip` | Archived Gherkin inputs. Their internal directory structure matters; see below. |

“Wautelet” means `evaluation/Wautelet_et_al._2023/`; “Deininger” means `evaluation/Deininger_et_Slany_2026/`.

## Archived inputs

`Wautelet_et_al._2023-features.zip` contains 29 `.feature` files under `features/`, together with a suite note. The corpus directory also retains `suites.md`. The experiment used 18 suite groups, including a separate group for `status_code.feature`, which is omitted from that note.

`Deininger_et_Slany_2026-features_sample_50.zip` contains:

```text
features_sample_50/
  R003.feature, R012.feature, ...  # nine selected files, 50 declarations
  sample_manifest.csv            # exact selected IDs, counts and hashes
  sampling_record.json           # design, seed and candidate hashes
  sample_features.py             # sampler
  README.md                      # sampling explanation
  features/                      # all 72 candidate files, 406 declarations
```

Selected IDs are **R003, R012, R013, R016, R023, R031, R043, R052 and R063**. The archive has 81 actual `.feature` entries: nine selected copies and the 72-file candidate population. macOS `__MACOSX` resource entries are also present. Extract only the nine manifest-listed files into an assessment directory; recursively assessing the entire archive changes the study input.

## Historical evaluation harness

`Dockerfile`, `docker-compose.yml`, `entrypoint.sh`, `codex/config.toml` and `codex_usage.py` document the evaluation environment. They require adaptation for the current layout:

- The Dockerfile expects skill directories in its build context and currently installs only the LLM tool. Those directories are at repository root, outside the default Compose build context (`evaluation/`).
- Compose mounts paths under `./Deininger/`; the retained corpus is now `Deininger_et_Slany_2026/`.
- Agent CLIs are installed without version pins; a rebuild does not recover the historical clients.
- The entrypoint includes an experiment-specific local inference address, credential seeding and a network allowlist. The Codex configuration disables its internal sandbox under the assumption of external container confinement.

Use [analysis reproduction](Reproducing-the-Analyses.md) to recompute saved results. To repeat inference, adapt the harness, select the intended tool, and record environment and scheduling decisions. The saved harness describes history; its presence does not imply every model call is reproducible byte for byte.
