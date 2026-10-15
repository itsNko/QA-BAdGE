# Codex conversation

## User

$qabage-gherkin-jev  The environment is already set up and verified at ~/.gherkin-quality-metrics. Do not run env.py setup. Use ~/.gherkin-quality-metrics/.venv/bin/python to run scripts. Assess the QABAGE quality of @features/ , the suite division of the .feature files is described in @features/suites.md.

## Assistant

I’m using the qabage-gherkin-jev skill and the existing environment. I’ll read the suite definitions and check the assessment inputs first.

## Activity

    $ pwd && rg --files -g 'AGENTS.md' -g '*.feature' -g 'suites.md' -g 'SKILL.md' /app /home/claudeuser/.codex/skills/qabage-gherkin-jev 2>/dev/null
    /app
    /home/claudeuser/.codex/skills/qabage-gherkin-jev/SKILL.md
    /app/features/serve_coffee.feature
    /app/features/shop_should_order_more_coffee_on_tuesdays.feature
    /app/features/shop_should_be_closed_on_tuesdays.feature
    /app/features/inventory_counts.feature
    /app/features/change_default_language.feature
    /app/features/search_google_with_a_long_task_before.feature
    /app/features/overdue_tasks.feature
    /app/features/dark_coffee_should_be_served_in_promo_mugs.feature
    /app/features/can_be_configured.feature
    /app/features/user_is_able_to_create_an_account.feature
    /app/features/atm.feature
    /app/features/bad_usage.feature
    /app/features/serve_another_coffee.feature
    /app/features/serve_coffee_machine.feature
    /app/features/multiple_site_support.feature
    /app/features/creating_new_contacts.feature
    /app/features/bdd_implementation_using_cucumber.feature
    /app/features/harvest_a_block.feature
    /app/features/status_code.feature
    /app/features/select_internationalisation.feature
    /app/features/guest_book.feature
    /app/features/can_bob_transfer_1_assets_to_jill.feature
    /app/features/test_crud_methods_in_sample_employee_rest_api_testing.feature
    /app/features/connecting_a_client.feature
    /app/features/shop_should_reduce_price_of_leftover_coffees_on_mondays.feature
    /app/features/suites.md
    /app/features/go_to_home_page_display_the_title.feature
    /app/features/write_comments.feature
    /app/features/missing_feature_description.feature
    /app/features/address_book.feature
    ✓ • 0ms

## Activity

    $ cat /home/claudeuser/.codex/skills/qabage-gherkin-jev/SKILL.md && cat /app/features/suites.md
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
    # Suite Address Books:
    - address_book.feature
    # Suite killerapp:
    - go_to_home_page_display_the_title.feature
    # Suite Altom:
    - write_comments.feature
    # Suite Clearly Agile:
    - change_default_language.feature
    # Suite Software Testing Help:
    - bdd_implementation_using_cucumber.feature
    # Suite Guest Book:
    - guest_book.feature
    # Suite CRUD Methods:
    - test_crud_methods_in_sample_employee_rest_api_testing.feature
    # Suite Coffee Machine JavaScript:
    - bad_usage.feature
    - can_be_configured.feature
    - serve_coffee_machine.feature
    - select_internationalisation.feature
    # Suite Gherkin Reference:
    - multiple_site_support.feature
    - overdue_tasks.feature
    # Suite Gherkin Lint:
    - missing_feature_description.feature
    # Suite Heedrox:
    - search_google_with_a_long_task_before.feature
    # Suite Coffee Shop:
    - dark_coffee_should_be_served_in_promo_mugs.feature
    - inventory_counts.feature
    - serve_coffee.feature
    - serve_another_coffee.feature
    - shop_should_be_closed_on_tuesdays.feature
    - shop_should_order_more_coffee_on_tuesdays.feature
    - shop_should_reduce_price_of_leftover_coffees_on_mondays.feature
    # Suite DeepStreamIO:
    - connecting_a_client.feature
    # Suite SNU 2D ProgrammingTools IDE Gherkin:
    - atm.feature
    # Suite Gavel:
    - status_code.feature
    # Suite Contacts:
    - creating_new_contacts.feature
    # Suite User Management:
    - user_is_able_to_create_an_account.feature
    # Suite nem2:
    - can_bob_transfer_1_assets_to_jill.feature
    - harvest_a_block.feature
    ✓ • 0ms

## Assistant

I’ll use the suites listed in features/suites.md. Should quoted values, <placeholders>, and numbers be excluded from wording and terminology judgments, or included? The QABAGE skill requires this choice (“Do not decide these yourself”; /home/claudeuser/.codex/skills/qabage-gherkin-jev/SKILL.md).
- Exclude literal values (recommended)
- Include literal values

