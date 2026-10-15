# qabage-gherkin-llm: setup

A Claude Code skill that scores Gherkin scenarios on the eight QABAGE attributes. Deterministic rules
and a pinned linguistic parser come first; the LLM (the Claude Code agent running the skill, nothing
else) answers every other bounded question from one packet per feature file, plus one packet per suite
for duplicates across files and terminology. It is the LLM-only counterpart of `qabage-gherkin-jev`:
the questions are word for word the same, so the two skills differ only in the judge. The rationale is
in `references/method.md`; what changed in version 2, and why, is in `references/CHANGES.md`.

## 1. Requirements

- Claude Code (any recent version).
- Python 3.10+ and Node.js 18+ on your PATH. The skill installs its own pinned packages into a private
  folder (shared with `qabage-gherkin-jev`, same pins):
  - gherkin-official (the official Cucumber parser, on which every rule and Integrity verdict is computed),
  - spaCy 3.8.7 with the `en_core_web_md` 3.8.0 model (noun phrases for Completeness and Ubiquity;
    about 40 MB, downloaded from the spaCy models release on GitHub, checked by its SHA-256),
  - openpyxl, and gherkin-lint (lint counts only).
- No model API key: the agent running the skill is the judge.

## 2. Install

```bash
mkdir -p ~/.claude/skills && cp -r qabage-gherkin-llm ~/.claude/skills/
```

Then restart Claude Code.

## 3. Before the first run

```bash
python3 scripts/env.py setup                 # creates/repairs the environment (spaCy included)
python3 scripts/env.py check                 # must say ENV OK
```

## 4. Run

In Claude Code, for example: *"Assess the QABAGE quality of `features/` with qabage-gherkin-llm."* The
skill asks which files form one suite and whether to ignore literal values, then runs prepare, answers
every packet (one read and one write each; defect labels with a one-sentence reason), validate and
finalize, and returns `qabage.json` and `qabage.xlsx`.

To measure reproducibility, run it several times on the same files with the same answers to the two
questions, then: *"Compare the stability of run1.json, run2.json and run3.json."*
(`python3 scripts/qabage.py stability run1.json run2.json run3.json --out stability.md`).

## Tuning

- Every question is in `scripts/questions.py` and is shared word for word with `qabage-gherkin-jev`:
  change both skills or neither, or the comparison between judges is lost.
- **Every limit is in `scripts/config.py`**: `REASONS` ("defects" or "all"), the reason checks, pair
  caps, the Ubiquity candidate settings, and `LITERALS_DEFAULT`.
- `prepare --literals include` keeps literal values everywhere, as a sensitivity run.

## Privacy

Scenario text is read by the model running Claude Code. Review your provider's data terms before
analyzing sensitive specifications.

## Layout

```
SKILL.md                 workflow Claude follows
references/method.md     rationale per attribute, deviations from the paper, cost
references/CHANGES.md    version 2 change log (same IDs as qabage-gherkin-jev)
scripts/
  qabage.py              CLI: prepare / validate / finalize / render / stability
  parse.py               official parser + tolerant fallback + gherkin-lint; literal values
  nlp.py                 pinned spaCy: noun phrases (terms, references)
  rules.py               everything decided by code
  questions.py           every question, with adapted examples (shared with the Jev skill)  <- review this
  question_types.py      the yes/no and multiple-choice question shapes
  plan.py                which questions are asked, on which state
  terms.py               Ubiquity terms and candidate pairs
  packets.py             the packets, answer validation, applying the answers
  aggregate.py           step/pair/term -> scenario -> feature -> suite  <- and this
  stability.py           comparison of repeated runs (no labels)
  excel.py               the workbook (no model writes it)
  config.py              limits
  env.py                 environment check / setup
```
