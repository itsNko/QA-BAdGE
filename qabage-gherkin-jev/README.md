# qabage-gherkin-jev: setup

A Claude Code skill that scores Gherkin scenarios on the eight QABAGE attributes. Deterministic rules
and a pinned linguistic parser come first. TypeSafe's Jev model then answers every bounded question,
several times per item (3 by default), and its mean probability falls in a three-way band: violated,
correct or undecided. The LLM (the Claude Code agent running the skill, nothing else) decides only
the items Jev leaves undecided, with a reason, and those decisions are flagged ⚠ for optional human
review. The rationale is in `references/method.md`; what changed in version 2, and why, is in
`references/CHANGES.md`.

## 1. Requirements

- Claude Code (any recent version).
- Python 3.10+ and Node.js 18+ on your PATH. The skill installs its own pinned packages into a
  private folder:
  - gherkin-official (the official Cucumber parser, on which every rule and Integrity verdict is computed),
  - spaCy 3.8.7 with the `en_core_web_md` 3.8.0 model (noun phrases for Completeness and Ubiquity;
    about 40 MB, downloaded from the spaCy models release on GitHub, checked by its SHA-256),
  - openpyxl, and gherkin-lint (lint counts only).

  The folder can be shared with `gherkin-quality-metrics(-jev)`; `setup` adds spaCy to it.
- A Jev API key: OpenRouter (no waitlist) or TypeSafe directly (early access).

## 2. Install

```bash
mkdir -p ~/.claude/skills && cp -r qabage-gherkin-jev ~/.claude/skills/
```

Then restart Claude Code.

## 3. Jev key

```bash
export OPENROUTER_API_KEY="sk-or-..."      # default route: JEV_ROUTE=openrouter
# -> POST https://openrouter.ai/api/v1/systemone, model typesafe/jev-1.13 (pinned)
# or, with direct TypeSafe access:
export JEV_ROUTE=typesafe TYPESAFE_API_KEY="sk-..."   # pinned to jev-1.13.0
```

## 4. Before the first real run

```bash
python3 scripts/env.py setup                 # creates/repairs the environment (spaCy included)
python3 scripts/env.py check                 # must say ENV OK
python3 scripts/jev_client.py selftest       # must end with LOOKS SANE
```

`jev_client.py` was written from public documentation. If selftest prints `UNEXPECTED`, compare the
raw response with `_extract_answer()` in that file, which is the only place that parses answers.

`JEV_ROUTE=mock` runs the whole pipeline with pseudo-random answers (with a small per-sample jitter),
so you can check the workflow at zero cost. Everything a mock run produces is stamped MOCK RUN.

## 5. Run

In Claude Code, for example: *"Assess the QABAGE quality of `features/` with qabage-gherkin-jev."* The
skill asks which files form one suite and whether to ignore literal values, then runs prepare, Jev,
the review of undecided items (if any, each with a one-sentence reason), validate and finalize, and returns `qabage.json` and
`qabage.xlsx`.

To measure reproducibility, run it several times on the same files with the same answers to the two
questions, then: *"Compare the stability of run1.json, run2.json and run3.json."*
(`python3 scripts/qabage.py stability run1.json run2.json run3.json --out stability.md`).

## Tuning

- Every question Jev receives is in `scripts/questions.py`, with its examples (adapted from the paper).
- **Every threshold and limit is in `scripts/config.py`**:
  - `JEV_SAMPLES` (3): calls per item; `jev --samples N` overrides it for one run;
  - `BAND_MARGIN` (0.15 per attribute): set it from the `stability` report (the smallest margin that
    prevents every observed violated/correct flip), never from labelled data. Without editing any
    file: `export QABAGE_BAND_MARGIN=0.10`, or `jev --margin 0.10` (all attributes) or
    `jev --margin Clarity=0.10` (one). `qabage.py margins qabage.json` previews how many items each
    margin would send to the LLM;
  - `LITERALS_DEFAULT` (exclude); pair caps; the Ubiquity candidate settings.
- `prepare --literals include` keeps literal values everywhere, as a sensitivity run.

## Cost and time

Jev bills input only ($0.042 per million tokens). On 19 feature files (34 scenarios), one sample is
about 302k input tokens, so three samples cost about $0.04. Calls run in parallel (8 at a time), so
three samples add seconds, not minutes. `prepare` takes about 2.5–3 s including loading the spaCy model
(longer on a cold first start).
The Summary sheet records the real tokens, cost and time of every run.

## Privacy

Scenario text is sent to TypeSafe's model (through OpenRouter, unless you use the direct route).
Review both providers' data terms before analyzing sensitive specifications.

## Layout

```
SKILL.md                 workflow Claude follows
references/method.md     rationale per attribute, deviations from the paper, cost
references/CHANGES.md    version 2 change log, with the paper section behind each change
scripts/
  qabage.py              CLI: prepare / jev / validate / finalize / render / stability / margins
  parse.py               official parser + tolerant fallback + gherkin-lint; literal values
  nlp.py                 pinned spaCy: noun phrases (terms, references)
  rules.py               everything decided by code
  questions.py           every Jev question, with adapted examples    <- review this
  plan.py                which calls Jev gets, with which state
  terms.py               Ubiquity terms and candidate pairs
  decide.py              samples -> mean p -> band -> LLM routing
  jev_run.py             parallel execution of every call x samples, usage
  packets.py             review packet for the LLM, answer validation
  aggregate.py           step/pair/term -> scenario -> feature -> suite  <- and this
  stability.py           comparison of repeated runs (no labels)
  excel.py               the workbook (no model writes it)
  config.py              thresholds
  jev_client.py, env.py  copied from gherkin-quality-metrics-jev (changes noted in each)
```
