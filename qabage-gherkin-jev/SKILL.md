---
name: "qabage-gherkin-jev"
description: Assess Gherkin/BDD scenarios against the eight QABAGE quality attributes (Wautelet et al.) — Integrity, Essentiality, Singularity, Uniqueness, Completeness, Clarity, Focus, Ubiquity — per scenario and step, with deterministic rules first (official Cucumber parser), TypeSafe's Jev model via OpenRouter for bounded judgments (typed answers with probabilities, averaged over repeated samples), and the LLM only for the items Jev leaves undecided. Use whenever the user wants QABAGE scores, wants to know whether scenarios are integrous / essential / singular / unique / complete / clear / focused / ubiquitous, wants to compare Gherkin suites (e.g. LLM-generated ones) on these attributes, or asks for a per-feature Excel of scenario quality with confidences — even if they just say "check the quality of these .feature files with QABAGE". Needs a Jev API key. Outputs exactly qabage.json and qabage.xlsx.
---

# QABAGE quality of Gherkin scenarios — code, Jev, minimal LLM

Each QABAGE attribute is judged per scenario. Work is split three ways, cheapest first:

1. **Code** decides whatever is exact, on the AST of the official Cucumber parser (`gherkin-official`)
   and on noun phrases from a pinned spaCy model: Given/When/Then stages, missing context/event/outcome
   (Integrity), `#` comments, second When-Then blocks, identical scenarios, unambiguous UI verbs, `"..."`
   values, `<placeholders>` with no Examples value, cut-off steps, technical tokens, references a reader
   can find in the feature (Completeness), and every Ubiquity candidate term pair.
2. **Jev** answers every bounded question (yes/no or multiple choice) several times (`JEV_SAMPLES`,
   default 3); the mean probability falls in a three-way band: **violated**, **correct**, or
   **undecided**. Confident answers are final.
3. **The LLM** (you, the agent running the skill) decides only the items Jev left **undecided** and the
   items whose Jev calls all failed, each with a reason. Those decisions are flagged ⚠ for optional
   human review. Nothing is left open: the run is fully automated.

`gherkin-lint` is only used for the lint counts in each feature's overall measures; it does not
decide any QABAGE attribute.

`references/method.md` is the rationale for every attribute, and `references/CHANGES.md` lists what
changed in version 2 and why (paper section per change). **Do not read them during a run**: this file
and the review packet are all a run needs. Open them only when the user asks why an attribute is
judged the way it is. Every question Jev receives is in `scripts/questions.py`. **Every threshold and
limit is in `scripts/config.py`, and nowhere else.**

## 0. Environment and Jev

```bash
python3 scripts/env.py check            # or --home <path>
```

- `ENV OK`: continue, and from here on run every command with the venv python it prints.
- Not OK (for example spaCy or its model missing): ask the user whether they already have an
  environment (a path) before creating one, then
  `python3 scripts/env.py setup --home <path> --save-config`. Setup installs the pinned packages,
  including spaCy and the `en_core_web_md` model. If setup fails, stop and report it; do not install
  packages by hand or edit the scripts.
- The `Jev:` line must say the key is set (`OPENROUTER_API_KEY`; the default route is OpenRouter). If
  not, point the user at README.md and stop: this skill has no LLM-only mode, by design.
- First run in an environment: `python3 scripts/jev_client.py selftest` and read its last line.

## 1. Ask two questions, in one message

Do not decide these yourself:

> 1. **Suites.** Which feature files belong to the same project or test suite? This sets which files
>    share one business vocabulary (Ubiquity) and which files are compared for duplicates across files
>    (a Uniqueness sub-measure; the main Uniqueness verdict always stays within one file). Each file on
>    its own, all files together as one set, or suites you define (by directory, or a list of files)?
> 2. **Literal values.** Should quoted values, `<placeholders>` and numbers be ignored when judging
>    wording and terminology (recommended: they are data the program receives or returns), or included?

- `--scope per-file`: each .feature is its own suite.
- `--scope set`: all files together.
- `--scope suites`: one suite per top-level directory, or `--suite-map map.json` with
  `{"Suite": ["rel/file.feature", "rel/dir/"]}` (every file must match exactly one suite). If the user
  lists files, write that map yourself.
- `--literals exclude` (default) or `--literals include`.

## 2. Prepare

```bash
python3 scripts/qabage.py prepare <files-or-dirs...> --scope per-file|set|suites [--suite-map m.json] [--literals exclude|include] --work .qabage-work
```

Parses (official Cucumber parser, tolerant fallback for invalid files), runs gherkin-lint, extracts
noun phrases with spaCy, records every rule decision, and plans every Jev call, including the Ubiquity
term pairs. It prints the planned calls and the estimated cost. There is no glossary to write.

## 3. Jev

```bash
python3 scripts/qabage.py jev --work .qabage-work [--samples N] [--margin M | --margin Attribute=M]
```