## Activity

    $ rg --files -g 'AGENTS.md' -g '.qabage*' -g 'qabage.*' /app /home/claudeuser 2>/dev/null; rg -n 'suite_map|suite-map|relative_to|def prepare|def cmd_prepare' /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py
    60:def assign_suites(files, root, scope, suite_map_path):
    63:            return str(f.relative_to(root))
    70:    if suite_map_path:
    71:        mapping = json.loads(Path(suite_map_path).read_text())
    109:def cmd_prepare(args):
    121:    suite_of = assign_suites(files, root, args.scope, args.suite_map)
    130:        file = {"fid": f"F{n:02d}", "path": str(path), "rel": str(path.relative_to(root)) if root in path.parents else str(path),
    333:    p.add_argument("--suite-map", help='suites mode: {"Suite": ["rel/file.feature", "rel/dir/"]}')
    ✓ • 0ms

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/env.py check --home /home/claudeuser/.gherkin-quality-metrics
    ENV OK — python: /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python  |  run the tool with this python.
    Jev: OPENROUTER_API_KEY is set (route=openrouter). Run `python3 scripts/jev_client.py selftest` once before a real analysis if you haven't already.
    {"env_home": "/home/claudeuser/.gherkin-quality-metrics", "python": "/home/claudeuser/.gherkin-quality-metrics/.venv/bin/python", "python_packages": {"gherkin-official": "42.0.1", "openpyxl": "3.1.5", "spacy": "3.8.7", "click": "8.5.0", "en_core_web_md": "3.8.0"}, "node": "v20.20.2", "node_packages": {"gherkin-lint": "4.2.4"}, "ok": true, "problems": [], "jev": {"route": "openrouter", "key_env_var": "OPENROUTER_API_KEY", "configured": true}}
    ✓ • 0ms

## Activity

    $ sed -n '1,145p' /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py; rg --files /home/claudeuser/.gherkin-quality-metrics -g '*selftest*' -g '*config*' -g '*.json' -g '!node_modules/**' -g '!.venv/**'
    #!/usr/bin/env python3
    """
    qabage.py — QABAGE quality of Gherkin scenarios (code + Jev + minimal LLM).
    
      prepare    parse, lint, linguistic preprocessing, decide rules, plan every Jev call
      jev        send every call to Jev (JEV_SAMPLES times), write the review packet if needed
      validate   check the LLM's review answers
      finalize   apply reviews, aggregate, write qabage.json and qabage.xlsx, delete the work folder
      render     rebuild the workbook from an existing qabage.json (formatting only)
      stability  compare repeated runs (qabage.json files) of the same configuration
      margins    preview how many items each band margin would send to the LLM (one qabage.json)
    
    Run with the venv python printed by `python3 scripts/env.py check`.
    """
    import argparse
    import json
    import shutil
    import sys
    import time
    from pathlib import Path
    
    HERE = Path(__file__).resolve().parent
    sys.path.insert(0, str(HERE))
    
    import aggregate  # noqa: E402
    import config  # noqa: E402
    import env  # noqa: E402
    import excel  # noqa: E402
    import jev_run  # noqa: E402
    import packets  # noqa: E402
    import parse  # noqa: E402
    import nlp  # noqa: E402
    import plan  # noqa: E402
    import rules  # noqa: E402
    import stability  # noqa: E402
    from jev_client import JevError, route_config  # noqa: E402
    
    LINT_CONFIG = HERE / "env" / "gherkin-lint.json"
    
    
    def load(work, name):
        return json.loads((Path(work) / name).read_text(encoding="utf-8"))
    
    
    def save(work, name, data):
        (Path(work) / name).write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    
    
    # ---------------------------------------------------------------------------
    # Grouping: suites are used by Ubiquity and by Uniqueness across files; every QABAGE verdict
    # other than Ubiquity is computed within one feature file
    # ---------------------------------------------------------------------------
    def collect_features(paths):
        files = []
        for p in map(Path, paths):
            files += sorted(p.rglob("*.feature")) if p.is_dir() else [p]
        return sorted({f.resolve() for f in files})
    
    
    def assign_suites(files, root, scope, suite_map_path):
        def rel(f):
            try:
                return str(f.relative_to(root))
            except ValueError:
                return str(f)
        if scope == "per-file":
            return {f: rel(f) for f in files}
        if scope == "set":
            return {f: "set" for f in files}
        if suite_map_path:
            mapping = json.loads(Path(suite_map_path).read_text())
            suites = {}
            for f in files:
                owners = [name for name, patterns in mapping.items()
                          if any(rel(f) == p or (p.endswith("/") and rel(f).startswith(p)) for p in patterns)]
                if len(owners) != 1:
                    raise SystemExit(f"{rel(f)} matches {len(owners)} suites in the map; each file needs exactly one.")
                suites[f] = owners[0]
            return suites
        return {f: rel(f).split("/")[0] if "/" in rel(f) else "(root)" for f in files}
    
    
    # ---------------------------------------------------------------------------
    def annotate(state, literals):
        """Attach the noun phrases of every step and title (nlp.py), parsed once, in sorted order."""
        texts = []
        for f in state["files"]:
            doc = f["doc"]
            texts += [doc["title"] or "", doc["description"]] + [s["text"] for s in doc["background"]]
            for sc in doc["scenarios"]:
                texts += [sc["title"]] + [s["text"] for s in sc["steps"]]
        phrases = nlp.analyze([parse.parse_text(t, literals) for t in texts])
    
        def of(text):
            return phrases.get(parse.parse_text(text or "", literals), [])
    
        for f in state["files"]:
            doc = f["doc"]
            doc["title_np"], doc["description_np"] = of(doc["title"]), of(doc["description"])
            for step in doc["background"]:
                step["np"] = of(step["text"])
            for sc in doc["scenarios"]:
                sc["title_np"] = of(sc["title"])
                for step in sc["steps"]:
                    step["np"] = of(step["text"])
                sc["background"] = doc["background"]
    
    
    def cmd_prepare(args):
        started = time.monotonic()
        work = Path(args.work)
        if work.exists():
            shutil.rmtree(work)
        (work / "packets").mkdir(parents=True)
        (work / "answers").mkdir()
    
        files = collect_features(args.paths)
        if not files:
            raise SystemExit("No .feature files found.")
        root = Path(args.paths[0]).resolve() if Path(args.paths[0]).is_dir() else files[0].parent
        suite_of = assign_suites(files, root, args.scope, args.suite_map)
        lint = parse.run_gherkin_lint(env.resolve_home(args.env_home), LINT_CONFIG, files)
    
        state = {"scope": args.scope, "literals": args.literals, "files": [], "suite_keys": {}}
        for name in dict.fromkeys(suite_of[f] for f in files):
            state["suite_keys"][f"U{len(state['suite_keys']) + 1}"] = name
        lint_by_fid = {}
        for n, path in enumerate(files, 1):
            parsed = parse.parse_file(path)
            file = {"fid": f"F{n:02d}", "path": str(path), "rel": str(path.relative_to(root)) if root in path.parents else str(path),
                    "suite": suite_of[path], **parsed}
            lint_by_fid[file["fid"]] = lint.get(str(path), [])
            state["files"].append(file)
        annotate(state, args.literals)
        state["nlp"] = nlp.model_info()
        rule_items, jev_items, calls = plan.plan_all(state, args.literals)
    
        save(work, "state.json", state)
        save(work, "items.json", rule_items + jev_items)
        save(work, "calls.json", calls)
        save(work, "lint.json", lint_by_fid)
    
        questions = sum(len(c["questions"]) for c in calls)
        tokens = sum(len(json.dumps({"s": c["state"], "q": c["questions"]})) // 4 for c in calls)
        scenarios = sum(len(f["doc"]["scenarios"]) for f in state["files"])
    /home/claudeuser/.gherkin-quality-metrics/node/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/package-lock.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/wrappy/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/source-map/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/cucumber-messages/.nycrc.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/cucumber-messages/tslint.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/cucumber-messages/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/cucumber-messages/tsconfig.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/strip-json-comments/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/buffer-from/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/concat-map/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/brace-expansion/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/long/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/inflight/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/glob/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/commander/package-support.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/path-is-absolute/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/balanced-match/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/fs.realpath/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/commander/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/.package-lock.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/minimatch/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/xml-js/webpack.config.js
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/undici-types/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/inherits/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/uuid/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/@types/long/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/source-map-support/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/once/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/gherkin-lint/.eslintrc.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/google/api/annotations.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/google/api/http.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/xml-js/types/typings.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/xml-js/types/tsconfig.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/xml-js/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/@types/uuid/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/sax/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/core-js/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/@protobufjs/eventemitter/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/xml-js/bin/test.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/google/protobuf/api.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/google/protobuf/type.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/google/protobuf/descriptor.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/google/protobuf/source_context.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/tsconfig.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/@protobufjs/path/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/gherkin/node_modules/commander/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/gherkin/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/gherkin/tsconfig.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/@protobufjs/fetch/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/gherkin/src/gherkin-languages.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/gherkin/.nycrc.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/lib/tsd-jsdoc.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/@protobufjs/aspromise/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/gherkin-lint/dist/config-parser.js
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/gherkin-lint/dist/config-verifier.js
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/gherkin-lint/.editorconfig
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/gherkin-lint/babel.config.js
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/gherkin-lint/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/@protobufjs/float/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/@protobufjs/base64/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/@protobufjs/codegen/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/@protobufjs/utf8/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/gherkin/dist/src/gherkin-languages.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/gherkin/dist/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/gherkin/tslint.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/@protobufjs/pool/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/lodash/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/@protobufjs/inquire/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/tmp/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/wrappy/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/@types/node/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/entities/lib/maps/entities.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/entities/lib/maps/decode.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/entities/lib/maps/legacy.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/entities/lib/maps/xml.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/entities/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/source-map/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/markdown-it-anchor/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/strip-json-comments/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/core-js/configurator.js
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/fast-levenshtein/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/path-is-absolute/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/word-wrap/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/acorn-jsx/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/.package-lock.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/balanced-match/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/estraverse/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/package.standalone.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/package-lock.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/uc.micro/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/type-check/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/inherits/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/escape-string-regexp/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/catharsis/res/en.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/inflight/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/catharsis/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/js2xmlparser/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/linkify-it/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/concat-map/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/marked/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/deep-is/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/minimatch/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/esprima/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/escodegen/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/klaw/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/mkdirp/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/acorn/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/levn/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/once/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/@types/markdown-it/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/@types/mdurl/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/jsdoc/lib/jsdoc/config.js
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/@types/linkify-it/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/mdurl/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/espree/node_modules/acorn/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/requizzle/.editorconfig
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/requizzle/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/espree/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/optionator/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/bluebird/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/graceful-fs/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/eslint-visitor-keys/lib/visitor-keys.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/argparse/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/eslint-visitor-keys/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/brace-expansion/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/underscore/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/taffydb/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/prelude-ls/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/esutils/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/glob/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/xmlcreate/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/@babel/parser/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/markdown-it/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/fs.realpath/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/jsdoc/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/underscore/modules/package.json
    /home/claudeuser/.gherkin-quality-metrics/node/node_modules/protobufjs/cli/node_modules/lodash/package.json
    ✓ • 0ms

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python - <<'PY'
        import json
        from pathlib import Path
        mapping = {}
        for line in Path('/app/features/suites.md').read_text().splitlines():
            if line.startswith('# Suite '):
                suite = line.removeprefix('# Suite ').removesuffix(':')
                mapping[suite] = []
            elif line.startswith('- '):
                mapping[suite].append(line[2:].strip())
        files = {p.name for p in Path('/app/features').glob('*.feature')}
        listed = [f for group in mapping.values() for f in group]
        assert len(listed) == len(set(listed)) and set(listed) == files
        Path('/tmp/qabage-suite-map.json').write_text(json.dumps(mapping, indent=2))
        print(f'Suite map verified: {len(files)} feature files in {len(mapping)} suites.')
        PY
    Suite map verified: 29 feature files in 18 suites.
    ✓ • 0ms

## Assistant

The suite map covers all 29 feature files exactly once across 18 suites. The environment check passed, and Jev is configured through OpenRouter. Preparation is waiting on your literal-values choice, as required by the [skill](/home/claudeuser/.codex/skills/qabage-gherkin-jev/SKILL.md).

## Assistant

Verified 29 feature files across the 18 suites in `features/suites.md`; the existing environment is ready.

Should literal values be **excluded** (recommended) or **included** in wording and terminology judgments? The [skill](/home/claudeuser/.codex/skills/qabage-gherkin-jev/SKILL.md) requires your choice: “Do not decide these yourself.”

## User

excluded

## Assistant

I’ll exclude literal values and assess all 29 files using the 18 suites defined in `features/suites.md`.

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py prepare /app/features --scope suites --suite-map /tmp/qabage-suite-map.json --literals exclude --work /app/.qabage-work
    Prepared 29 file(s), 50 scenario(s), 18 suite(s) (suites), literals exclude, en_core_web_md 3.8.0 [0.8s].
    Rule decisions: 176. Planned Jev: 218 call(s), 1879 question(s), ~473,355 input tokens per sample; x3 samples ~$0.0596.
    Next: run `jev`.
    ✓ • 976ms

## Assistant

Preparation found 50 scenarios and made 176 deterministic decisions. Jev is running 218 calls with three samples each; the estimated model cost is about $0.06.

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py jev --work /app/.qabage-work
    Next: answer the review yourself (one read, one write), then `validate` and `finalize`.
      packets/review.md (145 review item(s) covering 153, 54 kB)  ->  answers/review.json
    Jev: 654 call(s) (3 samples each), 0 failed, 1,486,932 input tokens ($0.0625), 28.87s wall time, models ['typesafe/jev-1.13-20260917'].
    1879 item(s) decided by Jev: 187 violated, 1531 correct, 161 undecided; 0 unanswered (failed calls); 153 go to the LLM.
    ✓ • 28.91s

## Activity

    $ cat /app/.qabage-work/packets/review.md
    # Review packet (whole run)
    
    Jev (a fast classifier) answered every item below several times, and its averaged answer is
      - "undecided": its probability stayed close to 0.5, or its samples disagreed, or
      - "no answer": every Jev call for the item failed.
    Your decision is final for the run. It is flagged for optional human review together with your
    reason, so the reason must let a reviewer check it without reading the packet again.
    
    Each item names its question (definition and paper examples in QUESTIONS, stated once), the text
    it is about (in TEXTS, stated once), its target, and Jev's leaning. Judge by the question's
    definition only. An undecided item is as likely to be a defect as not: apply the definition
    literally, do not default to either answer, and do not follow Jev's leaning unless the definition
    supports it.
    
    An item may cover several identical steps of one feature file (listed as T3/S2, T5/S2): judge
    them once. Decide each item directly from the definition; do not deliberate at length, re-read
    the packet, or open other files.
    
    Write ONE JSON object to answers/review.json, in one write, with every item id as a key:
      "r1": {"label": "<label>", "reason": "<one sentence>"}
    The reason is ONE specific sentence of at least five words about THIS text: say what in the text
    decides the label (quote a word or phrase from it). Generic phrases are rejected, and the same
    sentence may be used for at most 3 items. Use only the item's allowed labels. Then run
    `validate`; fix only what it lists.
    
    
    ## QUESTIONS
    
    ### imperative  (Focus)  allowed labels: imperative | declarative
    
    Focus (QABAGE): a scenario must be declarative rather than imperative. It describes what should happen and which requirement it validates, and leaves out how the problem is solved. Answer yes if step <step> describes HOW the user operates the interface (entering values into fields, clicking buttons, navigating) or how the system is implemented, instead of WHAT the user achieves or what the system does. Examples of yes (adapted from the paper): 'When the librarian types <cardholder> into the name box', 'When the librarian presses the issue-card button', 'When I press "Book"'. Example of no (adapted from the paper): 'When I set my home station to "Riverside"'. Values written as ⟨value⟩ or ⟨n⟩ are data: do not judge them. Do not judge vagueness or jargon (that is Clarity).
    
    ### unstated_starting_state  (Completeness)  allowed labels: unstated_state | no_unstated_state
    
    Completeness (QABAGE): a scenario is complete if all the information needed to understand and follow its steps in order is available. The paper's example (adapted): 'Given the music app is running, When I add a song, Then the playlist contains "1" song' is incomplete unless the feature also specifies how the playlist is created, because the result 'contains "1" song' only follows if the playlist started empty. Answer yes if the result asserted in step <step> only follows if something was already true before the event (a starting amount, count, balance or status) that neither an earlier step of this scenario nor the Background states. Example of yes (adapted from the paper): 'Then the playlist contains "1" song' in that scenario. Answer no if the result follows from the steps as written, or does not depend on any starting value. Example of no (adapted from the paper): 'Then my home station should be "Riverside"' in 'Given that travel card "TC-1042" is registered to me, When I set my home station to "Riverside", Then my home station should be "Riverside"': the station expected is the station that was set.
    
    ### vague  (Clarity)  allowed labels: vague | clear
    
    Clarity (QABAGE): a scenario must be written in a non-ambiguous manner. Answer yes only if a tester could not check step <step> as written: a value or object it depends on is left unstated (which form? what amount? some items?), it can be read in more than one way, or it is not a complete statement. Example of yes (adapted from the paper): the step 'Then the program should be: "..."' in 'Given the dishwasher is switched on, When I open the program menu, Then the program should be: "..."': the expected behaviour is not stated. Answer no if the step names a definite state, action or result that a tester can check, even when it gives no literal value and even if it is short, imperative, technical or misspelled: those are judged by other attributes. Generic examples of no (not from the paper): 'When I cancel my subscription', 'Then the order should be shipped', 'Given the printer has paper'. Example of no (adapted from the paper): 'Then my home station should be "Riverside"'.
    
    ### new_action  (Essentiality)  allowed labels: new_action | continuation
    
    Essentiality (QABAGE), single element: the event of a scenario must be a single element. The paper's violation is an event written as several distinct actions (field entries and a button press), which it says to separate. Answer yes if step <step> states an action of its own, something a user or the system does, that is separate from the actions in the When steps before it. For the first When step, answer yes if it states an action at all. Example of yes (adapted from the paper): in 'When the librarian types <cardholder> into the name box; When the librarian types <street> into the street box; When the librarian types <postcode> into the postcode box; ... When the librarian types <birthdate> into the birth date box; When the librarian presses the issue-card button', every step states a separate action. Answer no if the step only continues or qualifies the previous action (its amount, target, manner or option), or if it states a condition or state (a date, a stock level, a setting) rather than an action. Generic example of no (not from the paper): 'When I order a pizza' followed by 'And the order is for delivery'. An And step is ordinary Gherkin syntax: judge what the step states, never its keyword. Do not judge whether outcomes serve one purpose (Singularity) or whether the step is imperative (Focus).
    
    ### multi_purpose_events  (Singularity)  allowed labels: multi_purpose | single_purpose
    
    Singularity (QABAGE): every element of a scenario must serve the same single purpose; aggregating several behaviours into one scenario reduces its accuracy. Answer yes if the event (When steps) of this scenario triggers more than one independent behaviour, each of which could be the subject of its own scenario. Example of yes (adapted from the paper): 'Given I am on the room overview screen, When I press "Book", Then the reservation should be created and the reservation summary should be displayed, And When the guest checks in, Then the Gold Lounge pass should be issued': pressing Book and the guest checking in are two behaviours. Answer no if all When steps work together toward one behaviour: typing several fields and pressing issue-card is ONE behaviour (issuing a card); its many steps are judged by Essentiality, not here.
    
    ### separate_result  (Singularity)  allowed labels: separate_result | same_result
    
    Singularity (QABAGE): every element of a scenario must serve the same single purpose. The paper splits an outcome that checks independent results into separate scenarios with the same Given and When: (adapted) 'Then the reservation should be created and the reservation summary should be displayed' becomes one scenario checking that the reservation is created and another checking that the reservation summary is displayed. Answer yes if step <step> asserts a result that could be verified in a scenario of its own, with the same Given and When, independently of the results asserted in the Then steps before it; or if the step itself asserts two such independent results. Answer no if the step asserts the scenario's first or only result, or only adds a detail of a result already asserted (its value, amount, count or another property of the same thing). Example of no (adapted from the paper): 'Then my home station should be "Riverside"'. Generic example of no (not from the paper): 'Then the order should be placed' followed by 'And the order should contain 3 items'. An And step is ordinary Gherkin syntax: judge what the step asserts, never its keyword.
    
    ### ungrounded_reference  (Completeness)  allowed labels: ungrounded | domain_knowledge
    
    Completeness (QABAGE), scenario level: a scenario is complete if all the information needed to understand and follow its steps in order is available. Step <step> refers to '<reference>' as something the reader already knows. No earlier step, Background, feature title or description, scenario title, or other scenario of this feature introduces it. Answer yes if a reader of this feature cannot take '<reference>' for granted, so the information needed to follow the step is missing. Answer no if '<reference>' is ordinary knowledge for this feature's domain, something any reader of the feature assumes exists (for example 'the home page' of a web application, 'the system', or the account of the logged-in user). Do not judge vagueness or wording (that is Clarity).
    
    ### purpose_unidentifiable  (Focus)  allowed labels: purpose_unclear | purpose_clear
    
    Focus (QABAGE): a clear and focused scenario describes what it should do and which requirement it is trying to validate. Answer yes if, from its title and steps, a reader cannot tell which requirement or business rule this scenario validates. Example of yes (adapted from the paper): 'Given the dishwasher is switched on, When I open the program menu, Then the program should be: "..."': the expected behaviour cannot easily be corresponded to the requirement it is meant to validate. Example of no (adapted from the paper): 'Given that travel card "TC-1042" is registered to me, When I set my home station to "Riverside", Then my home station should be "Riverside"': it validates that a rider can set the home station. Answer no whenever the validated behaviour is recognisable, even if the steps are imperative.
    
    ### jargon  (Clarity)  allowed labels: jargon | no_jargon
    
    Clarity (QABAGE): technical jargon should be avoided because it negates clarity. Answer yes if step <step> uses technical terms a business stakeholder would not understand, such as code identifiers, database tables, HTTP methods or status codes, CSS or XPath selectors, API endpoints, or internal component names. Answer no for business or domain words (including names of the domain's products, currencies or processes), and for everyday interface words such as page, button or field (interface operation is judged by Focus). Values written as ⟨value⟩ or ⟨n⟩ are data the program receives or returns: do not judge them. Example of no (adapted from the paper): 'When I set my home station to "Riverside"'. (The paper gives no example of jargon.)
    
    ### given_action  (Essentiality)  allowed labels: action | state
    
    Essentiality (QABAGE), single element: the context of a scenario states the preconditions that hold before its event; several preconditions are normal, because a context often needs more than one fact. Answer yes only if step <step> describes an ACTION performed in the scenario (something a user or the system does, such as scanning a ticket or opening a gate) rather than a state or fact that already holds. Answer no for states and facts, including a state reached by an earlier action ('I have uploaded the invoice', 'the card is registered'), and for a reserved place or a valid permit. An And step is ordinary Gherkin syntax: judge what the step states, never its keyword.
    
    ### same_concept  (Ubiquity)  allowed labels: synonym | distinct_concept
    
    Ubiquity (QABAGE): scenarios must use business terms consistently, one name per business concept. The state lists steps of this suite that use each term. Answer yes if, in those steps, '<term A>' and '<term B>' are two different names for the SAME business concept (synonyms), which makes the terminology inconsistent. Answer no if they name different concepts (different roles, states, objects or values), if one is a kind or a part of the other, or if they differ only in grammatical form (singular/plural, tense). (The paper gives no example for this attribute.)
    
    ## ITEMS  (id | text | target | why | Jev)
    
    ### imperative
    r1 | T1 | step S2 | undecided | leans declarative (p=0.44, samples [0.46, 0.42, 0.44])
    r2 | T4 | step S4 | undecided | leans declarative (p=0.44, samples [0.43, 0.44, 0.45])
    r3 | T6 | step S1 | undecided | leans imperative (p=0.5067, samples [0.49, 0.53, 0.5])
    r4 | T6 | step S3 | undecided | leans declarative (p=0.4067, samples [0.4, 0.37, 0.45])
    r5 | T10/S1, T12/S1 | step | undecided | leans imperative (p=0.6067, samples [0.58, 0.61, 0.63])
    r6 | T22 | step S13 | undecided | leans declarative (p=0.3833, samples [0.42, 0.39, 0.34])
    r7 | T28 | step S4 | undecided | leans declarative (p=0.3533, samples [0.35, 0.36, 0.35])
    r8 | T33 | step S2 | undecided | leans imperative (p=0.6233, samples [0.6, 0.65, 0.62])
    r9 | T34 | step S2 | undecided | leans declarative (p=0.36, samples [0.36, 0.36, 0.36])
    r10 | T38 | step S1 | undecided | leans imperative (p=0.5567, samples [0.53, 0.56, 0.58])
    r11 | T39 | step S1 | undecided | leans declarative (p=0.49, samples [0.51, 0.51, 0.45])
    r12 | T41 | step S1 | undecided | leans declarative (p=0.3667, samples [0.38, 0.36, 0.36])
    r13 | T41 | step S2 | undecided | leans declarative (p=0.42, samples [0.4, 0.43, 0.43])
    r14 | T43 | step S1 | undecided | leans imperative (p=0.5767, samples [0.54, 0.58, 0.61])
    r15 | T47 | step S2 | undecided | leans imperative (p=0.5133, samples [0.48, 0.53, 0.53])
    r16 | T48 | step S1 | undecided | leans declarative (p=0.3867, samples [0.43, 0.36, 0.37])
    r17 | T52/S2, T54/S2 | step | undecided | leans imperative (p=0.6133, samples [0.62, 0.62, 0.6])
    r18 | T58 | step S2 | undecided | leans imperative (p=0.63, samples [0.63, 0.63, 0.63])
    r19 | T61 | step S1 | undecided | leans imperative (p=0.57, samples [0.53, 0.58, 0.6])
    
    ### unstated_starting_state
    r20 | T1 | step S3 | undecided | leans no_unstated_state (p=0.37, samples [0.35, 0.37, 0.39])
    r21 | T11 | step S3 | undecided | leans no_unstated_state (p=0.4367, samples [0.48, 0.38, 0.45])
    r22 | T13 | step S3 | undecided | leans unstated_state (p=0.56, samples [0.58, 0.54, 0.56])
    r23 | T14 | step S3 | undecided | leans unstated_state (p=0.5167, samples [0.48, 0.58, 0.49])
    r24 | T17 | step S2 | undecided | leans no_unstated_state (p=0.41, samples [0.42, 0.41, 0.4])
    r25 | T18 | step S4 | undecided | leans no_unstated_state (p=0.45, samples [0.45, 0.45, 0.45])
    r26 | T23 | step S4 | undecided | leans no_unstated_state (p=0.43, samples [0.47, 0.4, 0.42])
    r27 | T25 | step S4 | undecided | leans no_unstated_state (p=0.39, samples [0.36, 0.39, 0.42])
    r28 | T25 | step S5 | undecided | leans no_unstated_state (p=0.3533, samples [0.33, 0.37, 0.36])
    r29 | T27/S4, T29/S5 | step | undecided | leans no_unstated_state (p=0.3867, samples [0.38, 0.4, 0.38])
    r30 | T30 | step S3 | undecided | leans no_unstated_state (p=0.45, samples [0.44, 0.48, 0.43])
    r31 | T35 | step S3 | undecided | leans no_unstated_state (p=0.4333, samples [0.42, 0.45, 0.43])
    r32 | T37 | step S3 | undecided | leans unstated_state (p=0.51, samples [0.51, 0.53, 0.49])
    r33 | T49 | step S4 | undecided | leans no_unstated_state (p=0.3567, samples [0.34, 0.36, 0.37])
    r34 | T50 | step S4 | undecided | leans no_unstated_state (p=0.3567, samples [0.32, 0.39, 0.36])
    r35 | T50 | step S5 | undecided | leans no_unstated_state (p=0.39, samples [0.37, 0.42, 0.38])
    r36 | T51 | step S5 | undecided | leans no_unstated_state (p=0.4133, samples [0.39, 0.44, 0.41])
    r37 | T56 | step S4 | undecided | leans no_unstated_state (p=0.36, samples [0.35, 0.36, 0.37])
    r38 | T57/S4, T59/S4, T60/S3 | step | undecided | leans no_unstated_state (p=0.4567, samples [0.5, 0.45, 0.42])
    r39 | T62 | step S11 | undecided | leans unstated_state (p=0.5067, samples [0.5, 0.53, 0.49])
    r40 | T63 | step S3 | undecided | leans no_unstated_state (p=0.48, samples [0.48, 0.49, 0.47])
    r41 | T66 | step S3 | undecided | leans no_unstated_state (p=0.36, samples [0.37, 0.36, 0.35])
    
    ### vague
    r42 | T2 | step S2 | undecided | leans clear (p=0.3567, samples [0.34, 0.37, 0.36])
    r43 | T7 | step S3 | undecided | leans vague (p=0.5033, samples [0.49, 0.5, 0.52])
    r44 | T8/S3, T9/S3 | step | undecided | leans clear (p=0.45, samples [0.45, 0.44, 0.46])
    r45 | T9 | step S4 | undecided | leans clear (p=0.3567, samples [0.33, 0.35, 0.39])
    r46 | T17 | step S1 | undecided | leans clear (p=0.3833, samples [0.36, 0.39, 0.4])
    r47 | T18 | step S2 | undecided | leans clear (p=0.4767, samples [0.47, 0.48, 0.48])
    r48 | T20 | step S2 | undecided | leans clear (p=0.45, samples [0.44, 0.44, 0.47])
    r49 | T20 | step S3 | undecided | leans clear (p=0.4267, samples [0.45, 0.43, 0.4])
    r50 | T21 | step S12 | undecided | leans clear (p=0.47, samples [0.49, 0.44, 0.48])
    r51 | T21 | step S13 | undecided | leans vague (p=0.5767, samples [0.54, 0.6, 0.59])
    r52 | T23 | step S3 | undecided | leans clear (p=0.3733, samples [0.4, 0.39, 0.33])
    r53 | T24 | step S2 | undecided | leans clear (p=0.3933, samples [0.37, 0.39, 0.42])
    r54 | T25 | step S4 | undecided | leans clear (p=0.39, samples [0.36, 0.42, 0.39])
    r55 | T31 | step S2 | undecided | leans clear (p=0.4933, samples [0.52, 0.49, 0.47])
    r56 | T31 | step S3 | undecided | leans clear (p=0.4133, samples [0.42, 0.4, 0.42])
    r57 | T32 | step S2 | undecided | leans clear (p=0.3933, samples [0.41, 0.37, 0.4])
    r58 | T32 | step S3 | undecided | leans clear (p=0.4433, samples [0.46, 0.42, 0.45])
    r59 | T36 | step S1 | undecided | leans clear (p=0.37, samples [0.39, 0.35, 0.37])
    r60 | T36 | step S3 | undecided | leans vague (p=0.6267, samples [0.58, 0.63, 0.67])
    r61 | T37 | step S1 | undecided | leans clear (p=0.41, samples [0.41, 0.44, 0.38])
    r62 | T37 | step S3 | undecided | leans clear (p=0.4567, samples [0.46, 0.45, 0.46])
    r63 | T47 | step S2 | undecided | leans clear (p=0.4967, samples [0.5, 0.45, 0.54])
    r64 | T51 | step S2 | undecided | leans vague (p=0.5067, samples [0.57, 0.49, 0.46])
    r65 | T51 | step S3 | undecided | leans clear (p=0.4667, samples [0.46, 0.5, 0.44])
    r66 | T53/S2, T55/S2 | step | undecided | leans vague (p=0.5067, samples [0.51, 0.5, 0.51])
    r67 | T53 | step S3 | undecided | leans clear (p=0.4733, samples [0.47, 0.46, 0.49])
    r68 | T53 | step S4 | undecided | leans vague (p=0.5, samples [0.49, 0.49, 0.52])
    r69 | T55 | step S3 | undecided | leans clear (p=0.4733, samples [0.42, 0.48, 0.52])
    r70 | T55 | step S4 | undecided | leans clear (p=0.43, samples [0.38, 0.43, 0.48])
    r71 | T56 | step S1 | undecided | leans vague (p=0.61, samples [0.64, 0.59, 0.6])
    r72 | T56 | step S3 | undecided | leans vague (p=0.6, samples [0.6, 0.59, 0.61])
    r73 | T57 | step S1 | undecided | leans vague (p=0.6367, samples [0.61, 0.65, 0.65])
    r74 | T57 | step S3 | undecided | leans vague (p=0.6433, samples [0.65, 0.64, 0.64])
    r75 | T59 | step S1 | undecided | leans vague (p=0.6, samples [0.6, 0.61, 0.59])
    r76 | T60 | step S1 | undecided | leans vague (p=0.52, samples [0.54, 0.51, 0.51])
    r77 | T63 | step S2 | undecided | leans clear (p=0.48, samples [0.49, 0.47, 0.48])
    r78 | T63 | step S3 | undecided | leans clear (p=0.4567, samples [0.46, 0.44, 0.47])
    r79 | T64 | step S2 | undecided | leans vague (p=0.58, samples [0.6, 0.57, 0.57])
    r80 | T66 | step S2 | undecided | leans clear (p=0.4833, samples [0.47, 0.49, 0.49])
    
    ### new_action
    r81 | T2 | step S3 | undecided | leans continuation (p=0.4667, samples [0.45, 0.48, 0.47])
    
    ### multi_purpose_events
    r82 | T2 | the scenario | undecided | leans multi_purpose (p=0.5567, samples [0.56, 0.54, 0.57])
    r83 | T7 | the scenario | undecided | leans single_purpose (p=0.4533, samples [0.42, 0.51, 0.43])
    
    ### separate_result
    r84 | T3 | step S5 | undecided | leans separate_result (p=0.6267, samples [0.64, 0.61, 0.63])
    r85 | T5 | step S5 | undecided | leans separate_result (p=0.5667, samples [0.57, 0.52, 0.61])
    r86 | T15 | step S3 | undecided | leans same_result (p=0.4633, samples [0.45, 0.47, 0.47])
    r87 | T16 | step S3 | undecided | leans separate_result (p=0.59, samples [0.58, 0.62, 0.57])
    r88 | T18 | step S3 | undecided | leans separate_result (p=0.6167, samples [0.63, 0.57, 0.65])
    r89 | T25 | step S4 | undecided | leans separate_result (p=0.6067, samples [0.6, 0.6, 0.62])
    r90 | T25 | step S5 | undecided | leans separate_result (p=0.5767, samples [0.59, 0.57, 0.57])
    r91 | T53 | step S3 | undecided | leans separate_result (p=0.58, samples [0.56, 0.59, 0.59])
    r92 | T53 | step S4 | undecided | leans separate_result (p=0.5467, samples [0.54, 0.52, 0.58])
    r93 | T55 | step S3 | undecided | leans separate_result (p=0.6, samples [0.6, 0.61, 0.59])
    r94 | T55 | step S4 | undecided | leans same_result (p=0.4967, samples [0.5, 0.51, 0.48])
    
    ### ungrounded_reference
    r95 | T7 | 'The coffee machine' in step S1 | undecided | leans domain_knowledge (p=0.3833, samples [0.38, 0.39, 0.38])
    r96 | T8 | 'the search engine' in step S2 | undecided | leans domain_knowledge (p=0.4367, samples [0.44, 0.45, 0.42])
    r97 | T9 | 'the search engine' in step S2 | undecided | leans domain_knowledge (p=0.4667, samples [0.47, 0.49, 0.44])
    r98 | T11/S1, T13/S1 | 'The coffee machine' in step | undecided | leans domain_knowledge (p=0.43, samples [0.43, 0.44, 0.42])
    r99 | T14 | 'the Nem platform' in step S1 | undecided | leans domain_knowledge (p=0.3967, samples [0.4, 0.39, 0.4])
    r100 | T21 | 'the customer type' in step S9 | undecided | leans domain_knowledge (p=0.4233, samples [0.41, 0.43, 0.43])
    r101 | T44 | 'the coffee machine' in step S1 | undecided | leans domain_knowledge (p=0.4433, samples [0.43, 0.46, 0.44])
    r102 | T45 | 'the machine' in step S1 | undecided | leans domain_knowledge (p=0.39, samples [0.4, 0.38, 0.39])
    r103 | T45 | 'the coffee button' in step S3 | undecided | leans ungrounded (p=0.5033, samples [0.52, 0.49, 0.5])
    r104 | T46 | 'the coffee button' in step S3 | undecided | leans domain_knowledge (p=0.47, samples [0.46, 0.49, 0.46])
    r105 | T47 | 'The coffee machine' in step S1 | undecided | leans domain_knowledge (p=0.4633, samples [0.47, 0.46, 0.46])
    r106 | T49 | 'The date' in step S2 | undecided | leans ungrounded (p=0.6133, samples [0.6, 0.62, 0.62])
    r107 | T50 | 'The date' in step S2 | undecided | leans domain_knowledge (p=0.39, samples [0.38, 0.38, 0.41])
    r108 | T51 | 'the date' in step S4 | undecided | leans domain_knowledge (p=0.4033, samples [0.41, 0.4, 0.4])
    r109 | T62 | 'the sign up page' in step S1 | undecided | leans domain_knowledge (p=0.4, samples [0.39, 0.42, 0.39])
    r110 | T62 | 'the firstname field' in step S2 | undecided | leans domain_knowledge (p=0.4367, samples [0.43, 0.45, 0.43])
    r111 | T62 | 'the sign up button' in step S10 | undecided | leans domain_knowledge (p=0.3933, samples [0.39, 0.4, 0.39])
    
    ### purpose_unidentifiable
    r112 | T7 | the scenario | undecided | leans purpose_clear (p=0.4533, samples [0.45, 0.44, 0.47])
    r113 | T9 | the scenario | undecided | leans purpose_clear (p=0.39, samples [0.33, 0.41, 0.43])
    r114 | T18 | the scenario | undecided | leans purpose_unclear (p=0.5, samples [0.52, 0.49, 0.49])
    r115 | T23 | the scenario | undecided | leans purpose_clear (p=0.4733, samples [0.45, 0.45, 0.52])
    r116 | T35 | the scenario | undecided | leans purpose_unclear (p=0.51, samples [0.52, 0.53, 0.48])
    r117 | T40 | the scenario | undecided | leans purpose_unclear (p=0.5467, samples [0.55, 0.53, 0.56])
    r118 | T42 | the scenario | undecided | leans purpose_unclear (p=0.5233, samples [0.47, 0.47, 0.63])
    r119 | T56 | the scenario | undecided | leans purpose_unclear (p=0.5133, samples [0.53, 0.52, 0.49])
    r120 | T57 | the scenario | undecided | leans purpose_clear (p=0.47, samples [0.45, 0.52, 0.44])
    
    ### jargon
    r121 | T19 | step S2 | undecided | leans no_jargon (p=0.4467, samples [0.45, 0.43, 0.46])
    r122 | T19 | step S3 | undecided | leans no_jargon (p=0.36, samples [0.36, 0.36, 0.36])
    r123 | T19 | step S4 | undecided | leans no_jargon (p=0.4333, samples [0.42, 0.42, 0.46])
    r124 | T26 | step S2 | undecided | leans jargon (p=0.55, samples [0.55, 0.55, 0.55])
    r125 | T28 | step S2 | undecided | leans jargon (p=0.5733, samples [0.58, 0.57, 0.57])
    r126 | T28 | step S3 | undecided | leans jargon (p=0.5933, samples [0.59, 0.62, 0.57])
    r127 | T28 | step S4 | undecided | leans no_jargon (p=0.44, samples [0.47, 0.43, 0.42])
    r128 | T38 | step S1 | undecided | leans jargon (p=0.6, samples [0.62, 0.6, 0.58])
    r129 | T52 | step S1 | undecided | leans no_jargon (p=0.49, samples [0.47, 0.52, 0.48])
    r130 | T52 | step S4 | undecided | leans no_jargon (p=0.38, samples [0.37, 0.42, 0.35])
    r131 | T54 | step S1 | undecided | leans no_jargon (p=0.38, samples [0.39, 0.37, 0.38])
    r132 | T65 | step S3 | undecided | leans jargon (p=0.5267, samples [0.51, 0.51, 0.56])
    
    ### given_action
    r133 | T18 | step S2 | undecided | leans action (p=0.58, samples [0.53, 0.63, 0.58])
    r134 | T25 | step S1 | undecided | leans state (p=0.4167, samples [0.43, 0.44, 0.38])
    r135 | T29 | step S2 | undecided | leans state (p=0.38, samples [0.37, 0.29, 0.48])
    
    ### same_concept
    r136 | T67 | 'account' vs 'balance' | undecided | leans synonym (p=0.5133, samples [0.53, 0.52, 0.49])
    r137 | T68 | 'balance' vs 'bank account' | undecided | leans distinct_concept (p=0.37, samples [0.36, 0.38, 0.37])
    r138 | T69 | 'login' vs 'login page' | undecided | leans distinct_concept (p=0.4633, samples [0.5, 0.47, 0.42])
    r139 | T69 | 'login' vs 'navigation' | undecided | leans distinct_concept (p=0.4833, samples [0.46, 0.49, 0.5])
    r140 | T70 | 'account' vs 'account harvest' | undecided | leans distinct_concept (p=0.43, samples [0.42, 0.43, 0.44])
    r141 | T71 | 'contact' vs 'customer' | undecided | leans distinct_concept (p=0.39, samples [0.39, 0.39, 0.39])
    r142 | T72 | 'customer' vs 'customer contact' | undecided | leans distinct_concept (p=0.45, samples [0.46, 0.44, 0.45])
    r143 | T73 | 'customer contact' vs 'premium customer account' | undecided | leans distinct_concept (p=0.36, samples [0.36, 0.39, 0.33])
    r144 | T74 | 'app' vs 'use' | undecided | leans distinct_concept (p=0.4167, samples [0.4, 0.42, 0.43])
    r145 | T75 | 'response status code' vs 'response status code match' | undecided | leans distinct_concept (p=0.4433, samples [0.44, 0.44, 0.45])
    
    ## TEXTS
    
    ### T1
    feature:
      title: Address book
    scenario:
      title: Empty address book
      kind: Scenario
      steps:
        S1 Given Address book is running
        S2 When I create new address book
        S3 Then Address book is empty
    
    ### T2
    feature:
      title: Address book
    scenario:
      title: Address book with one person
      kind: Scenario
      steps:
        S1 Given Address book is running
        S2 When I create new address book
        S3 And I add a new person 'Tom', 'Paw', 'tom@m.com', '200300400' to address book
        S4 Then Address book contains '1' person
    
    ### T3
    feature:
      title: ATM
    scenario:
      title: Eric wants to withdraw money from his bank account at an ATM
      kind: Scenario
      steps:
        S1 Given Eric has a valid credit or debit card
        S2 And his account balance is $100
        S3 When He inserts his card
        S4 Then The ATM should return $45
        S5 And his account balance is $55
    
    ### T4
    feature:
      title: ATM
    scenario:
      title: A user attempts to withdraw more money than they have in their account
      kind: Scenario
      steps:
        S1 Given John has a valid credit card or debit card
        S2 And his balance is $⟨n⟩
        S3 When He inserts his card
        S4 And withdraws $⟨n⟩
        S5 Then The ATM displays an error
        S6 And returns his card
        S7 But his balance remains $⟨n⟩
    
    ### T5
    feature:
      title: ATM
    scenario:
      title: A user attempts to withdraw more money than they have in their account
      kind: Scenario
      steps:
        S1 Given John has a valid credit card or debit card
        S2 And his balance is $20
        S3 When He inserts his card
        S4 And withdraws $40
        S5 Then The ATM displays an error
        S6 And returns his card
        S7 But his balance remains $20
    
    ### T6
    feature:
      title: Bad usage
    scenario:
      title: Full grounds does not block coffee
      kind: Scenario
      steps:
        S1 Given The coffee machine is started
        S2 And I handle everything except the grounds
        S3 When I take ⟨value⟩ coffees
        S4 Then The message ⟨value⟩ should be displayed
        S5 And coffee should be served
    
    ### T7
    feature:
      title: Bad usage
    scenario:
      title: Full grounds does not block coffee
      kind: Scenario
      steps:
        S1 Given The coffee machine is started
        S2 And I handle everything except the grounds
        S3 When I take "50" coffees
        S4 Then The message "empty grounds" should be displayed
        S5 And coffee should be served
    
    ### T8
    feature:
      title: BDD implementation using cucumber
    scenario:
      title: Scenario 1
      kind: Scenario
      steps:
        S1 Given User is navigated to Google Home Page
        S2 When User searched "Selenium" in the search engine
        S3 Then Clicked on the search button
        S4 And user can see search results for Selenium in the web browser
    
    ### T9
    feature:
      title: BDD implementation using cucumber
    scenario:
      title: Scenario 2
      kind: Scenario
      steps:
        S1 Given User is navigated to Google Home Page
        S2 When User searched "Cucumber" in the search engine
        S3 Then Clicked on the search button
        S4 And user can see search results for Cucumber in the web browser
    
    ### T10
    feature:
      title: Can be configured
    scenario:
      title: Display setting
      kind: Scenario
      steps:
        S1 Given The coffee machine is started
        S2 When I switch to settings mode
        S3 Then Displayed message is: ⟨value⟩
    
    ### T11
    feature:
      title: Can be configured
    scenario:
      title: Display setting
      kind: Scenario
      steps:
        S1 Given The coffee machine is started
        S2 When I switch to settings mode
        S3 Then Displayed message is: "..."
    
    ### T12
    feature:
      title: Can be configured
    scenario:
      title: Default setting
      kind: Scenario
      steps:
        S1 Given The coffee machine is started
        S2 When I switch to settings mode
        S3 Then Settings should be: ⟨value⟩
    
    ### T13
    feature:
      title: Can be configured
    scenario:
      title: Default setting
      kind: Scenario
      steps:
        S1 Given The coffee machine is started
        S2 When I switch to settings mode
        S3 Then Settings should be: "..."
    
    ### T14
    feature:
      title: Can Bob transfer 1 assets to Jill
    scenario:
      title: Bob transfers 10 XEM to Jill
      kind: Scenario
      steps:
        S1 Given Jill has an account on the Nem platform
        S2 When Bob transfer 10 XEM to Jill
        S3 Then Jill should have 10 XEM
    
    ### T15
    feature:
      title: Change default language
    scenario:
      title: Change default language
      kind: Scenario
      steps:
        S1 Given I am logged into the system as "jparker"
        S2 When I update my language to "polish"
        S3 Then My default language should be updated to "Polish"
        S4 And I should see the message "Profil zaktualizowany"
    
    ### T16
    feature:
      title: Change default language
    scenario:
      title: Update default language
      kind: Scenario
      steps:
        S1 Given I am logged into the system as "pdavis"
        S2 When I update my language to "Italian"
        S3 Then My default language should be updated to "Italian"
        S4 And I should see the message "Profilo aggiornato"
    
    ### T17
    feature:
      title: Connecting a client
    scenario:
      title: The test server is idle and awaits connections
      kind: Scenario
      steps:
        S1 Given The test server is ready
        S2 Then The server has 0 active connections
    
    ### T18
    feature:
      title: Connecting a client
    scenario:
      title: The client is instantiated and creates a connection
      kind: Scenario
      steps:
        S1 Given The test server is ready
        S2 And the client is initialized
        S3 Then The server has 1 active connections
        S4 And the clients connection state is "AWAITING_CONNECTION"
    
    ### T19
    feature:
      title: Connecting a client
    scenario:
      title: The client is instantiated and creates a connection
      kind: Scenario
      steps:
        S1 Given The test server is ready
        S2 And the client is initialized
        S3 Then The server has ⟨n⟩ active connections
        S4 And the clients connection state is ⟨value⟩
    
    ### T20
    feature:
      title: Creating new contacts
    scenario:
      title: Creating a new customer contact
      kind: Scenario
      steps:
        S1 Given Sally is a support user
        S2 When She creates a new customer contact
        S3 Then The contact should be created
        S4 And the contact details should be displayed
    
    ### T21
    feature:
      title: Creating new contacts
    scenario:
      title: Create a new premium customer account
      kind: Scenario
      steps:
        S1 Given I am on the home page
        S2 When I click on the "Customers" icon
        S3 And I click on "Accounts"
        S4 And I click "New"
        S5 When I enter "Ritchie Rich" in the "Full Name" field
        S6 And I enter "ritchie@is.rich.com" in the "Email" field
        S7 And I enter "10 Rich Street, Cashville" in the Address field
        S8 And I enter "USA" in the Country field
        S9 And I select "Premium" in the customer type dropdown
        S10 And I click on "Create"
        S11 Then the customer should be created
        S12 And the customer details should be displayed
        S13 When the customer logs on
        S14 Then the Premium Welcome Page should be displayed
    
    ### T22
    feature:
      title: Creating new contacts
    scenario:
      title: Create a new premium customer account
      kind: Scenario
      steps:
        S1 Given I am on the home page
        S2 When I click on the ⟨value⟩ icon
        S3 And I click on ⟨value⟩
        S4 And I click ⟨value⟩
        S5 When I enter ⟨value⟩ in the ⟨value⟩ field
        S6 And I enter ⟨value⟩ in the ⟨value⟩ field
        S7 And I enter ⟨value⟩ in the Address field
        S8 And I enter ⟨value⟩ in the Country field
        S9 And I select ⟨value⟩ in the customer type dropdown
        S10 And I click on ⟨value⟩
        S11 Then the customer should be created
        S12 And the customer details should be displayed
        S13 When the customer logs on
        S14 Then the Premium Welcome Page should be displayed
    
    ### T23
    feature:
      title: Dark coffee should be served in promo mugs
    scenario:
      title: Purchase promo coffee
      kind: Scenario
      steps:
        S1 Given A menu order
        S2 When I purchase a 'dark' coffee
        S3 Then I expect to be served in a dark mug
        S4 And I expect a message 'coffees are not sold on Tuesdays'
    
    ### T24
    feature:
      title: Go to home page Display the title
    scenario:
      title: Home page
      kind: Scenario
      steps:
        S1 Given I am on the home page
        S2 When I do nothing
        S3 Then I should see the title
    
    ### T25
    feature:
      title: Guest book
    scenario:
      title: With valid credentials
      kind: Scenario
      steps:
        S1 Given I am on the "guests/create"
        S2 And I fill in "name" with "John Doe"
        S3 And I press "submit"
        S4 Then I should see "Guest book"
        S5 And I should see "John Doe"
    
    ### T26
    feature:
      title: Harvest a block (As Alice, I want to harvest a block, so that I obtain the resulting fees )
    scenario:
      title: An account harvest a block
      kind: Scenario
      steps:
        S1 Given Alice has ⟨n⟩ ⟨value⟩ in her account
        S2 And is running a node
        S3 When She harvests a block
        S4 Then She should get the resulting fees
    
    ### T27
    feature:
      title: Harvest a block (As Alice, I want to harvest a block, so that I obtain the resulting fees )
    scenario:
      title: An account harvest a block
      kind: Scenario
      steps:
        S1 Given Alice has 10000 "cat.harvest" in her account
        S2 And is running a node
        S3 When She harvests a block
        S4 Then She should get the resulting fees
    
    ### T28
    feature:
      title: Harvest a block (As Alice, I want to harvest a block, so that I obtain the resulting fees )
    scenario:
      title: An remote account harvests a block
      kind: Scenario
      steps:
        S1 Given Alice has ⟨n⟩ ⟨value⟩ in her account
        S2 And Alice delegated her account importance to ⟨value⟩
        S3 And ⟨value⟩ is running a node
        S4 When ⟨value⟩ harvests a block using ⟨value⟩ remote account
        S5 Then She should get the resulting fees
    
    ### T29
    feature:
      title: Harvest a block (As Alice, I want to harvest a block, so that I obtain the resulting fees )
    scenario:
      title: An remote account harvests a block
      kind: Scenario
      steps:
        S1 Given Alice has 10000 "cat.harvest" in her account
        S2 And Alice delegated her account importance to "Bob"
        S3 And "Bob" is running a node
        S4 When "Bob" harvests a block using "Alice" remote account
        S5 Then She should get the resulting fees
    
    ### T30
    feature:
      title: Harvest a block (As Alice, I want to harvest a block, so that I obtain the resulting fees )
    scenario:
      title: An account tries to harvest a block without having enough harvesting asset
      kind: Scenario
      steps:
        S1 Given Alice has 9999 "cat.harvest" in her account
        S2 When She tries to harvest a block
        S3 Then She should receive the error "Failure_Core_Block_Harvester_Ineligible"
    
    ### T31
    feature:
      title: Inventory counts
    scenario:
      title: Coffee should reduce inventory count when purchased
      kind: Scenario
      steps:
        S1 Given An inventory list of <number> coffees
        S2 When I purchase a coffee
        S3 And I receive it
        S4 Then I expect the inventory count equal to <count>
    
    ### T32
    feature:
      title: Missing feature description
    scenario:
      title: Missing description
      kind: Scenario
      steps:
        S1 Given A file name "lint.feature" with: spec
        S2 When I run 'ruby lint.rb'
        S3 Then It should fail with exactly: "A message"
    
    ### T33
    feature:
      title: Missing feature description
    scenario:
      title: Missing description
      kind: Scenario
      steps:
        S1 Given A file name ⟨value⟩ with: spec
        S2 When I run ⟨value⟩
        S3 Then It should fail with exactly: ⟨value⟩
    
    ### T34
    feature:
      title: Multiple site support(Only blog owner can post to a blog, except administrators who can post to all blogs )
    scenario:
      title: Dr. Bill posts to his own blog
      kind: Scenario
      steps:
        S1 Given I am logged in as Dr. Bill
        S2 When I try to post to ⟨value⟩
        S3 Then I should see ⟨value⟩
    
    ### T35
    feature:
      title: Multiple site support(Only blog owner can post to a blog, except administrators who can post to all blogs )
    scenario:
      title: Greg posts to a client's blog
      kind: Scenario
      steps:
        S1 Given I am logged in as Greg
        S2 When I try to post to "Expensive Therapy"
        S3 Then I should see "Your article was published"
    
    ### T36
    feature:
      title: Overdue tasks(Let users know when tasks are overdue, even when using other features of the app)
    scenario:
      title: First use of the day
      kind: Scenario
      steps:
        S1 Given I last used the app yesterday
        S2 When I use the app
        S3 Then I am notified about overdue tasks
    
    ### T37
    feature:
      title: Overdue tasks(Let users know when tasks are overdue, even when using other features of the app)
    scenario:
      title: Already used today
      kind: Scenario
      steps:
        S1 Given I last used the app earlier today
        S2 When I use the app
        S3 Then I am not notified about overdue tasks
    
    ### T38
    feature:
      title: Search google with a long task before
    scenario:
      title: Common search
      kind: Scenario
      steps:
        S1 Given I execute a long task in my database
        S2 When I type search word ⟨value⟩
        S3 And press ⟨value⟩
        S4 Then I have some results
    
    ### T39
    feature:
      title: Search google with a long task before
    scenario:
      title: Common search
      kind: Scenario
      steps:
        S1 Given I'm at Google
        S2 When I type search word ⟨value⟩
        S3 And press ⟨value⟩
        S4 Then I have some results
    
    ### T40
    feature:
      title: Search google with a long task before
    scenario:
      title: Common search
      kind: Scenario
      steps:
        S1 Given I'm at Google
        S2 When I type search word 'github'
        S3 And press 'Search'
        S4 Then I have some results
    
    ### T41
    feature:
      title: Select internationalisation
    scenario:
      title: No messages are displayed when machine is shut down
      kind: Scenario
      steps:
        S1 Given The coffee machine is started
        S2 When I shutdown the coffee machine
        S3 Then Message ⟨value⟩ should be displayed
    
    ### T42
    feature:
      title: Select internationalisation
    scenario:
      title: No messages are displayed when machine is shut down
      kind: Scenario
      steps:
        S1 Given The coffee machine is started
        S2 When I shutdown the coffee machine
        S3 Then Message "" should be displayed
    
    ### T43
    feature:
      title: Select internationalisation
    scenario:
      title: Messages are based on language
      kind: Scenario
      steps:
        S1 When I start the coffee machine using language ⟨value⟩
        S2 Then Message ⟨value⟩ should be displayed
    
    ### T44
    feature:
      title: Select internationalisation
    scenario:
      title: Messages are based on language
      kind: Scenario
      steps:
        S1 When I start the coffee machine using language "<languages>"
        S2 Then Message "<ready_message>" should be displayed
    
    ### T45
    feature:
      title: Serve another coffee
    scenario:
      title: Buy another coffee
      kind: Scenario
      steps:
        S1 Given There are at least 1 coffees left in the machine
        S2 And I have deposited 1$
        S3 When I press the coffee button
        S4 Then I should be served a coffee
    
    ### T46
    feature:
      title: Serve coffee
    scenario:
      title: Buy last coffee
      kind: Scenario
      steps:
        S1 Given There are 1 coffees left in the machine
        S2 And I have deposited 1$
        S3 When I press the coffee button
        S4 Then I should be served a coffee
    
    ### T47
    feature:
      title: Serve coffee
    scenario:
      title: Simple use
      kind: Scenario
      steps:
        S1 Given The coffee machine is started
        S2 When I take a coffee
        S3 Then Coffee should be served
    
    ### T48
    feature:
      title: Shop should be closed on Tuesdays
    scenario:
      title: The shop should be closed on Tuesday
      kind: Scenario
      steps:
        S1 Given A menu order
        S2 When The date is Tuesday
        S3 Then I expect the inventory count equal to the previous count
        S4 And I expect a message ⟨value⟩
    
    ### T49
    feature:
      title: Shop should be closed on Tuesdays
    scenario:
      title: The shop should be closed on Tuesday
      kind: Scenario
      steps:
        S1 Given A menu order
        S2 When The date is Tuesday
        S3 Then I expect the inventory count equal to the previous count
        S4 And I expect a message 'coffees are not sold on Tuesdays'
    
    ### T50
    feature:
      title: Shop should order more coffee on Tuesdays
    scenario:
      title: Reorder 5 coffees with 0 count on Tuesday
      kind: Scenario
      steps:
        S1 Given An inventory order
        S2 When The date is Tuesday
        S3 And the inventory count of coffees in 0
        S4 Then I expect the inventory order to be placed
        S5 And I expect the coffees ordered to be 5
    
    ### T51
    feature:
      title: Shop should reduce price of leftover coffees on Mondays
    scenario:
      title: Purchase coffee on Mondays reduces cost if count > 3
      kind: Scenario
      steps:
        S1 Given A menu order
        S2 When I purchase a coffee
        S3 And the inventory count of coffee is > 3
        S4 And the date is Monday
        S5 Then I expect the price of the coffee to be price * .5
    
    ### T52
    feature:
      title: Status code(  Background: Given I expect ⟨value⟩ to be ⟨value⟩)
    scenario:
      title: Response status code matches
      kind: Scenario
      steps:
        S1 Given The actual ⟨value⟩ is ⟨value⟩
        S2 When Gavel validates the HTTP message
        S3 Then The actual HTTP message is valid
        S4 And the ⟨value⟩ is valid
    
    ### T53
    feature:
      title: Status code(  Background: Given I expect "statusCode" to be "200")
    scenario:
      title: Response status code matches
      kind: Scenario
      steps:
        S1 Given The actual "statusCode" is "200"
        S2 When Gavel validates the HTTP message
        S3 Then The actual HTTP message is valid
        S4 And the "statusCode" is valid
    
    ### T54
    feature:
      title: Status code(  Background: Given I expect ⟨value⟩ to be ⟨value⟩)
    scenario:
      title: Response status code is different
      kind: Scenario
      steps:
        S1 Given The actual ⟨value⟩ is ⟨value⟩
        S2 When Gavel validates the HTTP message
        S3 Then The actual HTTP message is NOT valid
        S4 And the ⟨value⟩ is NOT valid
    
    ### T55
    feature:
      title: Status code(  Background: Given I expect "statusCode" to be "200")
    scenario:
      title: Response status code is different
      kind: Scenario
      steps:
        S1 Given The actual "statusCode" is "500"
        S2 When Gavel validates the HTTP message
        S3 Then The actual HTTP message is NOT valid
        S4 And the "statusCode" is NOT valid
    
    ### T56
    feature:
      title: Test CRUD methods in sample Employee REST API testing
    scenario:
      title: Add employee record
      kind: Scenario
      steps:
        S1 Given I set POST employee service API endpoint
        S2 When I set request header
        S3 And send a POST HTTP request
        S4 Then I receive valid response
    
    ### T57
    feature:
      title: Test CRUD methods in sample Employee REST API testing
    scenario:
      title: Update employee record
      kind: Scenario
      steps:
        S1 Given I set PUT employee service API endpoint
        S2 When I set update request body
        S3 And send GET HTTP request
        S4 Then I receive valid HTTP response code 200
    
    ### T58
    feature:
      title: Test CRUD methods in sample Employee REST API testing
    scenario:
      title: Update employee record
      kind: Scenario
      steps:
        S1 Given I set PUT employee service API endpoint
        S2 When I set update request body
        S3 And send GET HTTP request
        S4 Then I receive valid HTTP response code ⟨n⟩
    
    ### T59
    feature:
      title: Test CRUD methods in sample Employee REST API testing
    scenario:
      title: Get employee record
      kind: Scenario
      steps:
        S1 Given I set GET employee service API endpoint
        S2 When I set request header
        S3 And send a GET HTTP request
        S4 Then I receive valid HTTP response code 200
    
    ### T60
    feature:
      title: Test CRUD methods in sample Employee REST API testing
    scenario:
      title: Delete employee record
      kind: Scenario
      steps:
        S1 Given I set DELETE employee service API endpoint
        S2 When I send DELETE HTTP request
        S3 Then I receive valid HTTP response code 200
    
    ### T61
    feature:
      title: User is able to create an account
    scenario:
      title: Successful account creation
      kind: Scenario
      steps:
        S1 Given The User is on the sign-up page
        S2 When The User enters ⟨value⟩ into the firstname field
        S3 When The User enters ⟨value⟩ into the lastname field
        S4 When The User enters ⟨value⟩ into the username field
        S5 When The User enters ⟨value⟩ into the password field
        S6 When The User enters ⟨value⟩ into the height field
        S7 When The User enters ⟨value⟩ into the weight field
        S8 When The User enters ⟨value⟩ into the gender field
        S9 When The User enters ⟨value⟩ into the age field
        S10 When The User clicks on the sign-up button
        S11 Then The title should be ⟨value⟩
    
    ### T62
    feature:
      title: User is able to create an account
    scenario:
      title: Successful account creation
      kind: Scenario
      steps:
        S1 Given The User is on the sign-up page
        S2 When The User enters <firstname> into the firstname field
        S3 When The User enters <lastname> into the lastname field
        S4 When The User enters <username> into the username field
        S5 When The User enters <password> into the password field
        S6 When The User enters <height> into the height field
        S7 When The User enters <weight> into the weight field
        S8 When The User enters <gender> into the gender field
        S9 When The User enters <age> into the age field
        S10 When The User clicks on the sign-up button
        S11 Then The title should be <title>
    
    ### T63
    feature:
      title: Write comments
    scenario:
      title: Leave a comment with all info filled in
      kind: Scenario
      steps:
        S1 Given that I select the post
        S2 When I add a comment with name, email and body
        S3 Then I will see the comment on the blog
    
    ### T64
    feature:
      title: Write comments
    scenario:
      title: Leave a comment with name field not filled in
      kind: Scenario
      steps:
        S1 Given that I select the post
        S2 When I add a comment with email and body
        S3 Then I will see the message "ERROR:please fill in the required "fields(name, email)"
    
    ### T65
    feature:
      title: Write comments
    scenario:
      title: Leave a comment with name field not filled in
      kind: Scenario
      steps:
        S1 Given that I select the post
        S2 When I add a comment with email and body
        S3 Then I will see the message ⟨value⟩fields(name, email)"
    
    ### T66
    feature:
      title: Write comments
    scenario:
      title: Leave a comment without body
      kind: Scenario
      steps:
        S1 Given that I select the post
        S2 When I add a comment with name and email
        S3 Then I will see an empty comment on the blog
    
    ### T67
    steps_using_each_term:
      account:
        A user attempts to withdraw more money than they have in their account
      account balance:
        his account balance is $100
        his account balance is $55
      balance:
        his balance is $20
        his balance remains $20
      bank account:
        Eric wants to withdraw money from his bank account at an ATM
      card:
        He inserts his card
        returns his card
      credit card:
        John has a valid credit card or debit card
      debit card:
        Eric has a valid credit or debit card
        John has a valid credit card or debit card
      error:
        The ATM displays an error
      money:
        Eric wants to withdraw money from his bank account at an ATM
        A user attempts to withdraw more money than they have in their account
    
    ### T68
    steps_using_each_term:
      account balance:
        his account balance is $100
        his account balance is $55
      balance:
        his balance is $20
        his balance remains $20
      bank account:
        Eric wants to withdraw money from his bank account at an ATM
      card:
        He inserts his card
        returns his card
      credit card:
        John has a valid credit card or debit card
      debit card:
        Eric has a valid credit or debit card
        John has a valid credit card or debit card
      error:
        The ATM displays an error
      money:
        Eric wants to withdraw money from his bank account at an ATM
        A user attempts to withdraw more money than they have in their account
      user:
        A user attempts to withdraw more money than they have in their account
    
    ### T69
    steps_using_each_term:
      login:
        Login to gmail using cucumber plugin
      login page:
        User is navigation to gmail login page
      navigation:
        User is navigation to gmail login page
      password:
        user need to enter username as "Username" and password as "Password"
      scenario:
        Scenario 1
        Scenario 2
      search button:
        Clicked on the search button
      search engine:
        User searched "Selenium" in the search engine
        User searched "Cucumber" in the search engine
      search result:
        user can see search results for Selenium in the web browser
        user can see search results for Cucumber in the web browser
      selenium:
        user can see search results for Selenium in the web browser
      user:
        user need to enter username as "Username" and password as "Password"
        user can see search results for Selenium in the web browser
        user can see search results for Cucumber in the web browser
      username:
        user need to enter username as "Username" and password as "Password"
      web browser:
        user can see search results for Selenium in the web browser
        user can see search results for Cucumber in the web browser
    
    ### T70
    steps_using_each_term:
      account:
        Jill has an account on the Nem platform
        Alice has 10000 "cat.harvest" in her account
        An remote account harvests a block
        "Bob" harvests a block using "Alice" remote account
      account harvest:
        An account harvest a block
      account importance:
        Alice delegated her account importance to "Bob"
      block:
        She harvests a block
        An remote account harvests a block
        "Bob" harvests a block using "Alice" remote account
        An account tries to harvest a block without having enough harvesting asset
      fee:
        She should get the resulting fees
      harvesting asset:
        An account tries to harvest a block without having enough harvesting asset
      node:
        is running a node
        "Bob" is running a node
      platform:
        Jill has an account on the Nem platform
    
    ### T71
    steps_using_each_term:
      contact:
        The contact should be created
      contact detail:
        the contact details should be displayed
      customer:
        the customer should be created
        the customer logs on
      customer contact:
        Creating a new customer contact
        She creates a new customer contact
      customer detail:
        the customer details should be displayed
      customer type:
        I select "Premium" in the customer type dropdown
      field:
        I enter "Ritchie Rich" in the "Full Name" field
        I enter "ritchie@is.rich.com" in the "Email" field
        I enter "10 Rich Street, Cashville" in the Address field
        I enter "USA" in the Country field
      home page:
        I am on the home page
      icon:
        I click on the "Customers" icon
      premium customer account:
        Create a new premium customer account
      support user:
        Sally is a support user
    
    ### T72
    steps_using_each_term:
      contact detail:
        the contact details should be displayed
      customer:
        the customer should be created
        the customer logs on
      customer contact:
        Creating a new customer contact
        She creates a new customer contact
      customer detail:
        the customer details should be displayed
      customer type:
        I select "Premium" in the customer type dropdown
      field:
        I enter "Ritchie Rich" in the "Full Name" field
        I enter "ritchie@is.rich.com" in the "Email" field
        I enter "10 Rich Street, Cashville" in the Address field
        I enter "USA" in the Country field
      home page:
        I am on the home page
      icon:
        I click on the "Customers" icon
      premium customer account:
        Create a new premium customer account
      support user:
        Sally is a support user
    
    ### T73
    steps_using_each_term:
      customer:
        the customer should be created
        the customer logs on
      customer contact:
        Creating a new customer contact
        She creates a new customer contact
      customer detail:
        the customer details should be displayed
      customer type:
        I select "Premium" in the customer type dropdown
      field:
        I enter "Ritchie Rich" in the "Full Name" field
        I enter "ritchie@is.rich.com" in the "Email" field
        I enter "10 Rich Street, Cashville" in the Address field
        I enter "USA" in the Country field
      home page:
        I am on the home page
      icon:
        I click on the "Customers" icon
      premium customer account:
        Create a new premium customer account
      support user:
        Sally is a support user
    
    ### T74
    steps_using_each_term:
      app:
        I last used the app yesterday
        I use the app
        I last used the app earlier today
      blog:
        Dr. Bill posts to his own blog
        Dr. Bill tries to post somebody else's blog, and fails
        Greg posts to a client's blog
      day:
        First use of the day
      post:
        Dr. Bill posts to his own blog
      task:
        I am notified about overdue tasks
        I am not notified about overdue tasks
      use:
        First use of the day
    
    ### T75
    steps_using_each_term:
      message:
        Gavel validates the HTTP message
        The actual HTTP message is valid
        The actual HTTP message is NOT valid
      response status code:
        Response status code is different
      response status code match:
        Response status code matches
    ✓ • 0ms

## Assistant

Jev completed all 654 sampled calls with no failures. I’ll now review the 145 grouped items it left undecided, then validate the decisions and generate the JSON and Excel reports.

## Activity

    $ sed -n '210,695p' /app/.qabage-work/packets/review.md
    
    ### jargon
    r121 | T19 | step S2 | undecided | leans no_jargon (p=0.4467, samples [0.45, 0.43, 0.46])
    r122 | T19 | step S3 | undecided | leans no_jargon (p=0.36, samples [0.36, 0.36, 0.36])
    r123 | T19 | step S4 | undecided | leans no_jargon (p=0.4333, samples [0.42, 0.42, 0.46])
    r124 | T26 | step S2 | undecided | leans jargon (p=0.55, samples [0.55, 0.55, 0.55])
    r125 | T28 | step S2 | undecided | leans jargon (p=0.5733, samples [0.58, 0.57, 0.57])
    r126 | T28 | step S3 | undecided | leans jargon (p=0.5933, samples [0.59, 0.62, 0.57])
    r127 | T28 | step S4 | undecided | leans no_jargon (p=0.44, samples [0.47, 0.43, 0.42])
    r128 | T38 | step S1 | undecided | leans jargon (p=0.6, samples [0.62, 0.6, 0.58])
    r129 | T52 | step S1 | undecided | leans no_jargon (p=0.49, samples [0.47, 0.52, 0.48])
    r130 | T52 | step S4 | undecided | leans no_jargon (p=0.38, samples [0.37, 0.42, 0.35])
    r131 | T54 | step S1 | undecided | leans no_jargon (p=0.38, samples [0.39, 0.37, 0.38])
    r132 | T65 | step S3 | undecided | leans jargon (p=0.5267, samples [0.51, 0.51, 0.56])
    
    ### given_action
    r133 | T18 | step S2 | undecided | leans action (p=0.58, samples [0.53, 0.63, 0.58])
    r134 | T25 | step S1 | undecided | leans state (p=0.4167, samples [0.43, 0.44, 0.38])
    r135 | T29 | step S2 | undecided | leans state (p=0.38, samples [0.37, 0.29, 0.48])
    
    ### same_concept
    r136 | T67 | 'account' vs 'balance' | undecided | leans synonym (p=0.5133, samples [0.53, 0.52, 0.49])
    r137 | T68 | 'balance' vs 'bank account' | undecided | leans distinct_concept (p=0.37, samples [0.36, 0.38, 0.37])
    r138 | T69 | 'login' vs 'login page' | undecided | leans distinct_concept (p=0.4633, samples [0.5, 0.47, 0.42])
    r139 | T69 | 'login' vs 'navigation' | undecided | leans distinct_concept (p=0.4833, samples [0.46, 0.49, 0.5])
    r140 | T70 | 'account' vs 'account harvest' | undecided | leans distinct_concept (p=0.43, samples [0.42, 0.43, 0.44])
    r141 | T71 | 'contact' vs 'customer' | undecided | leans distinct_concept (p=0.39, samples [0.39, 0.39, 0.39])
    r142 | T72 | 'customer' vs 'customer contact' | undecided | leans distinct_concept (p=0.45, samples [0.46, 0.44, 0.45])
    r143 | T73 | 'customer contact' vs 'premium customer account' | undecided | leans distinct_concept (p=0.36, samples [0.36, 0.39, 0.33])
    r144 | T74 | 'app' vs 'use' | undecided | leans distinct_concept (p=0.4167, samples [0.4, 0.42, 0.43])
    r145 | T75 | 'response status code' vs 'response status code match' | undecided | leans distinct_concept (p=0.4433, samples [0.44, 0.44, 0.45])
    
    ## TEXTS
    
    ### T1
    feature:
      title: Address book
    scenario:
      title: Empty address book
      kind: Scenario
      steps:
        S1 Given Address book is running
        S2 When I create new address book
        S3 Then Address book is empty
    
    ### T2
    feature:
      title: Address book
    scenario:
      title: Address book with one person
      kind: Scenario
      steps:
        S1 Given Address book is running
        S2 When I create new address book
        S3 And I add a new person 'Tom', 'Paw', 'tom@m.com', '200300400' to address book
        S4 Then Address book contains '1' person
    
    ### T3
    feature:
      title: ATM
    scenario:
      title: Eric wants to withdraw money from his bank account at an ATM
      kind: Scenario
      steps:
        S1 Given Eric has a valid credit or debit card
        S2 And his account balance is $100
        S3 When He inserts his card
        S4 Then The ATM should return $45
        S5 And his account balance is $55
    
    ### T4
    feature:
      title: ATM
    scenario:
      title: A user attempts to withdraw more money than they have in their account
      kind: Scenario
      steps:
        S1 Given John has a valid credit card or debit card
        S2 And his balance is $⟨n⟩
        S3 When He inserts his card
        S4 And withdraws $⟨n⟩
        S5 Then The ATM displays an error
        S6 And returns his card
        S7 But his balance remains $⟨n⟩
    
    ### T5
    feature:
      title: ATM
    scenario:
      title: A user attempts to withdraw more money than they have in their account
      kind: Scenario
      steps:
        S1 Given John has a valid credit card or debit card
        S2 And his balance is $20
        S3 When He inserts his card
        S4 And withdraws $40
        S5 Then The ATM displays an error
        S6 And returns his card
        S7 But his balance remains $20
    
    ### T6
    feature:
      title: Bad usage
    scenario:
      title: Full grounds does not block coffee
      kind: Scenario
      steps:
        S1 Given The coffee machine is started
        S2 And I handle everything except the grounds
        S3 When I take ⟨value⟩ coffees
        S4 Then The message ⟨value⟩ should be displayed
        S5 And coffee should be served
    
    ### T7
    feature:
      title: Bad usage
    scenario:
      title: Full grounds does not block coffee
      kind: Scenario
      steps:
        S1 Given The coffee machine is started
        S2 And I handle everything except the grounds
        S3 When I take "50" coffees
        S4 Then The message "empty grounds" should be displayed
        S5 And coffee should be served
    
    ### T8
    feature:
      title: BDD implementation using cucumber
    scenario:
      title: Scenario 1
      kind: Scenario
      steps:
        S1 Given User is navigated to Google Home Page
        S2 When User searched "Selenium" in the search engine
        S3 Then Clicked on the search button
        S4 And user can see search results for Selenium in the web browser
    
    ### T9
    feature:
      title: BDD implementation using cucumber
    scenario:
      title: Scenario 2
      kind: Scenario
      steps:
        S1 Given User is navigated to Google Home Page
        S2 When User searched "Cucumber" in the search engine
        S3 Then Clicked on the search button
        S4 And user can see search results for Cucumber in the web browser
    
    ### T10
    feature:
      title: Can be configured
    scenario:
      title: Display setting
      kind: Scenario
      steps:
        S1 Given The coffee machine is started
        S2 When I switch to settings mode
        S3 Then Displayed message is: ⟨value⟩
    
    ### T11
    feature:
      title: Can be configured
    scenario:
      title: Display setting
      kind: Scenario
      steps:
        S1 Given The coffee machine is started
        S2 When I switch to settings mode
        S3 Then Displayed message is: "..."
    
    ### T12
    feature:
      title: Can be configured
    scenario:
      title: Default setting
      kind: Scenario
      steps:
        S1 Given The coffee machine is started
        S2 When I switch to settings mode
        S3 Then Settings should be: ⟨value⟩
    
    ### T13
    feature:
      title: Can be configured
    scenario:
      title: Default setting
      kind: Scenario
      steps:
        S1 Given The coffee machine is started
        S2 When I switch to settings mode
        S3 Then Settings should be: "..."
    
    ### T14
    feature:
      title: Can Bob transfer 1 assets to Jill
    scenario:
      title: Bob transfers 10 XEM to Jill
      kind: Scenario
      steps:
        S1 Given Jill has an account on the Nem platform
        S2 When Bob transfer 10 XEM to Jill
        S3 Then Jill should have 10 XEM
    
    ### T15
    feature:
      title: Change default language
    scenario:
      title: Change default language
      kind: Scenario
      steps:
        S1 Given I am logged into the system as "jparker"
        S2 When I update my language to "polish"
        S3 Then My default language should be updated to "Polish"
        S4 And I should see the message "Profil zaktualizowany"
    
    ### T16
    feature:
      title: Change default language
    scenario:
      title: Update default language
      kind: Scenario
      steps:
        S1 Given I am logged into the system as "pdavis"
        S2 When I update my language to "Italian"
        S3 Then My default language should be updated to "Italian"
        S4 And I should see the message "Profilo aggiornato"
    
    ### T17
    feature:
      title: Connecting a client
    scenario:
      title: The test server is idle and awaits connections
      kind: Scenario
      steps:
        S1 Given The test server is ready
        S2 Then The server has 0 active connections
    
    ### T18
    feature:
      title: Connecting a client
    scenario:
      title: The client is instantiated and creates a connection
      kind: Scenario
      steps:
        S1 Given The test server is ready
        S2 And the client is initialized
        S3 Then The server has 1 active connections
        S4 And the clients connection state is "AWAITING_CONNECTION"
    
    ### T19
    feature:
      title: Connecting a client
    scenario:
      title: The client is instantiated and creates a connection
      kind: Scenario
      steps:
        S1 Given The test server is ready
        S2 And the client is initialized
        S3 Then The server has ⟨n⟩ active connections
        S4 And the clients connection state is ⟨value⟩
    
    ### T20
    feature:
      title: Creating new contacts
    scenario:
      title: Creating a new customer contact
      kind: Scenario
      steps:
        S1 Given Sally is a support user
        S2 When She creates a new customer contact
        S3 Then The contact should be created
        S4 And the contact details should be displayed
    
    ### T21
    feature:
      title: Creating new contacts
    scenario:
      title: Create a new premium customer account
      kind: Scenario
      steps:
        S1 Given I am on the home page
        S2 When I click on the "Customers" icon
        S3 And I click on "Accounts"
        S4 And I click "New"
        S5 When I enter "Ritchie Rich" in the "Full Name" field
        S6 And I enter "ritchie@is.rich.com" in the "Email" field
        S7 And I enter "10 Rich Street, Cashville" in the Address field
        S8 And I enter "USA" in the Country field
        S9 And I select "Premium" in the customer type dropdown
        S10 And I click on "Create"
        S11 Then the customer should be created
        S12 And the customer details should be displayed
        S13 When the customer logs on
        S14 Then the Premium Welcome Page should be displayed
    
    ### T22
    feature:
      title: Creating new contacts
    scenario:
      title: Create a new premium customer account
      kind: Scenario
      steps:
        S1 Given I am on the home page
        S2 When I click on the ⟨value⟩ icon
        S3 And I click on ⟨value⟩
        S4 And I click ⟨value⟩
        S5 When I enter ⟨value⟩ in the ⟨value⟩ field
        S6 And I enter ⟨value⟩ in the ⟨value⟩ field
        S7 And I enter ⟨value⟩ in the Address field
        S8 And I enter ⟨value⟩ in the Country field
        S9 And I select ⟨value⟩ in the customer type dropdown
        S10 And I click on ⟨value⟩
        S11 Then the customer should be created
        S12 And the customer details should be displayed
        S13 When the customer logs on
        S14 Then the Premium Welcome Page should be displayed
    
    ### T23
    feature:
      title: Dark coffee should be served in promo mugs
    scenario:
      title: Purchase promo coffee
      kind: Scenario
      steps:
        S1 Given A menu order
        S2 When I purchase a 'dark' coffee
        S3 Then I expect to be served in a dark mug
        S4 And I expect a message 'coffees are not sold on Tuesdays'
    
    ### T24
    feature:
      title: Go to home page Display the title
    scenario:
      title: Home page
      kind: Scenario
      steps:
        S1 Given I am on the home page
        S2 When I do nothing
        S3 Then I should see the title
    
    ### T25
    feature:
      title: Guest book
    scenario:
      title: With valid credentials
      kind: Scenario
      steps:
        S1 Given I am on the "guests/create"
        S2 And I fill in "name" with "John Doe"
        S3 And I press "submit"
        S4 Then I should see "Guest book"
        S5 And I should see "John Doe"
    
    ### T26
    feature:
      title: Harvest a block (As Alice, I want to harvest a block, so that I obtain the resulting fees )
    scenario:
      title: An account harvest a block
      kind: Scenario
      steps:
        S1 Given Alice has ⟨n⟩ ⟨value⟩ in her account
        S2 And is running a node
        S3 When She harvests a block
        S4 Then She should get the resulting fees
    
    ### T27
    feature:
      title: Harvest a block (As Alice, I want to harvest a block, so that I obtain the resulting fees )
    scenario:
      title: An account harvest a block
      kind: Scenario
      steps:
        S1 Given Alice has 10000 "cat.harvest" in her account
        S2 And is running a node
        S3 When She harvests a block
        S4 Then She should get the resulting fees
    
    ### T28
    feature:
      title: Harvest a block (As Alice, I want to harvest a block, so that I obtain the resulting fees )
    scenario:
      title: An remote account harvests a block
      kind: Scenario
      steps:
        S1 Given Alice has ⟨n⟩ ⟨value⟩ in her account
        S2 And Alice delegated her account importance to ⟨value⟩
        S3 And ⟨value⟩ is running a node
        S4 When ⟨value⟩ harvests a block using ⟨value⟩ remote account
        S5 Then She should get the resulting fees
    
    ### T29
    feature:
      title: Harvest a block (As Alice, I want to harvest a block, so that I obtain the resulting fees )
    scenario:
      title: An remote account harvests a block
      kind: Scenario
      steps:
        S1 Given Alice has 10000 "cat.harvest" in her account
        S2 And Alice delegated her account importance to "Bob"
        S3 And "Bob" is running a node
        S4 When "Bob" harvests a block using "Alice" remote account
        S5 Then She should get the resulting fees
    
    ### T30
    feature:
      title: Harvest a block (As Alice, I want to harvest a block, so that I obtain the resulting fees )
    scenario:
      title: An account tries to harvest a block without having enough harvesting asset
      kind: Scenario
      steps:
        S1 Given Alice has 9999 "cat.harvest" in her account
        S2 When She tries to harvest a block
        S3 Then She should receive the error "Failure_Core_Block_Harvester_Ineligible"
    
    ### T31
    feature:
      title: Inventory counts
    scenario:
      title: Coffee should reduce inventory count when purchased
      kind: Scenario
      steps:
        S1 Given An inventory list of <number> coffees
        S2 When I purchase a coffee
        S3 And I receive it
        S4 Then I expect the inventory count equal to <count>
    
    ### T32
    feature:
      title: Missing feature description
    scenario:
      title: Missing description
      kind: Scenario
      steps:
        S1 Given A file name "lint.feature" with: spec
        S2 When I run 'ruby lint.rb'
        S3 Then It should fail with exactly: "A message"
    
    ### T33
    feature:
      title: Missing feature description
    scenario:
      title: Missing description
      kind: Scenario
      steps:
        S1 Given A file name ⟨value⟩ with: spec
        S2 When I run ⟨value⟩
        S3 Then It should fail with exactly: ⟨value⟩
    
    ### T34
    feature:
      title: Multiple site support(Only blog owner can post to a blog, except administrators who can post to all blogs )
    scenario:
      title: Dr. Bill posts to his own blog
      kind: Scenario
      steps:
        S1 Given I am logged in as Dr. Bill
        S2 When I try to post to ⟨value⟩
        S3 Then I should see ⟨value⟩
    
    ### T35
    feature:
      title: Multiple site support(Only blog owner can post to a blog, except administrators who can post to all blogs )
    scenario:
      title: Greg posts to a client's blog
      kind: Scenario
      steps:
        S1 Given I am logged in as Greg
        S2 When I try to post to "Expensive Therapy"
        S3 Then I should see "Your article was published"
    
    ### T36
    feature:
      title: Overdue tasks(Let users know when tasks are overdue, even when using other features of the app)
    scenario:
      title: First use of the day
      kind: Scenario
      steps:
        S1 Given I last used the app yesterday
        S2 When I use the app
        S3 Then I am notified about overdue tasks
    
    ### T37
    feature:
      title: Overdue tasks(Let users know when tasks are overdue, even when using other features of the app)
    ✓ • 0ms

## Activity

    $ sed -n '164,211p' /app/.qabage-work/packets/review.md
    ### multi_purpose_events
    r82 | T2 | the scenario | undecided | leans multi_purpose (p=0.5567, samples [0.56, 0.54, 0.57])
    r83 | T7 | the scenario | undecided | leans single_purpose (p=0.4533, samples [0.42, 0.51, 0.43])
    
    ### separate_result
    r84 | T3 | step S5 | undecided | leans separate_result (p=0.6267, samples [0.64, 0.61, 0.63])
    r85 | T5 | step S5 | undecided | leans separate_result (p=0.5667, samples [0.57, 0.52, 0.61])
    r86 | T15 | step S3 | undecided | leans same_result (p=0.4633, samples [0.45, 0.47, 0.47])
    r87 | T16 | step S3 | undecided | leans separate_result (p=0.59, samples [0.58, 0.62, 0.57])
    r88 | T18 | step S3 | undecided | leans separate_result (p=0.6167, samples [0.63, 0.57, 0.65])
    r89 | T25 | step S4 | undecided | leans separate_result (p=0.6067, samples [0.6, 0.6, 0.62])
    r90 | T25 | step S5 | undecided | leans separate_result (p=0.5767, samples [0.59, 0.57, 0.57])
    r91 | T53 | step S3 | undecided | leans separate_result (p=0.58, samples [0.56, 0.59, 0.59])
    r92 | T53 | step S4 | undecided | leans separate_result (p=0.5467, samples [0.54, 0.52, 0.58])
    r93 | T55 | step S3 | undecided | leans separate_result (p=0.6, samples [0.6, 0.61, 0.59])
    r94 | T55 | step S4 | undecided | leans same_result (p=0.4967, samples [0.5, 0.51, 0.48])
    
    ### ungrounded_reference
    r95 | T7 | 'The coffee machine' in step S1 | undecided | leans domain_knowledge (p=0.3833, samples [0.38, 0.39, 0.38])
    r96 | T8 | 'the search engine' in step S2 | undecided | leans domain_knowledge (p=0.4367, samples [0.44, 0.45, 0.42])
    r97 | T9 | 'the search engine' in step S2 | undecided | leans domain_knowledge (p=0.4667, samples [0.47, 0.49, 0.44])
    r98 | T11/S1, T13/S1 | 'The coffee machine' in step | undecided | leans domain_knowledge (p=0.43, samples [0.43, 0.44, 0.42])
    r99 | T14 | 'the Nem platform' in step S1 | undecided | leans domain_knowledge (p=0.3967, samples [0.4, 0.39, 0.4])
    r100 | T21 | 'the customer type' in step S9 | undecided | leans domain_knowledge (p=0.4233, samples [0.41, 0.43, 0.43])
    r101 | T44 | 'the coffee machine' in step S1 | undecided | leans domain_knowledge (p=0.4433, samples [0.43, 0.46, 0.44])
    r102 | T45 | 'the machine' in step S1 | undecided | leans domain_knowledge (p=0.39, samples [0.4, 0.38, 0.39])
    r103 | T45 | 'the coffee button' in step S3 | undecided | leans ungrounded (p=0.5033, samples [0.52, 0.49, 0.5])
    r104 | T46 | 'the coffee button' in step S3 | undecided | leans domain_knowledge (p=0.47, samples [0.46, 0.49, 0.46])
    r105 | T47 | 'The coffee machine' in step S1 | undecided | leans domain_knowledge (p=0.4633, samples [0.47, 0.46, 0.46])
    r106 | T49 | 'The date' in step S2 | undecided | leans ungrounded (p=0.6133, samples [0.6, 0.62, 0.62])
    r107 | T50 | 'The date' in step S2 | undecided | leans domain_knowledge (p=0.39, samples [0.38, 0.38, 0.41])
    r108 | T51 | 'the date' in step S4 | undecided | leans domain_knowledge (p=0.4033, samples [0.41, 0.4, 0.4])
    r109 | T62 | 'the sign up page' in step S1 | undecided | leans domain_knowledge (p=0.4, samples [0.39, 0.42, 0.39])
    r110 | T62 | 'the firstname field' in step S2 | undecided | leans domain_knowledge (p=0.4367, samples [0.43, 0.45, 0.43])
    r111 | T62 | 'the sign up button' in step S10 | undecided | leans domain_knowledge (p=0.3933, samples [0.39, 0.4, 0.39])
    
    ### purpose_unidentifiable
    r112 | T7 | the scenario | undecided | leans purpose_clear (p=0.4533, samples [0.45, 0.44, 0.47])
    r113 | T9 | the scenario | undecided | leans purpose_clear (p=0.39, samples [0.33, 0.41, 0.43])
    r114 | T18 | the scenario | undecided | leans purpose_unclear (p=0.5, samples [0.52, 0.49, 0.49])
    r115 | T23 | the scenario | undecided | leans purpose_clear (p=0.4733, samples [0.45, 0.45, 0.52])
    r116 | T35 | the scenario | undecided | leans purpose_unclear (p=0.51, samples [0.52, 0.53, 0.48])
    r117 | T40 | the scenario | undecided | leans purpose_unclear (p=0.5467, samples [0.55, 0.53, 0.56])
    r118 | T42 | the scenario | undecided | leans purpose_unclear (p=0.5233, samples [0.47, 0.47, 0.63])
    r119 | T56 | the scenario | undecided | leans purpose_unclear (p=0.5133, samples [0.53, 0.52, 0.49])
    r120 | T57 | the scenario | undecided | leans purpose_clear (p=0.47, samples [0.45, 0.52, 0.44])
    
    ### jargon
    ✓ • 0ms

## Assistant

The review is progressing. Several undecided items describe checkable business actions, such as “create new address book” and “take a coffee.” Others expose missing starting information, such as Jill’s balance before a transfer, or missing request details in the API scenarios.

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python - <<'PY'
        import json
        from pathlib import Path
        rows = {
        1: ('declarative', '"create new address book" states the user goal without prescribing interface operations.'),
        2: ('declarative', '"withdraws" states a banking action without explaining how to operate the ATM.'),
        3: ('declarative', '"The coffee machine is started" states a precondition without explaining startup operations.'),
        4: ('declarative', '"take" coffees names the desired service rather than a sequence of interface operations.'),
        5: ('declarative', '"The coffee machine is started" describes its existing state without implementation instructions.'),
        6: ('declarative', '"the customer logs on" names authentication without prescribing fields or buttons.'),
        7: ('declarative', '"harvests a block" using a remote account describes the blockchain operation and its actor.'),
        8: ('imperative', '"I run" a command specifies an implementation operation rather than the linting requirement.'),
        9: ('declarative', '"try to post" names the publishing goal without interface instructions.'),
        10: ('imperative', '"execute a long task in my database" prescribes an implementation operation before searching.'),
        11: ('declarative', '"I\'m at Google" states a location without describing how the user navigated there.'),
        12: ('declarative', '"The coffee machine is started" supplies its state without startup instructions.'),
        13: ('declarative', '"shutdown the coffee machine" specifies the operating goal without describing controls.'),
        14: ('declarative', '"start the coffee machine using language" specifies the operating configuration without interface instructions.'),
        15: ('declarative', '"I take a coffee" states the service requested without describing button operations.'),
        16: ('declarative', '"A menu order" names a domain object without prescribing implementation operations.'),
        17: ('declarative', '"Gavel validates the HTTP message" describes system behavior without explaining its implementation.'),
        18: ('imperative', '"set update request body" specifies how to construct an API request.'),
        19: ('declarative', '"The User is on the sign-up page" states location without prescribing navigation.'),
        20: ('no_unstated_state', '"create new address book" establishes the new object whose initial emptiness is asserted.'),
        21: ('no_unstated_state', '"Displayed message" after switching modes asserts an output without depending on an initial count or balance.'),
        22: ('unstated_state', '"Default setting" assumes an initial configuration that starting the machine and switching modes do not establish.'),
        23: ('unstated_state', '"Jill should have 10 XEM" after receiving ten requires an unstated initial zero balance.'),
        24: ('unstated_state', '"The test server is ready" does not establish the zero active connections asserted afterward.'),
        25: ('no_unstated_state', '"the client is initialized" supplies the trigger for the asserted client connection state.'),
        26: ('unstated_state', '"coffees are not sold on Tuesdays" depends on the current day, which no preceding step establishes.'),
        27: ('no_unstated_state', '"I press" submit supplies the event leading to the displayed guest-book result.'),
        28: ('no_unstated_state', '"fill in" the name before submitting supplies the name expected in the output.'),
        29: ('no_unstated_state', '"harvests a block" supplies the event producing the resulting fees without requiring an initial balance.'),
        30: ('no_unstated_state', '"Alice has 9999" supplies the holding relevant to the ineligible-harvester error.'),
        31: ('unstated_state', '"Greg" is logged in, but his administrator status needed to publish on a client\'s blog is unstated.'),
        32: ('no_unstated_state', '"last used the app earlier today" supplies the prior-use state relevant to suppressing notification.'),
        33: ('no_unstated_state', '"The date is Tuesday" explicitly supplies the condition for the no-sales message.'),
        34: ('no_unstated_state', '"The date is Tuesday" and zero inventory supply the conditions for placing the inventory order.'),
        35: ('no_unstated_state', '"coffees ordered to be 5" specifies the new order quantity rather than a cumulative starting amount.'),
        36: ('unstated_state', '"price * .5" requires a starting coffee price that the menu-order precondition never supplies.'),
        37: ('no_unstated_state', '"receive valid response" asserts the request outcome without requiring a particular prior numeric state.'),
        38: ('unstated_state', '"HTTP response code 200" for employee retrieval or deletion assumes an available employee record that is never established.'),
        39: ('no_unstated_state', '"The title should be" asserts the output of signing up without depending on an initial title value.'),
        40: ('no_unstated_state', '"add a comment" supplies the event producing the comment subsequently visible on the blog.'),
        41: ('no_unstated_state', '"add a comment with name and email" supplies the submitted content relevant to the empty comment.'),
        42: ('clear', '"add a new person" specifies the person and supplied contact data, making the action checkable.'),
        43: ('clear', '"take" coffees names a definite action whose quantity is supplied as literal data.'),
        44: ('clear', '"Clicked on the search button" identifies a definite control and action despite its misplaced Then keyword.'),
        45: ('clear', '"search results for Cucumber" identifies the expected results and their search term.'),
        46: ('clear', '"The test server is ready" states a definite operational precondition for the connection tests.'),
        47: ('clear', '"the client is initialized" identifies the client and a definite initialization state.'),
        48: ('clear', '"creates a new customer contact" states a definite domain action without requiring interface details.'),
        49: ('clear', '"The contact should be created" identifies an observable creation result for the requested contact.'),
        50: ('clear', '"customer details" refers to the name, email, address, and country entered earlier.'),
        51: ('clear', '"the customer logs on" specifies a definite authentication action for the customer just created.'),
        52: ('clear', '"served in a dark mug" specifies a checkable container property for the purchased coffee.'),
        53: ('clear', '"I do nothing" specifies the absence of an action while viewing the home page.'),
        54: ('clear', '"I should see" names an expected displayed string supplied as literal data.'),
        55: ('clear', '"I purchase a coffee" identifies a definite domain action and its object.'),
        56: ('clear', '"I receive it" refers unambiguously to the coffee purchased in the preceding step.'),
        57: ('clear', '"I run" specifies command execution, with the command supplied as excluded literal data.'),
        58: ('clear', '"fail with exactly" supplies an exact failure output rather than an ambiguous expectation.'),
        59: ('clear', '"last used the app yesterday" specifies a definite relative date for prior usage.'),
        60: ('clear', '"notified about overdue tasks" states a checkable notification outcome and its subject.'),
        61: ('clear', '"last used the app earlier today" distinguishes same-day usage from yesterday\'s usage.'),
        62: ('clear', '"not notified about overdue tasks" specifies a checkable absence of notification.'),
        63: ('clear', '"I take a coffee" names a definite service request even without interface instructions.'),
        64: ('clear', '"I purchase a coffee" specifies a definite purchase action whose pricing context follows.'),
        65: ('clear', '"inventory count of coffee is > 3" states a definite stock threshold.'),
        66: ('clear', '"Gavel validates the HTTP message" identifies the validation action on the actual message introduced by Given.'),
        67: ('clear', '"actual HTTP message is valid" gives a checkable validation result against the expected status code.'),
        68: ('clear', '"statusCode" is valid refers to its comparison with the expected value in the Background.'),
        69: ('clear', '"actual HTTP message is NOT valid" states the validation result for the mismatching status code.'),
        70: ('clear', '"statusCode" is NOT valid specifies the field failing the expected-status comparison.'),
        71: ('vague', '"set POST employee service API endpoint" leaves the endpoint address unstated.'),
        72: ('vague', '"send a POST HTTP request" leaves the employee creation payload and actual request target unspecified.'),
        73: ('vague', '"set PUT employee service API endpoint" does not identify the endpoint address or employee.'),
        74: ('vague', '"send GET HTTP request" leaves the resource address and requested employee unidentified.'),
        75: ('vague', '"set GET employee service API endpoint" supplies no specific endpoint or employee record.'),
        76: ('vague', '"set DELETE employee service API endpoint" does not identify the endpoint address or employee to delete.'),
        77: ('clear', '"add a comment with name, email and body" specifies the action and the included content fields.'),
        78: ('clear', '"see the comment on the blog" identifies the newly submitted comment as the observable result.'),
        79: ('clear', '"add a comment with email and body" identifies the action and deliberately omits the name.'),
        80: ('clear', '"add a comment with name and email" identifies the action and deliberately omits the body.'),
        81: ('new_action', '"add a new person" performs a separate action after creating the address book.'),
        82: ('multi_purpose', '"create new address book" and "add a new person" exercise distinct creation and contact-addition behaviors.'),
        83: ('single_purpose', '"take" coffees is the sole event testing service despite accumulated grounds.'),
        84: ('separate_result', '"account balance is $55" verifies account debiting independently of the ATM returning cash.'),
        85: ('same_result', '"The ATM displays an error" is the first asserted result in this scenario.'),
        86: ('same_result', '"My default language should be updated" is the first result asserted after updating the language.'),
        87: ('same_result', '"My default language should be updated" introduces the scenario\'s first outcome.'),
        88: ('same_result', '"The server has 1 active connections" is the first outcome asserted for client initialization.'),
        89: ('same_result', '"I should see" the guest-book text is the first result asserted after submission.'),
        90: ('separate_result', '"John Doe" being displayed checks submitted guest content independently of the guest-book heading.'),
        91: ('same_result', '"The actual HTTP message is valid" is the first validation outcome asserted.'),
        92: ('same_result', '"statusCode" being valid adds the field-level detail of the already asserted message validity.'),
        93: ('same_result', '"The actual HTTP message is NOT valid" introduces the first asserted validation outcome.'),
        94: ('same_result', '"statusCode" being invalid identifies the failing property of the already invalid message.'),
        95: ('domain_knowledge', '"The coffee machine" is the ordinary appliance assumed by a coffee-serving feature.'),
        96: ('domain_knowledge', '"the search engine" is the ordinary Google service introduced by the home-page precondition.'),
        97: ('domain_knowledge', '"the search engine" is the Google service identified by the preceding home-page context.'),
        98: ('domain_knowledge', '"The coffee machine" is the ordinary device whose settings these scenarios configure.'),
        99: ('domain_knowledge', '"the Nem platform" names the domain platform on which the stated asset transfer operates.'),
        100: ('domain_knowledge', '"customer type" is an ordinary classification for the premium customer account being created.'),
        101: ('domain_knowledge', '"the coffee machine" is the ordinary appliance whose message language the scenario configures.'),
        102: ('domain_knowledge', '"the machine" identifies the ordinary coffee dispenser used in this coffee-purchase scenario.'),
        103: ('domain_knowledge', '"the coffee button" is an ordinary dispensing control on the coffee machine already introduced.'),
        104: ('domain_knowledge', '"the coffee button" denotes the ordinary purchase control of the machine in the preceding context.'),
        105: ('domain_knowledge', '"The coffee machine" is the ordinary device assumed by the coffee-serving requirement.'),
        106: ('domain_knowledge', '"The date" denotes the current calendar day relevant to the Tuesday closure rule.'),
        107: ('domain_knowledge', '"The date" denotes the ordinary current day used by the Tuesday reordering rule.'),
        108: ('domain_knowledge', '"the date" denotes the current calendar day relevant to Monday pricing.'),
        109: ('domain_knowledge', '"the sign-up page" is an ordinary registration page in an account-creation feature.'),
        110: ('domain_knowledge', '"the firstname field" is an ordinary registration input on the sign-up page already identified.'),
        111: ('domain_knowledge', '"the sign-up button" is the ordinary submission control of the registration page.'),
        112: ('purpose_clear', '"Full grounds does not block coffee" identifies the rule tested by taking coffees and checking continued service.'),
        113: ('purpose_clear', '"searched" Cucumber and seeing its results identifies the search requirement despite misplaced steps.'),
        114: ('purpose_clear', '"client is initialized" followed by connection assertions identifies automatic connection creation as the tested behavior.'),
        115: ('purpose_clear', '"Purchase promo coffee" and "dark mug" identify the promotional serving requirement despite the unrelated Tuesday message.'),
        116: ('purpose_clear', '"Greg posts to a client\'s blog" identifies publishing permission on another owner\'s blog as the requirement.'),
        117: ('purpose_clear', '"Common search" and results after pressing Search identify keyword searching as the validated behavior.'),
        118: ('purpose_clear', '"No messages are displayed when machine is shut down" identifies suppression of messages after shutdown.'),
        119: ('purpose_clear', '"Add employee record" and the POST request identify employee creation as the intended requirement.'),
        120: ('purpose_clear', '"Update employee record" and the update request body identify the intended update behavior despite the inconsistent GET request.'),
        121: ('jargon', '"client is initialized" describes an internal software object lifecycle in technical vocabulary.'),
        122: ('jargon', '"server" and "active connections" use network infrastructure vocabulary rather than ordinary business terms.'),
        123: ('jargon', '"clients connection state" names an internal networking state understood through software implementation knowledge.'),
        124: ('no_jargon', '"running a node" describes an ordinary participant role in this blockchain harvesting domain.'),
        125: ('no_jargon', '"account importance" is a blockchain-domain account property used for delegated harvesting.'),
        126: ('no_jargon', '"running a node" names the domain activity required of the harvesting participant.'),
        127: ('no_jargon', '"harvests a block" and "remote account" name the blockchain domain operation and account role.'),
        128: ('jargon', '"execute a long task in my database" refers to a technical database operation.'),
        129: ('no_jargon', '"The actual" with excluded literal values contains no remaining technical terminology.'),
        130: ('no_jargon', '"is valid" states a generic validity result with its technical identifier excluded as literal data.'),
        131: ('no_jargon', '"The actual" contains only ordinary wording after literal values are excluded.'),
        132: ('no_jargon', '"fields(name, email)" names ordinary form fields rather than code identifiers or internal components.'),
        133: ('state', '"the client is initialized" describes an existing initialized state rather than performing initialization.'),
        134: ('state', '"I am on" a page describes the user\'s current location rather than a navigation action.'),
        135: ('state', '"Alice delegated her account importance" states a completed delegation holding before the harvesting event.'),
        136: ('distinct_concept', '"account" names the banking object whereas "balance" names the amount it holds.'),
        137: ('distinct_concept', '"balance" is a monetary property of the "bank account", rather than another name for that account.'),
        138: ('distinct_concept', '"login" names authentication whereas "login page" names the interface where it occurs.'),
        139: ('distinct_concept', '"login" names authentication whereas "navigation" describes movement to a page.'),
        140: ('distinct_concept', '"account" names the blockchain account whereas "account harvest" names the harvesting event in its title.'),
        141: ('distinct_concept', '"contact" denotes contact creation whereas "customer" denotes the separately created customer account.'),
        142: ('distinct_concept', '"customer contact" names a contact associated with a customer rather than the customer account itself.'),
        143: ('distinct_concept', '"customer contact" is a contact record whereas "premium customer account" is a classified customer account.'),
        144: ('distinct_concept', '"app" names the application whereas "use" names an activity involving it.'),
        145: ('distinct_concept', '"response status code" names a message property whereas "response status code match" names its comparison outcome.')
        }
        assert set(rows) == set(range(1, 146))
        answers = {f'r{i}': {'label': label, 'reason': reason} for i, (label, reason) in rows.items()}
        Path('/app/.qabage-work/answers/review.json').write_text(json.dumps(answers, ensure_ascii=False, indent=2))
        print(f'Wrote {len(answers)} review answers.')
        PY
    Wrote 145 review answers.
    ✓ • 0ms

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py validate --work /app/.qabage-work
    OK
    ✓ • 0ms

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py finalize --work /app/.qabage-work --out-json /app/qabage.json --out-xlsx /app/qabage.xlsx
    Wrote /app/qabage.json and /app/qabage.xlsx.
    
    Pooled results (satisfied / assessed; ⚠ = verdicts that depend on an LLM decision):
      Integrity                                              92.0%  (46/50)
      Essentiality                                           76.0%  (38/50)  ⚠ 3
      Singularity                                            76.0%  (38/50)  ⚠ 4
      Uniqueness                                             88.9%  (32/36)
      Completeness                                           54.0%  (27/50)  ⚠ 23
      Clarity                                                46.0%  (23/50)  ⚠ 10
      Focus                                                  52.0%  (26/50)  ⚠ 12
      Ubiquity                                               98.0%  (49/50)
      Integrity (semantic, Jev roles)                        84.0%  (42/50)  ⚠ 8
      Essentiality (a) extra material                       100.0%  (50/50)
      Essentiality (b) single event: When                    16.7%  (2/12)  ⚠ 1
      Essentiality (b) no actions in Given                   77.8%  (7/9)  ⚠ 2
      Singularity: separate results in Then                  78.0%  (39/50)  ⚠ 3
      Uniqueness (title)                                     88.9%  (32/36)
      Uniqueness across files (suite)                        90.9%  (20/22)
      Completeness (A) references                            75.6%  (31/41)  ⚠ 13
      Completeness (B) starting states                       72.0%  (36/50)  ⚠ 22
      Steps whose role matches their keyword                 93.1%  (189/203)
      Steps not vague                                        78.8%  (160/203)
      Steps without jargon                                   89.2%  (181/203)
      Steps declarative (not imperative)                     70.0%  (142/203)
      Scenarios with no QABAGE defect                        14.0%  (7/50)
    Rule decisions: 176; Jev undecided items: 161; decided by the LLM: 153 (flagged ⚠ for optional human review).
    ✓ • 223ms

## Activity

    $ rm /tmp/qabage-suite-map.json; ls -lh /app/qabage.json /app/qabage.xlsx
    -rw-r--r-- 1 claudeuser claudeuser 1.7M Oct  6 10:26 /app/qabage.json
    -rw-r--r-- 1 claudeuser claudeuser 223K Oct  6 10:26 /app/qabage.xlsx
    ✓ • 0ms

## Assistant

Completed: 29 files, 50 scenarios, 18 suites; literal values excluded. Reports: [Excel](/app/qabage.xlsx) · [JSON](/app/qabage.json).

| Attribute | Satisfied / assessed |
|---|---:|
| Integrity | 46/50 (92.0%) |
| Essentiality | 38/50 (76.0%) |
| Singularity | 38/50 (76.0%) |
| Uniqueness | 32/36 (88.9%) |
| Completeness | 27/50 (54.0%) |
| Clarity | 23/50 (46.0%) |
| Focus | 26/50 (52.0%) |
| Ubiquity | 49/50 (98.0%) |

7/50 scenarios had no QABAGE defect. **52 attribute verdicts carry ⚠**, based on 153 reviewed decisions. Validation passed; no Jev calls failed.

/status

  >_ OpenAI Codex (v0.160.1)

  Visit https://chatgpt.com/codex/settings/usage for up-to-date
  information on rate limits and credits

  Server:              Local background server

  Model:               GPT-6.1-Sol (reasoning high)
  Model provider:      openai
  Directory:           /app
  Permissions:         Full Access
  Agents.md:           <none>
  Account:             Plus
  Thread name:         Assess QABAGE feature quality
  Collaboration mode:  Default
  Session:             01a110b9-d9b6-7573-a1de-6ce5c958ee55

  Context window:      84% left (52.3K used / 258K)
  5h limit:            [███████████████████░] 94% left (resets 2:26 PM)
  Weekly limit:        [████████████████████] 99% left
                       (resets 9:26 AM on 13 Oct)