# Installation and usage

This page describes new assessments from the source directories. To inspect or recalculate the published experiment, use [Reproducing the analyses](Reproducing-the-Analyses.md); those commands need no inference service.

## Requirements and environment

The tool's setup guide specifies Python 3.10+, Node.js 18+ with npm, and an agent capable of following `SKILL.md` and writing its structured answers. The checked-in dependency specification includes:

| Component | Specification |
| --- | --- |
| Official Gherkin parser | `gherkin-official==42.0.1` |
| Linguistic pipeline | `spacy==3.8.7` |
| English model | `en_core_web_md` 3.8.0, wheel SHA-256 pinned |
| Workbook writer | `openpyxl==3.1.5` |
| CLI dependency | `click==8.5.0` |
| Certificate bundle | `certifi>=2024.0.0` |
| Linter | `gherkin-lint` 4.2.4 |

These pins do not form a complete environment lock: the certificate bundle uses a lower bound and transitive dependencies are not all pinned. Record the resolved environment for a new study. Installation downloads packages and the language model; historical client/provider availability is not guaranteed by this package.

From repository root, create or check the managed environment:

```sh
python3 qabage-gherkin-jev/scripts/env.py setup
python3 qabage-gherkin-jev/scripts/env.py check
```

The default home is `~/.gherkin-quality-metrics`, with Python under `.venv/bin/python` on Unix. `check` prints the actual interpreter. To select another existing environment home, use `--home PATH`; `setup --home PATH --save-config` writes `.gherkin-metrics.json` in the working directory. Both skills can share this managed environment.

The original installation guide supports Claude Code by copying the skill directory into its skills directory:

```sh
mkdir -p ~/.claude/skills
cp -R qabage-gherkin-jev ~/.claude/skills/
```

The evaluation also used Codex and a local harness. The Python programs implement the CLI stages; the host agent must still follow the skill and supply the review answers. There is no CLI command that independently selects and invokes an arbitrary host LLM for that review.

## Jev configuration

For the default route, set `OPENROUTER_API_KEY` in the process environment and `JEV_ROUTE=openrouter`. For direct TypeSafe access, set `TYPESAFE_API_KEY` and `JEV_ROUTE=typesafe`. `JEV_MODEL` overrides the configured model identifier. These routes are implemented in `jev_client.py`; use its self-test before a new environment's first real assessment:

```sh
~/.gherkin-quality-metrics/.venv/bin/python qabage-gherkin-jev/scripts/jev_client.py selftest
```

The expected final message is `LOOKS SANE`. Diagnose an unexpected response before proceeding. Source text is sent to the configured provider. The host LLM also receives the review packet.

`JEV_ROUTE=mock` produces synthetic answers for workflow checks without network calls. Mock outputs are marked **MOCK RUN** and are not research results. The hybrid has no automatic LLM-only mode when a service key is absent.

## Choose scope and literal policy

The skill asks for these decisions before assessment:

| Option | Meaning |
| --- | --- |
| `--scope per-file` | Each feature is a separate suite. |
| `--scope set` | All discovered files share one suite. |
| `--scope suites` | Suites follow top-level directories, or an explicit `--suite-map` JSON. |
| `--literals exclude` | Default: mask data values for applicable wording and terminology judgments. |
| `--literals include` | Retain values for those judgments; a different analysis setting. |

An explicit map looks like `{"Project A": ["a.feature", "subdir/"]}`. Paths are interpreted against the input root; each discovered file must match exactly one suite. Suite scope affects Ubiquity and cross-file duplicate checks. The main Uniqueness verdict remains within a feature.

## Hybrid workflow

The example below assumes the default managed environment, input files in `features/`, and per-file suites chosen by the evaluator. Substitute the interpreter printed by `check` when different. Commands run from repository root.

```sh
~/.gherkin-quality-metrics/.venv/bin/python qabage-gherkin-jev/scripts/qabage.py prepare features/ --scope per-file --literals exclude --work .qabage-run-1
~/.gherkin-quality-metrics/.venv/bin/python qabage-gherkin-jev/scripts/qabage.py jev --work .qabage-run-1
```

If `.qabage-run-1/packets/review.md` exists, the **host agent** reads it and writes `.qabage-run-1/answers/review.json` with the allowed labels and specific reasons. This is a required workflow step when review items exist; the remaining shell commands cannot invent those answers.

```sh
~/.gherkin-quality-metrics/.venv/bin/python qabage-gherkin-jev/scripts/qabage.py validate --work .qabage-run-1
~/.gherkin-quality-metrics/.venv/bin/python qabage-gherkin-jev/scripts/qabage.py finalize --work .qabage-run-1 --out-json qabage.json --out-xlsx qabage.xlsx --keep-work
```

Fix only answers listed by `validate` and repeat validation. `--keep-work` retains the intermediate evidence; omitting it deletes the work directory after export. Use a distinct work directory and output names per independent repetition. `prepare` replaces an existing work directory at the selected path.

The retained work includes parsed state, items, planned calls, lint results, Jev call records/settings and, when needed, review packets and answers. Preserve these with input and source hashes for a new replication. See [Outputs](Outputs-and-Interpretation.md) for interpreting final results.

## LLM-only workflow

Use the corresponding programs under `qabage-gherkin-llm/`. Run `prepare` with the same scope/literal settings; it writes one feature packet and any needed suite packets. The host LLM answers every semantic item in the indicated answer files, then runs `validate` and `finalize`. There is no `jev` stage. Recorded evaluation runs used reasons for defect labels; passing labels, roles and provider checks need not have reasons.

## Offline report operations

These use saved output rather than new provider calls:

```sh
~/.gherkin-quality-metrics/.venv/bin/python qabage-gherkin-jev/scripts/qabage.py render qabage.json --out-xlsx rebuilt.xlsx
~/.gherkin-quality-metrics/.venv/bin/python qabage-gherkin-jev/scripts/qabage.py stability run1.json run2.json run3.json --out stability.md
~/.gherkin-quality-metrics/.venv/bin/python qabage-gherkin-jev/scripts/qabage.py margins qabage.json --values 0.05 0.10 0.15 0.20
```

`stability` compares matched runs without reference labels; `margins` previews LLM routing under different margins using stored probabilities. Neither measures accuracy. Jev samples and margins can be set with `jev --samples N`, `jev --margin M`, `jev --margin Clarity=M` or `QABAGE_BAND_MARGIN`. Changing these creates a different configuration. The method recommends setting margins from repeated-run variation, not tuning them to evaluation labels.

The cost constant in `config.py` is the historical rate used by the tool, `$0.042` per million input tokens. Displayed cost is computed from recorded tokens and that constant, not an independently checked invoice or current price quote.