Sends every call N times (default 3, from `config.py`), in parallel. It prints the calls, tokens,
cost, time, how many items Jev found violated / correct / undecided, and how many go to the LLM. If
most calls failed, stop and run `selftest`; do not push the whole analysis onto the LLM. Change the
number of samples or the band margin only when the user asks (the margin can also be set with the
environment variable `QABAGE_BAND_MARGIN`; a wider margin sends more items to you).

## 4. Review (you) — only if step 3 wrote `packets/review.md`

**You do the LLM work yourself, in this session.** Never dispatch sub-agents, spawn other agents, or
call another model or API for the review: the user has not authorised it.

One packet for the whole run: QUESTIONS (each definition with its paper examples, once), ITEMS (one line
each: id, text, target, why, Jev's leaning with its samples) and TEXTS (each scenario or pair once, as
T1, T2, ...). Read it once and write `answers/review.json` in a single write, one key per item id:

```json
{"r1": {"label": "clear", "reason": "\"should be served\" names a result a tester can check."},
 "r2": {"label": "same_result", "reason": "The second Then step only gives the order total, a detail of the first result."}}
```

- `label`: one of the item's allowed labels.
- `reason`: ONE specific sentence of at least five words about this text, saying what in the text
  decides the label (quote a word or phrase from it). It is required for every item, because a human
  reviewer reads it next to the ⚠. Generic phrases are rejected by `validate`, and the same sentence
  may be used for at most three items. There are no reason codes.
- An undecided item is as likely to be a defect as not. Apply the definition literally; do not
  default to either answer.

One item may cover several identical steps of the same feature file; judge it once. Judge against the
question's definition, not against Jev's leaning. Decide each item directly; do not deliberate at
length, re-read the packet, or open other files.

## 5. Validate, then finalize

```bash
python3 scripts/qabage.py validate --work .qabage-work      # OK, or REDO: fix only the listed ids
python3 scripts/qabage.py finalize --work .qabage-work --out-json qabage.json --out-xlsx qabage.xlsx
```

Finalize writes exactly `qabage.json` and `qabage.xlsx` and deletes the work folder (`--keep-work`
keeps it). Present the two files with a short report (at most ~15 lines: the attribute table, the
number of ⚠ verdicts, anything that failed). Do not open qabage.json or qabage.xlsx to write it:
`finalize` prints what you need. The workbook contains:

- a **Summary** sheet (attributes per feature, sub-measures, run cost, time, samples and band margins);
- one sheet per feature: parser/linter measures, the attributes, scenario verdicts, the scenario
  breakdown, the step breakdown, Uniqueness pairs (in the file, then across files of the suite), and
  Completeness references and starting states;
- one **Terms** sheet per suite (non-preferred terms, synonym groups, every checked pair, every term);
- a **Method** sheet with every Jev question verbatim and every threshold.

No model writes any cell. `python3 scripts/qabage.py render qabage.json` rebuilds the workbook only.

## 6. Repeated runs (only when the user asks how stable the results are)

```bash
python3 scripts/qabage.py stability run1.json run2.json run3.json --out stability.md
```

Compares runs of the same files and settings, with no labels: verdict differences per attribute,
band changes and hard flips per question, the spread of Jev's probabilities, and the smallest band
margin that would have prevented every observed flip. Report the table; do not change `config.py`
unless the user asks.

```bash
python3 scripts/qabage.py margins qabage.json [--values 0.05 0.10 0.15 0.20]
```

Previews, from one finished run and with no new Jev calls, how many items each band margin would send
to the LLM. The margin is then set with `jev --margin M` or `QABAGE_BAND_MARGIN`.

## Things to get right

- **No composite score.** "Scenarios with no QABAGE defect" is the paper's own measure; it is not a
  weighted score. Do not invent one.
- **⚠ means an LLM decision.** A verdict carries ⚠ when it depends on an item Jev left undecided and
  you decided. Report how many there are; the human reviewer acts on them, not you.
- **Essentiality (b) is counted per step.** Two or more When steps that are separate actions, or two
  or more Given steps that are actions, break it. An And step is never a defect by itself; several
  outcomes are judged by Singularity (see method.md).
- **Uniqueness has two scopes.** The QABAGE verdict is within one feature file (the paper's
  definition); duplicates across files of a suite are a separate sub-measure.
- **n/a is not 0.** A file with one scenario has no Uniqueness pair; a scenario with one When step has
  no Essentiality (b) count for When.
- **Never edit Jev's decisions by hand.** If they look wrong on spot checks, change the question
  (`questions.py`) or the thresholds (`config.py`), then re-run `jev`. Every change to a question must
  keep its examples, which are adapted from the paper and never taken from the scenarios being assessed.
- **Mock runs are never results.** `JEV_ROUTE=mock` exists only to dry-run the pipeline; its outputs
  are stamped MOCK RUN. Never present them as an analysis.
- **Feature-level Completeness is out of scope.** It needs ground truth about which scenarios a
  feature requires. Completeness here is scenario level: references (A) and starting states (B).
