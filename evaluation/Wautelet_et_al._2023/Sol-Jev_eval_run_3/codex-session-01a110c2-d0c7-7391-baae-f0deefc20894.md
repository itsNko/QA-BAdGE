# Codex conversation

## User

$qabage-gherkin-jev  The environment is already set up and verified at ~/.gherkin-quality-metrics. Do not run env.py setup. Use ~/.gherkin-quality-metrics/.venv/bin/python to run scripts. Assess the QABAGE quality of @features/ , the suite division of the .feature files is described in @features/suites.md.

## Assistant

I’m using the qabage-gherkin-jev skill. I’ll read the suite mapping in `features/suites.md` and use the verified environment without running setup.

## Activity

    $ pwd && rg --files -g 'AGENTS.md' -g '*.feature' -g 'suites.md' -g 'SKILL.md' /app /home/claudeuser/.codex/skills/qabage-gherkin-jev /home/claudeuser/.gherkin-quality-metrics
    /app
    /home/claudeuser/.codex/skills/qabage-gherkin-jev/SKILL.md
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
    /app/features/dark_coffee_should_be_served_in_promo_mugs.feature
    /app/features/can_be_configured.feature
    /app/features/user_is_able_to_create_an_account.feature
    /app/features/atm.feature
    /app/features/bad_usage.feature
    /app/features/serve_another_coffee.feature
    /app/features/serve_coffee_machine.feature
    /app/features/multiple_site_support.feature
    /app/features/inventory_counts.feature
    /app/features/change_default_language.feature
    /app/features/search_google_with_a_long_task_before.feature
    /app/features/overdue_tasks.feature
    /app/features/shop_should_be_closed_on_tuesdays.feature
    /app/features/serve_coffee.feature
    /app/features/shop_should_order_more_coffee_on_tuesdays.feature
    ✓ • 0ms

## Activity

    $ cat /home/claudeuser/.codex/skills/qabage-gherkin-jev/SKILL.md; cat /app/features/suites.md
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

The suite mapping is provided in features/suites.md. For wording and terminology checks, should quoted values, <placeholders>, and numbers be excluded or included? The skill requires this choice before preparation.
- Exclude literal values (recommended; treat them as input/output data)
- Include literal values

## Activity

    $ rg --files -g 'AGENTS.md' -g '!node_modules' -g '!\.venv' /app /home/claudeuser/.codex; ls -la /app
    total 4
    drwxr-xr-x  3 claudeuser claudeuser   96 Oct  6 10:16 .
    drwxr-xr-x  1 root       root       4096 Oct  6 10:16 ..
    drwxr-xr-x 33 claudeuser claudeuser 1056 Oct  6 10:16 features
    ✓ • 0ms

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/env.py check --home /home/claudeuser/.gherkin-quality-metrics
    ENV OK — python: /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python  |  run the tool with this python.
    Jev: OPENROUTER_API_KEY is set (route=openrouter). Run `python3 scripts/jev_client.py selftest` once before a real analysis if you haven't already.
    {"env_home": "/home/claudeuser/.gherkin-quality-metrics", "python": "/home/claudeuser/.gherkin-quality-metrics/.venv/bin/python", "python_packages": {"gherkin-official": "42.0.1", "openpyxl": "3.1.5", "spacy": "3.8.7", "click": "8.5.0", "en_core_web_md": "3.8.0"}, "node": "v20.20.2", "node_packages": {"gherkin-lint": "4.2.4"}, "ok": true, "problems": [], "jev": {"route": "openrouter", "key_env_var": "OPENROUTER_API_KEY", "configured": true}}
    ✓ • 0ms

## Activity

    $ rg -n 'suite_map|relative_to|work.mkdir|rmtree|def prepare' /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/*.py
    /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py:60:def assign_suites(files, root, scope, suite_map_path):
    /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py:63:            return str(f.relative_to(root))
    /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py:70:    if suite_map_path:
    /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py:71:        mapping = json.loads(Path(suite_map_path).read_text())
    /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py:113:        shutil.rmtree(work)
    /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py:121:    suite_of = assign_suites(files, root, args.scope, args.suite_map)
    /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py:130:        file = {"fid": f"F{n:02d}", "path": str(path), "rel": str(path.relative_to(root)) if root in path.parents else str(path),
    /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py:285:        shutil.rmtree(work)
    /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py:60:def assign_suites(files, root, scope, suite_map_path):
    /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py:63:            return str(f.relative_to(root))
    /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py:70:    if suite_map_path:
    /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py:71:        mapping = json.loads(Path(suite_map_path).read_text())
    /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py:113:        shutil.rmtree(work)
    /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py:121:    suite_of = assign_suites(files, root, args.scope, args.suite_map)
    /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py:130:        file = {"fid": f"F{n:02d}", "path": str(path), "rel": str(path.relative_to(root)) if root in path.parents else str(path),
    /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py:285:        shutil.rmtree(work)
    ✓ • 0ms

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python - <<'PY'
        from pathlib import Path
        import json
        root=Path('/app/features')
        suites={}
        current=None
        for line in (root/'suites.md').read_text().splitlines():
            if line.startswith('# Suite '):
                current=line[len('# Suite '):].rstrip(':')
                suites[current]=[]
            elif line.startswith('- '):
                suites[current].append(line[2:].strip())
        listed=[f for files in suites.values() for f in files]
        actual={p.name for p in root.rglob('*.feature')}
        assert len(listed)==len(set(listed)), 'Repeated suite assignments'
        assert set(listed)==actual, (actual-set(listed), set(listed)-actual)
        Path('/app/.qabage-suite-map.json').write_text(json.dumps(suites,indent=2)+'\n')
        print(f'Suite mapping verified: {len(suites)} suites, {len(listed)} feature files.')
        PY
    Suite mapping verified: 18 suites, 29 feature files.
    ✓ • 0ms

## Assistant

The mapping covers all 29 feature files across 18 suites, and the environment check confirms the required packages and a configured Jev key. Preparation is waiting on your literal-value choice, which the skill requires.

## Assistant

The suite mapping is verified: **29 feature files in 18 suites**.

Should quoted values, `<placeholders>`, and numbers be **excluded** from wording and terminology checks (recommended), or **included**?

The [skill instructions](/home/claudeuser/.codex/skills/qabage-gherkin-jev/SKILL.md) say “Do not decide these yourself,” so this choice is required before preparation.

## User

excluded

## Assistant

I’ll exclude literal values and run the assessment using the 18 suites in `features/suites.md`.

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py prepare /app/features --scope suites --suite-map /app/.qabage-suite-map.json --literals exclude --work /app/.qabage-work
    Prepared 29 file(s), 50 scenario(s), 18 suite(s) (suites), literals exclude, en_core_web_md 3.8.0 [0.9s].
    Rule decisions: 176. Planned Jev: 218 call(s), 1879 question(s), ~473,355 input tokens per sample; x3 samples ~$0.0596.
    Next: run `jev`.
    ✓ • 1.00s

## Assistant

Preparation found 50 scenarios. Jev is now evaluating the bounded questions with the default three samples; the estimated cost is about $0.06. I’ll review only the items it leaves undecided or cannot answer.

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py jev --work /app/.qabage-work
    Next: answer the review yourself (one read, one write), then `validate` and `finalize`.
      packets/review.md (151 review item(s) covering 157, 57 kB)  ->  answers/review.json
    Jev: 654 call(s) (3 samples each), 0 failed, 1,486,932 input tokens ($0.0625), 29.81s wall time, models ['typesafe/jev-1.13-20260917'].
    1879 item(s) decided by Jev: 185 violated, 1529 correct, 165 undecided; 0 unanswered (failed calls); 157 go to the LLM.
    ✓ • 29.86s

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
    r1 | T1 | step S2 | undecided | leans declarative (p=0.44, samples [0.43, 0.44, 0.45])
    r2 | T4 | step S4 | undecided | leans declarative (p=0.42, samples [0.41, 0.43, 0.42])
    r3 | T6 | step S1 | undecided | leans imperative (p=0.52, samples [0.47, 0.56, 0.53])
    r4 | T6 | step S3 | undecided | leans declarative (p=0.3933, samples [0.42, 0.37, 0.39])
    r5 | T10/S1, T12/S1 | step | undecided | leans imperative (p=0.59, samples [0.6, 0.6, 0.57])
    r6 | T22 | step S13 | undecided | leans declarative (p=0.3933, samples [0.38, 0.39, 0.41])
    r7 | T28 | step S4 | undecided | leans declarative (p=0.3633, samples [0.41, 0.33, 0.35])
    r8 | T34 | step S2 | undecided | leans imperative (p=0.61, samples [0.63, 0.59, 0.61])
    r9 | T35 | step S2 | undecided | leans declarative (p=0.3667, samples [0.39, 0.35, 0.36])
    r10 | T36 | step S2 | undecided | leans declarative (p=0.35, samples [0.35, 0.36, 0.34])
    r11 | T40 | step S1 | undecided | leans imperative (p=0.5633, samples [0.57, 0.56, 0.56])
    r12 | T41 | step S1 | undecided | leans declarative (p=0.4733, samples [0.49, 0.46, 0.47])
    r13 | T43 | step S1 | undecided | leans declarative (p=0.3567, samples [0.38, 0.35, 0.34])
    r14 | T43 | step S2 | undecided | leans declarative (p=0.4267, samples [0.42, 0.41, 0.45])
    r15 | T45 | step S1 | undecided | leans imperative (p=0.5767, samples [0.59, 0.58, 0.56])
    r16 | T49 | step S2 | undecided | leans imperative (p=0.52, samples [0.51, 0.53, 0.52])
    r17 | T52 | step S1 | undecided | leans declarative (p=0.36, samples [0.39, 0.36, 0.33])
    r18 | T54/S2, T56/S2 | step | undecided | leans imperative (p=0.6033, samples [0.58, 0.62, 0.61])
    r19 | T60 | step S2 | undecided | leans imperative (p=0.63, samples [0.61, 0.64, 0.64])
    r20 | T63 | step S1 | undecided | leans imperative (p=0.5333, samples [0.56, 0.49, 0.55])
    
    ### unstated_starting_state
    r21 | T1 | step S3 | undecided | leans no_unstated_state (p=0.3667, samples [0.37, 0.37, 0.36])
    r22 | T11 | step S3 | undecided | leans no_unstated_state (p=0.4367, samples [0.44, 0.41, 0.46])
    r23 | T13 | step S3 | undecided | leans unstated_state (p=0.5633, samples [0.53, 0.61, 0.55])
    r24 | T14 | step S3 | undecided | leans unstated_state (p=0.5233, samples [0.51, 0.45, 0.61])
    r25 | T17 | step S2 | undecided | leans no_unstated_state (p=0.4133, samples [0.43, 0.41, 0.4])
    r26 | T18 | step S4 | undecided | leans no_unstated_state (p=0.49, samples [0.49, 0.49, 0.49])
    r27 | T23 | step S4 | undecided | leans no_unstated_state (p=0.4267, samples [0.44, 0.47, 0.37])
    r28 | T25 | step S4 | undecided | leans no_unstated_state (p=0.3867, samples [0.38, 0.37, 0.41])
    r29 | T25 | step S5 | undecided | leans no_unstated_state (p=0.3567, samples [0.36, 0.32, 0.39])
    r30 | T27/S4, T29/S5 | step | undecided | leans no_unstated_state (p=0.41, samples [0.43, 0.38, 0.42])
    r31 | T31 | step S3 | undecided | leans no_unstated_state (p=0.4767, samples [0.42, 0.54, 0.47])
    r32 | T33 | step S3 | undecided | leans no_unstated_state (p=0.3533, samples [0.38, 0.34, 0.34])
    r33 | T37 | step S3 | undecided | leans no_unstated_state (p=0.47, samples [0.53, 0.41, 0.47])
    r34 | T39 | step S3 | undecided | leans no_unstated_state (p=0.4833, samples [0.44, 0.46, 0.55])
    r35 | T50 | step S4 | undecided | leans no_unstated_state (p=0.3833, samples [0.36, 0.37, 0.42])
    r36 | T51 | step S5 | undecided | leans no_unstated_state (p=0.3633, samples [0.37, 0.37, 0.35])
    r37 | T53 | step S5 | undecided | leans no_unstated_state (p=0.4533, samples [0.46, 0.46, 0.44])
    r38 | T59/S4, T62/S3 | step | undecided | leans no_unstated_state (p=0.4733, samples [0.48, 0.49, 0.45])
    r39 | T64 | step S11 | undecided | leans unstated_state (p=0.5067, samples [0.5, 0.51, 0.51])
    r40 | T65 | step S3 | undecided | leans unstated_state (p=0.5167, samples [0.52, 0.52, 0.51])
    r41 | T68 | step S3 | undecided | leans no_unstated_state (p=0.3933, samples [0.42, 0.38, 0.38])
    
    ### vague
    r42 | T2 | step S2 | undecided | leans clear (p=0.36, samples [0.33, 0.32, 0.43])
    r43 | T7 | step S3 | undecided | leans vague (p=0.5233, samples [0.52, 0.51, 0.54])
    r44 | T8/S3, T9/S3 | step | undecided | leans clear (p=0.4, samples [0.38, 0.4, 0.42])
    r45 | T9 | step S4 | undecided | leans clear (p=0.3667, samples [0.36, 0.39, 0.35])
    r46 | T17 | step S1 | undecided | leans clear (p=0.44, samples [0.44, 0.43, 0.45])
    r47 | T18 | step S2 | undecided | leans clear (p=0.48, samples [0.48, 0.5, 0.46])
    r48 | T20 | step S2 | undecided | leans clear (p=0.45, samples [0.45, 0.39, 0.51])
    r49 | T20 | step S3 | undecided | leans clear (p=0.4167, samples [0.44, 0.38, 0.43])
    r50 | T21 | step S12 | undecided | leans clear (p=0.4467, samples [0.45, 0.43, 0.46])
    r51 | T21 | step S13 | undecided | leans vague (p=0.5733, samples [0.56, 0.57, 0.59])
    r52 | T23 | step S3 | undecided | leans clear (p=0.37, samples [0.33, 0.4, 0.38])
    r53 | T24 | step S2 | undecided | leans clear (p=0.3633, samples [0.35, 0.34, 0.4])
    r54 | T25 | step S4 | undecided | leans clear (p=0.38, samples [0.36, 0.39, 0.39])
    r55 | T32 | step S2 | undecided | leans clear (p=0.42, samples [0.43, 0.4, 0.43])
    r56 | T32 | step S3 | undecided | leans clear (p=0.4167, samples [0.42, 0.45, 0.38])
    r57 | T33 | step S2 | undecided | leans clear (p=0.38, samples [0.4, 0.34, 0.4])
    r58 | T33 | step S3 | undecided | leans clear (p=0.46, samples [0.46, 0.46, 0.46])
    r59 | T38 | step S1 | undecided | leans clear (p=0.3533, samples [0.36, 0.34, 0.36])
    r60 | T38 | step S3 | undecided | leans vague (p=0.6367, samples [0.62, 0.66, 0.63])
    r61 | T39 | step S1 | undecided | leans clear (p=0.38, samples [0.33, 0.4, 0.41])
    r62 | T39 | step S3 | undecided | leans clear (p=0.4767, samples [0.49, 0.47, 0.47])
    r63 | T42 | step S4 | undecided | leans vague (p=0.6433, samples [0.64, 0.63, 0.66])
    r64 | T49 | step S2 | undecided | leans vague (p=0.5133, samples [0.51, 0.52, 0.51])
    r65 | T53 | step S2 | undecided | leans vague (p=0.5533, samples [0.55, 0.57, 0.54])
    r66 | T53 | step S3 | undecided | leans clear (p=0.4833, samples [0.51, 0.46, 0.48])
    r67 | T55 | step S2 | undecided | leans vague (p=0.55, samples [0.54, 0.59, 0.52])
    r68 | T55 | step S3 | undecided | leans vague (p=0.5, samples [0.52, 0.53, 0.45])
    r69 | T55 | step S4 | undecided | leans vague (p=0.5233, samples [0.54, 0.54, 0.49])
    r70 | T57 | step S2 | undecided | leans clear (p=0.49, samples [0.52, 0.44, 0.51])
    r71 | T57 | step S3 | undecided | leans clear (p=0.4333, samples [0.45, 0.43, 0.42])
    r72 | T57 | step S4 | undecided | leans clear (p=0.43, samples [0.41, 0.46, 0.42])
    r73 | T58 | step S1 | undecided | leans vague (p=0.61, samples [0.62, 0.62, 0.59])
    r74 | T58 | step S3 | undecided | leans vague (p=0.5633, samples [0.56, 0.55, 0.58])
    r75 | T59 | step S1 | undecided | leans vague (p=0.6167, samples [0.61, 0.64, 0.6])
    r76 | T59 | step S3 | undecided | leans vague (p=0.5933, samples [0.6, 0.56, 0.62])
    r77 | T61 | step S1 | undecided | leans vague (p=0.6267, samples [0.64, 0.63, 0.61])
    r78 | T62 | step S1 | undecided | leans vague (p=0.5, samples [0.53, 0.5, 0.47])
    r79 | T65 | step S2 | undecided | leans clear (p=0.4933, samples [0.55, 0.47, 0.46])
    r80 | T65 | step S3 | undecided | leans clear (p=0.45, samples [0.45, 0.42, 0.48])
    r81 | T66 | step S2 | undecided | leans vague (p=0.5767, samples [0.59, 0.57, 0.57])
    r82 | T68 | step S2 | undecided | leans clear (p=0.4867, samples [0.51, 0.48, 0.47])
    
    ### new_action
    r83 | T2 | step S3 | undecided | leans continuation (p=0.4367, samples [0.43, 0.44, 0.44])
    
    ### multi_purpose_events
    r84 | T2 | the scenario | undecided | leans multi_purpose (p=0.54, samples [0.55, 0.54, 0.53])
    r85 | T7 | the scenario | undecided | leans single_purpose (p=0.4533, samples [0.45, 0.47, 0.44])
    
    ### separate_result
    r86 | T3 | step S4 | undecided | leans separate_result (p=0.6133, samples [0.62, 0.61, 0.61])
    r87 | T3 | step S5 | undecided | leans separate_result (p=0.6367, samples [0.65, 0.62, 0.64])
    r88 | T5 | step S5 | undecided | leans separate_result (p=0.5733, samples [0.54, 0.61, 0.57])
    r89 | T15 | step S3 | undecided | leans separate_result (p=0.5033, samples [0.45, 0.53, 0.53])
    r90 | T16 | step S3 | undecided | leans separate_result (p=0.6333, samples [0.63, 0.6, 0.67])
    r91 | T18 | step S3 | undecided | leans separate_result (p=0.6067, samples [0.58, 0.59, 0.65])
    r92 | T25 | step S4 | undecided | leans separate_result (p=0.5933, samples [0.61, 0.59, 0.58])
    r93 | T25 | step S5 | undecided | leans separate_result (p=0.5633, samples [0.55, 0.54, 0.6])
    r94 | T55 | step S3 | undecided | leans separate_result (p=0.57, samples [0.57, 0.57, 0.57])
    r95 | T55 | step S4 | undecided | leans same_result (p=0.4867, samples [0.48, 0.48, 0.5])
    r96 | T57 | step S3 | undecided | leans separate_result (p=0.61, samples [0.62, 0.63, 0.58])
    r97 | T57 | step S4 | undecided | leans separate_result (p=0.5133, samples [0.53, 0.51, 0.5])
    
    ### ungrounded_reference
    r98 | T7 | 'The coffee machine' in step S1 | undecided | leans domain_knowledge (p=0.3733, samples [0.38, 0.36, 0.38])
    r99 | T8 | 'the search engine' in step S2 | undecided | leans domain_knowledge (p=0.4367, samples [0.43, 0.44, 0.44])
    r100 | T9 | 'the search engine' in step S2 | undecided | leans domain_knowledge (p=0.45, samples [0.47, 0.43, 0.45])
    r101 | T11/S1, T13/S1 | 'The coffee machine' in step | undecided | leans domain_knowledge (p=0.4133, samples [0.44, 0.4, 0.4])
    r102 | T14 | 'the Nem platform' in step S1 | undecided | leans domain_knowledge (p=0.41, samples [0.4, 0.41, 0.42])
    r103 | T21 | 'the customer type' in step S9 | undecided | leans domain_knowledge (p=0.44, samples [0.44, 0.45, 0.43])
    r104 | T46 | 'the coffee machine' in step S1 | undecided | leans domain_knowledge (p=0.4333, samples [0.43, 0.45, 0.42])
    r105 | T47 | 'the machine' in step S1 | undecided | leans domain_knowledge (p=0.41, samples [0.39, 0.43, 0.41])
    r106 | T47 | 'the coffee button' in step S3 | undecided | leans ungrounded (p=0.51, samples [0.52, 0.51, 0.5])
    r107 | T48 | 'the coffee button' in step S3 | undecided | leans domain_knowledge (p=0.4667, samples [0.47, 0.45, 0.48])
    r108 | T49 | 'The coffee machine' in step S1 | undecided | leans domain_knowledge (p=0.4633, samples [0.46, 0.46, 0.47])
    r109 | T50 | 'The date' in step S2 | undecided | leans ungrounded (p=0.5867, samples [0.59, 0.57, 0.6])
    r110 | T51 | 'The date' in step S2 | undecided | leans domain_knowledge (p=0.38, samples [0.37, 0.4, 0.37])
    r111 | T53 | 'the date' in step S4 | undecided | leans domain_knowledge (p=0.4267, samples [0.4, 0.46, 0.42])
    r112 | T64 | 'the sign up page' in step S1 | undecided | leans domain_knowledge (p=0.4, samples [0.41, 0.41, 0.38])
    r113 | T64 | 'the firstname field' in step S2 | undecided | leans domain_knowledge (p=0.42, samples [0.41, 0.43, 0.42])
    r114 | T64 | 'the sign up button' in step S10 | undecided | leans domain_knowledge (p=0.3733, samples [0.37, 0.37, 0.38])
    
    ### purpose_unidentifiable
    r115 | T7 | the scenario | undecided | leans purpose_clear (p=0.4733, samples [0.49, 0.46, 0.47])
    r116 | T9 | the scenario | undecided | leans purpose_clear (p=0.3667, samples [0.41, 0.36, 0.33])
    r117 | T18 | the scenario | undecided | leans purpose_unclear (p=0.5, samples [0.47, 0.49, 0.54])
    r118 | T23 | the scenario | undecided | leans purpose_clear (p=0.3967, samples [0.38, 0.43, 0.38])
    r119 | T37 | the scenario | undecided | leans purpose_clear (p=0.48, samples [0.5, 0.44, 0.5])
    r120 | T42 | the scenario | undecided | leans purpose_unclear (p=0.5133, samples [0.51, 0.51, 0.52])
    r121 | T44 | the scenario | undecided | leans purpose_clear (p=0.4533, samples [0.39, 0.43, 0.54])
    r122 | T58 | the scenario | undecided | leans purpose_unclear (p=0.5433, samples [0.56, 0.54, 0.53])
    r123 | T59 | the scenario | undecided | leans purpose_unclear (p=0.5033, samples [0.5, 0.49, 0.52])
    
    ### jargon
    r124 | T19 | step S2 | undecided | leans no_jargon (p=0.45, samples [0.43, 0.44, 0.48])
    r125 | T19 | step S3 | undecided | leans no_jargon (p=0.3733, samples [0.38, 0.35, 0.39])
    r126 | T19 | step S4 | undecided | leans no_jargon (p=0.4467, samples [0.45, 0.43, 0.46])
    r127 | T26 | step S2 | undecided | leans jargon (p=0.5533, samples [0.56, 0.54, 0.56])
    r128 | T28 | step S2 | undecided | leans jargon (p=0.58, samples [0.56, 0.57, 0.61])
    r129 | T28 | step S3 | undecided | leans jargon (p=0.57, samples [0.57, 0.56, 0.58])
    r130 | T28 | step S4 | undecided | leans no_jargon (p=0.4367, samples [0.42, 0.44, 0.45])
    r131 | T30 | step S2 | undecided | leans no_jargon (p=0.3633, samples [0.36, 0.4, 0.33])
    r132 | T40 | step S1 | undecided | leans jargon (p=0.59, samples [0.57, 0.61, 0.59])
    r133 | T54 | step S1 | undecided | leans no_jargon (p=0.46, samples [0.42, 0.54, 0.42])
    r134 | T54 | step S4 | undecided | leans no_jargon (p=0.3767, samples [0.37, 0.38, 0.38])
    r135 | T56 | step S1 | undecided | leans no_jargon (p=0.3967, samples [0.41, 0.39, 0.39])
    r136 | T67 | step S3 | undecided | leans jargon (p=0.56, samples [0.58, 0.56, 0.54])
    
    ### given_action
    r137 | T18 | step S2 | undecided | leans action (p=0.56, samples [0.54, 0.62, 0.52])
    r138 | T25 | step S1 | undecided | leans state (p=0.41, samples [0.4, 0.41, 0.42])
    r139 | T29 | step S2 | undecided | leans state (p=0.3667, samples [0.39, 0.39, 0.32])
    r140 | T48 | step S2 | undecided | leans state (p=0.35, samples [0.39, 0.31, 0.35])
    
    ### same_concept
    r141 | T69 | 'account' vs 'balance' | undecided | leans distinct_concept (p=0.4967, samples [0.5, 0.5, 0.49])
    r142 | T70 | 'balance' vs 'bank account' | undecided | leans distinct_concept (p=0.39, samples [0.37, 0.41, 0.39])
    r143 | T71 | 'login' vs 'login page' | undecided | leans distinct_concept (p=0.47, samples [0.48, 0.46, 0.47])
    r144 | T71 | 'login' vs 'navigation' | undecided | leans distinct_concept (p=0.4533, samples [0.46, 0.44, 0.46])
    r145 | T72 | 'account' vs 'account harvest' | undecided | leans distinct_concept (p=0.44, samples [0.48, 0.41, 0.43])
    r146 | T73 | 'contact' vs 'customer' | undecided | leans distinct_concept (p=0.4067, samples [0.43, 0.39, 0.4])
    r147 | T74 | 'customer' vs 'customer contact' | undecided | leans distinct_concept (p=0.4467, samples [0.46, 0.44, 0.44])
    r148 | T75 | 'customer contact' vs 'premium customer account' | undecided | leans distinct_concept (p=0.35, samples [0.35, 0.33, 0.37])
    r149 | T76 | 'cost' vs 'price' | undecided | leans distinct_concept (p=0.35, samples [0.34, 0.36, 0.35])
    r150 | T77 | 'app' vs 'use' | undecided | leans distinct_concept (p=0.4333, samples [0.44, 0.44, 0.42])
    r151 | T78 | 'response status code' vs 'response status code match' | undecided | leans distinct_concept (p=0.4067, samples [0.44, 0.38, 0.4])
    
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
        S1 Given Alice has ⟨n⟩ ⟨value⟩ in her account
        S2 When She tries to harvest a block
        S3 Then She should receive the error ⟨value⟩
    
    ### T31
    feature:
      title: Harvest a block (As Alice, I want to harvest a block, so that I obtain the resulting fees )
    scenario:
      title: An account tries to harvest a block without having enough harvesting asset
      kind: Scenario
      steps:
        S1 Given Alice has 9999 "cat.harvest" in her account
        S2 When She tries to harvest a block
        S3 Then She should receive the error "Failure_Core_Block_Harvester_Ineligible"
    
    ### T32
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
    
    ### T33
    feature:
      title: Missing feature description
    scenario:
      title: Missing description
      kind: Scenario
      steps:
        S1 Given A file name "lint.feature" with: spec
        S2 When I run 'ruby lint.rb'
        S3 Then It should fail with exactly: "A message"
    
    ### T34
    feature:
      title: Missing feature description
    scenario:
      title: Missing description
      kind: Scenario
      steps:
        S1 Given A file name ⟨value⟩ with: spec
        S2 When I run ⟨value⟩
        S3 Then It should fail with exactly: ⟨value⟩
    
    ### T35
    feature:
      title: Multiple site support(Only blog owner can post to a blog, except administrators who can post to all blogs )
    scenario:
      title: Dr. Bill posts to his own blog
      kind: Scenario
      steps:
        S1 Given I am logged in as Dr. Bill
        S2 When I try to post to ⟨value⟩
        S3 Then I should see ⟨value⟩
    
    ### T36
    feature:
      title: Multiple site support(Only blog owner can post to a blog, except administrators who can post to all blogs )
    scenario:
      title: Dr. Bill tries to post somebody else's blog, and fails
      kind: Scenario
      steps:
        S1 Given I am logged in as Dr. Bill
        S2 When I try to post to ⟨value⟩
        S3 Then I should see ⟨value⟩
    
    ### T37
    feature:
      title: Multiple site support(Only blog owner can post to a blog, except administrators who can post to all blogs )
    scenario:
      title: Greg posts to a client's blog
      kind: Scenario
      steps:
        S1 Given I am logged in as Greg
        S2 When I try to post to "Expensive Therapy"
        S3 Then I should see "Your article was published"
    
    ### T38
    feature:
      title: Overdue tasks(Let users know when tasks are overdue, even when using other features of the app)
    scenario:
      title: First use of the day
      kind: Scenario
      steps:
        S1 Given I last used the app yesterday
        S2 When I use the app
        S3 Then I am notified about overdue tasks
    
    ### T39
    feature:
      title: Overdue tasks(Let users know when tasks are overdue, even when using other features of the app)
    scenario:
      title: Already used today
      kind: Scenario
      steps:
        S1 Given I last used the app earlier today
        S2 When I use the app
        S3 Then I am not notified about overdue tasks
    
    ### T40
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
    
    ### T41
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
    
    ### T42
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
    
    ### T43
    feature:
      title: Select internationalisation
    scenario:
      title: No messages are displayed when machine is shut down
      kind: Scenario
      steps:
        S1 Given The coffee machine is started
        S2 When I shutdown the coffee machine
        S3 Then Message ⟨value⟩ should be displayed
    
    ### T44
    feature:
      title: Select internationalisation
    scenario:
      title: No messages are displayed when machine is shut down
      kind: Scenario
      steps:
        S1 Given The coffee machine is started
        S2 When I shutdown the coffee machine
        S3 Then Message "" should be displayed
    
    ### T45
    feature:
      title: Select internationalisation
    scenario:
      title: Messages are based on language
      kind: Scenario
      steps:
        S1 When I start the coffee machine using language ⟨value⟩
        S2 Then Message ⟨value⟩ should be displayed
    
    ### T46
    feature:
      title: Select internationalisation
    scenario:
      title: Messages are based on language
      kind: Scenario
      steps:
        S1 When I start the coffee machine using language "<languages>"
        S2 Then Message "<ready_message>" should be displayed
    
    ### T47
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
    
    ### T48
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
    
    ### T49
    feature:
      title: Serve coffee
    scenario:
      title: Simple use
      kind: Scenario
      steps:
        S1 Given The coffee machine is started
        S2 When I take a coffee
        S3 Then Coffee should be served
    
    ### T50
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
    
    ### T51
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
    
    ### T52
    feature:
      title: Shop should reduce price of leftover coffees on Mondays
    scenario:
      title: Purchase coffee on Mondays reduces cost if count > ⟨n⟩
      kind: Scenario
      steps:
        S1 Given A menu order
        S2 When I purchase a coffee
        S3 And the inventory count of coffee is > ⟨n⟩
        S4 And the date is Monday
        S5 Then I expect the price of the coffee to be price * .⟨n⟩
    
    ### T53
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
    
    ### T54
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
    
    ### T55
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
    
    ### T56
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
    
    ### T57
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
    
    ### T58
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
    
    ### T59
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
    
    ### T60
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
    
    ### T61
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
    
    ### T62
    feature:
      title: Test CRUD methods in sample Employee REST API testing
    scenario:
      title: Delete employee record
      kind: Scenario
      steps:
        S1 Given I set DELETE employee service API endpoint
        S2 When I send DELETE HTTP request
        S3 Then I receive valid HTTP response code 200
    
    ### T63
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
    
    ### T64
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
    
    ### T65
    feature:
      title: Write comments
    scenario:
      title: Leave a comment with all info filled in
      kind: Scenario
      steps:
        S1 Given that I select the post
        S2 When I add a comment with name, email and body
        S3 Then I will see the comment on the blog
    
    ### T66
    feature:
      title: Write comments
    scenario:
      title: Leave a comment with name field not filled in
      kind: Scenario
      steps:
        S1 Given that I select the post
        S2 When I add a comment with email and body
        S3 Then I will see the message "ERROR:please fill in the required "fields(name, email)"
    
    ### T67
    feature:
      title: Write comments
    scenario:
      title: Leave a comment with name field not filled in
      kind: Scenario
      steps:
        S1 Given that I select the post
        S2 When I add a comment with email and body
        S3 Then I will see the message ⟨value⟩fields(name, email)"
    
    ### T68
    feature:
      title: Write comments
    scenario:
      title: Leave a comment without body
      kind: Scenario
      steps:
        S1 Given that I select the post
        S2 When I add a comment with name and email
        S3 Then I will see an empty comment on the blog
    
    ### T69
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
    
    ### T70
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
    
    ### T71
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
    
    ### T72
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
    
    ### T73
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
    
    ### T74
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
    
    ### T75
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
    
    ### T76
    steps_using_each_term:
      cost:
        Purchase coffee on Mondays reduces cost if count > 3
      count:
        I expect the inventory count equal to the previous count
        Reorder 5 coffees with 0 count on Tuesday
      date:
        The date is Tuesday
        the date is Monday
      inventory count:
        Coffee should reduce inventory count when purchased
        the inventory count of coffees in 0
        the inventory count of coffee is > 3
      inventory list:
        An inventory list of <number> coffees
      inventory order:
        An inventory order
        I expect the inventory order to be placed
      machine:
        There are at least 1 coffees left in the machine
        There are 1 coffees left in the machine
      menu order:
        A menu order
      message:
        I expect a message 'coffees are not sold on Tuesdays'
      mug:
        I expect to be served in a dark mug
      price:
        I expect the price of the coffee to be price * .5
      purchase promo coffee:
        Purchase promo coffee
      reorder coffee:
        Reorder 5 coffees with 0 count on Tuesday
      shop:
        The shop should be closed on Tuesday
    
    ### T77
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
    
    ### T78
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

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python - <<'PY'
        from pathlib import Path
        text=Path('/app/.qabage-work/packets/review.md').read_text()
        print(text[text.index('### multi_purpose_events\n', text.index('## ITEMS')):text.index('### T35\n')])
        PY
    ### multi_purpose_events
    r84 | T2 | the scenario | undecided | leans multi_purpose (p=0.54, samples [0.55, 0.54, 0.53])
    r85 | T7 | the scenario | undecided | leans single_purpose (p=0.4533, samples [0.45, 0.47, 0.44])
    
    ### separate_result
    r86 | T3 | step S4 | undecided | leans separate_result (p=0.6133, samples [0.62, 0.61, 0.61])
    r87 | T3 | step S5 | undecided | leans separate_result (p=0.6367, samples [0.65, 0.62, 0.64])
    r88 | T5 | step S5 | undecided | leans separate_result (p=0.5733, samples [0.54, 0.61, 0.57])
    r89 | T15 | step S3 | undecided | leans separate_result (p=0.5033, samples [0.45, 0.53, 0.53])
    r90 | T16 | step S3 | undecided | leans separate_result (p=0.6333, samples [0.63, 0.6, 0.67])
    r91 | T18 | step S3 | undecided | leans separate_result (p=0.6067, samples [0.58, 0.59, 0.65])
    r92 | T25 | step S4 | undecided | leans separate_result (p=0.5933, samples [0.61, 0.59, 0.58])
    r93 | T25 | step S5 | undecided | leans separate_result (p=0.5633, samples [0.55, 0.54, 0.6])
    r94 | T55 | step S3 | undecided | leans separate_result (p=0.57, samples [0.57, 0.57, 0.57])
    r95 | T55 | step S4 | undecided | leans same_result (p=0.4867, samples [0.48, 0.48, 0.5])
    r96 | T57 | step S3 | undecided | leans separate_result (p=0.61, samples [0.62, 0.63, 0.58])
    r97 | T57 | step S4 | undecided | leans separate_result (p=0.5133, samples [0.53, 0.51, 0.5])
    
    ### ungrounded_reference
    r98 | T7 | 'The coffee machine' in step S1 | undecided | leans domain_knowledge (p=0.3733, samples [0.38, 0.36, 0.38])
    r99 | T8 | 'the search engine' in step S2 | undecided | leans domain_knowledge (p=0.4367, samples [0.43, 0.44, 0.44])
    r100 | T9 | 'the search engine' in step S2 | undecided | leans domain_knowledge (p=0.45, samples [0.47, 0.43, 0.45])
    r101 | T11/S1, T13/S1 | 'The coffee machine' in step | undecided | leans domain_knowledge (p=0.4133, samples [0.44, 0.4, 0.4])
    r102 | T14 | 'the Nem platform' in step S1 | undecided | leans domain_knowledge (p=0.41, samples [0.4, 0.41, 0.42])
    r103 | T21 | 'the customer type' in step S9 | undecided | leans domain_knowledge (p=0.44, samples [0.44, 0.45, 0.43])
    r104 | T46 | 'the coffee machine' in step S1 | undecided | leans domain_knowledge (p=0.4333, samples [0.43, 0.45, 0.42])
    r105 | T47 | 'the machine' in step S1 | undecided | leans domain_knowledge (p=0.41, samples [0.39, 0.43, 0.41])
    r106 | T47 | 'the coffee button' in step S3 | undecided | leans ungrounded (p=0.51, samples [0.52, 0.51, 0.5])
    r107 | T48 | 'the coffee button' in step S3 | undecided | leans domain_knowledge (p=0.4667, samples [0.47, 0.45, 0.48])
    r108 | T49 | 'The coffee machine' in step S1 | undecided | leans domain_knowledge (p=0.4633, samples [0.46, 0.46, 0.47])
    r109 | T50 | 'The date' in step S2 | undecided | leans ungrounded (p=0.5867, samples [0.59, 0.57, 0.6])
    r110 | T51 | 'The date' in step S2 | undecided | leans domain_knowledge (p=0.38, samples [0.37, 0.4, 0.37])
    r111 | T53 | 'the date' in step S4 | undecided | leans domain_knowledge (p=0.4267, samples [0.4, 0.46, 0.42])
    r112 | T64 | 'the sign up page' in step S1 | undecided | leans domain_knowledge (p=0.4, samples [0.41, 0.41, 0.38])
    r113 | T64 | 'the firstname field' in step S2 | undecided | leans domain_knowledge (p=0.42, samples [0.41, 0.43, 0.42])
    r114 | T64 | 'the sign up button' in step S10 | undecided | leans domain_knowledge (p=0.3733, samples [0.37, 0.37, 0.38])
    
    ### purpose_unidentifiable
    r115 | T7 | the scenario | undecided | leans purpose_clear (p=0.4733, samples [0.49, 0.46, 0.47])
    r116 | T9 | the scenario | undecided | leans purpose_clear (p=0.3667, samples [0.41, 0.36, 0.33])
    r117 | T18 | the scenario | undecided | leans purpose_unclear (p=0.5, samples [0.47, 0.49, 0.54])
    r118 | T23 | the scenario | undecided | leans purpose_clear (p=0.3967, samples [0.38, 0.43, 0.38])
    r119 | T37 | the scenario | undecided | leans purpose_clear (p=0.48, samples [0.5, 0.44, 0.5])
    r120 | T42 | the scenario | undecided | leans purpose_unclear (p=0.5133, samples [0.51, 0.51, 0.52])
    r121 | T44 | the scenario | undecided | leans purpose_clear (p=0.4533, samples [0.39, 0.43, 0.54])
    r122 | T58 | the scenario | undecided | leans purpose_unclear (p=0.5433, samples [0.56, 0.54, 0.53])
    r123 | T59 | the scenario | undecided | leans purpose_unclear (p=0.5033, samples [0.5, 0.49, 0.52])
    
    ### jargon
    r124 | T19 | step S2 | undecided | leans no_jargon (p=0.45, samples [0.43, 0.44, 0.48])
    r125 | T19 | step S3 | undecided | leans no_jargon (p=0.3733, samples [0.38, 0.35, 0.39])
    r126 | T19 | step S4 | undecided | leans no_jargon (p=0.4467, samples [0.45, 0.43, 0.46])
    r127 | T26 | step S2 | undecided | leans jargon (p=0.5533, samples [0.56, 0.54, 0.56])
    r128 | T28 | step S2 | undecided | leans jargon (p=0.58, samples [0.56, 0.57, 0.61])
    r129 | T28 | step S3 | undecided | leans jargon (p=0.57, samples [0.57, 0.56, 0.58])
    r130 | T28 | step S4 | undecided | leans no_jargon (p=0.4367, samples [0.42, 0.44, 0.45])
    r131 | T30 | step S2 | undecided | leans no_jargon (p=0.3633, samples [0.36, 0.4, 0.33])
    r132 | T40 | step S1 | undecided | leans jargon (p=0.59, samples [0.57, 0.61, 0.59])
    r133 | T54 | step S1 | undecided | leans no_jargon (p=0.46, samples [0.42, 0.54, 0.42])
    r134 | T54 | step S4 | undecided | leans no_jargon (p=0.3767, samples [0.37, 0.38, 0.38])
    r135 | T56 | step S1 | undecided | leans no_jargon (p=0.3967, samples [0.41, 0.39, 0.39])
    r136 | T67 | step S3 | undecided | leans jargon (p=0.56, samples [0.58, 0.56, 0.54])
    
    ### given_action
    r137 | T18 | step S2 | undecided | leans action (p=0.56, samples [0.54, 0.62, 0.52])
    r138 | T25 | step S1 | undecided | leans state (p=0.41, samples [0.4, 0.41, 0.42])
    r139 | T29 | step S2 | undecided | leans state (p=0.3667, samples [0.39, 0.39, 0.32])
    r140 | T48 | step S2 | undecided | leans state (p=0.35, samples [0.39, 0.31, 0.35])
    
    ### same_concept
    r141 | T69 | 'account' vs 'balance' | undecided | leans distinct_concept (p=0.4967, samples [0.5, 0.5, 0.49])
    r142 | T70 | 'balance' vs 'bank account' | undecided | leans distinct_concept (p=0.39, samples [0.37, 0.41, 0.39])
    r143 | T71 | 'login' vs 'login page' | undecided | leans distinct_concept (p=0.47, samples [0.48, 0.46, 0.47])
    r144 | T71 | 'login' vs 'navigation' | undecided | leans distinct_concept (p=0.4533, samples [0.46, 0.44, 0.46])
    r145 | T72 | 'account' vs 'account harvest' | undecided | leans distinct_concept (p=0.44, samples [0.48, 0.41, 0.43])
    r146 | T73 | 'contact' vs 'customer' | undecided | leans distinct_concept (p=0.4067, samples [0.43, 0.39, 0.4])
    r147 | T74 | 'customer' vs 'customer contact' | undecided | leans distinct_concept (p=0.4467, samples [0.46, 0.44, 0.44])
    r148 | T75 | 'customer contact' vs 'premium customer account' | undecided | leans distinct_concept (p=0.35, samples [0.35, 0.33, 0.37])
    r149 | T76 | 'cost' vs 'price' | undecided | leans distinct_concept (p=0.35, samples [0.34, 0.36, 0.35])
    r150 | T77 | 'app' vs 'use' | undecided | leans distinct_concept (p=0.4333, samples [0.44, 0.44, 0.42])
    r151 | T78 | 'response status code' vs 'response status code match' | undecided | leans distinct_concept (p=0.4067, samples [0.44, 0.38, 0.4])
    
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
        S1 Given Alice has ⟨n⟩ ⟨value⟩ in her account
        S2 When She tries to harvest a block
        S3 Then She should receive the error ⟨value⟩
    
    ### T31
    feature:
      title: Harvest a block (As Alice, I want to harvest a block, so that I obtain the resulting fees )
    scenario:
      title: An account tries to harvest a block without having enough harvesting asset
      kind: Scenario
      steps:
        S1 Given Alice has 9999 "cat.harvest" in her account
        S2 When She tries to harvest a block
        S3 Then She should receive the error "Failure_Core_Block_Harvester_Ineligible"
    
    ### T32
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
    
    ### T33
    feature:
      title: Missing feature description
    scenario:
      title: Missing description
      kind: Scenario
      steps:
        S1 Given A file name "lint.feature" with: spec
        S2 When I run 'ruby lint.rb'
        S3 Then It should fail with exactly: "A message"
    
    ### T34
    feature:
      title: Missing feature description
    scenario:
      title: Missing description
      kind: Scenario
      steps:
        S1 Given A file name ⟨value⟩ with: spec
        S2 When I run ⟨value⟩
        S3 Then It should fail with exactly: ⟨value⟩
    
    
    ✓ • 0ms

## Assistant

Jev completed all 654 calls without failures. It resolved 1,714 questions and left 151 review items covering 157 applicable judgments. I’m reviewing those items against the supplied definitions before generating the reports.

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python - <<'PY'
        from pathlib import Path
        import json
        rows = '''
        r1|declarative|"create new address book" describes the object created without prescribing interface operations.
        r2|declarative|"withdraws" describes the requested banking transaction rather than interface mechanics.
        r3|declarative|"The coffee machine is started" states an existing operational condition.
        r4|declarative|"take" coffees names the requested service without specifying controls or implementation.
        r5|declarative|"The coffee machine is started" describes the precondition for changing its settings.
        r6|declarative|"the customer logs on" names authentication without prescribing fields or buttons.
        r7|declarative|"harvests a block" describes the blockchain operation achieved through the remote account.
        r8|imperative|"I run" the lint command prescribes execution of an implementation tool.
        r9|declarative|"try to post" describes publishing an article without specifying interface mechanics.
        r10|declarative|"try to post" names the attempted business operation on somebody else's blog.
        r11|imperative|"execute a long task in my database" prescribes technical execution before searching.
        r12|declarative|"I'm at Google" states the user's location rather than a navigation procedure.
        r13|declarative|"The coffee machine is started" states the operational precondition for shutdown.
        r14|declarative|"shutdown the coffee machine" describes the requested state change without prescribing controls.
        r15|declarative|"start the coffee machine using language" specifies the desired operating configuration.
        r16|declarative|"take a coffee" describes obtaining the product without naming interface operations.
        r17|declarative|"A menu order" states an order context without prescribing how it is entered.
        r18|declarative|"Gavel validates the HTTP message" states what the validator does rather than its implementation.
        r19|imperative|"set update request body" prescribes constructing the technical request used for the update.
        r20|declarative|"The User is on the sign-up page" states a location rather than navigating there.
        r21|no_unstated_state|"create new address book" establishes a new book whose empty result needs no previous count.
        r22|no_unstated_state|"Displayed message" checks the result of switching modes without depending on an earlier amount or status.
        r23|unstated_state|"switch to settings mode" does not establish which configuration makes "Settings should be" follow.
        r24|unstated_state|"Jill should have 10 XEM" requires Jill's starting balance to be zero, which is unstated.
        r25|unstated_state|"test server is ready" does not establish the zero existing connections asserted afterward.
        r26|no_unstated_state|"the client is initialized" establishes the lifecycle condition for its "AWAITING_CONNECTION" result.
        r27|unstated_state|"coffees are not sold on Tuesdays" depends on Tuesday although the purchase steps specify no date.
        r28|no_unstated_state|"press submit" provides the action leading to the "Guest book" display without an earlier count.
        r29|no_unstated_state|"fill in name with John Doe" supplies the submitted name whose display is asserted.
        r30|no_unstated_state|"harvests a block" supplies the event producing the "resulting fees" without requiring a starting balance.
        r31|no_unstated_state|"Alice has 9999" states the initial asset quantity used by the ineligible-harvester scenario.
        r32|no_unstated_state|"fail with exactly" asserts the lint result for the specified file without a previous numeric or status value.
        r33|unstated_state|"Greg" being logged in does not establish administrator or ownership status needed for publishing to a client's blog.
        r34|no_unstated_state|"last used the app earlier today" supplies the daily-use condition for suppressing another notification.
        r35|no_unstated_state|"The date is Tuesday" supplies the condition for the Tuesday closure message.
        r36|no_unstated_state|"inventory count of coffees in 0" supplies the stock condition for the five-coffee reorder result.
        r37|no_unstated_state|"price * .5" expresses a relative discount rather than an absolute amount requiring an unstated initial price.
        r38|unstated_state|"Update employee record" and deletion require an existing target employee, which neither scenario establishes.
        r39|no_unstated_state|"title should be <title>" checks the sign-up result rather than a value calculated from an earlier state.
        r40|no_unstated_state|"add a comment" establishes the comment whose presence on the blog is then checked.
        r41|no_unstated_state|"add a comment with name and email" supplies the body-free input for the empty-comment result.
        r42|clear|"create new address book" names a definite creation action that a tester can perform.
        r43|clear|"take 50 coffees" specifies both the service requested and its quantity.
        r44|clear|"Clicked on the search button" identifies a definite button action despite its placement as an outcome.
        r45|clear|"search results for Cucumber" identifies the expected search output and its subject.
        r46|clear|"test server is ready" names the definite condition of a server available for connections.
        r47|clear|"the client is initialized" names a definite lifecycle condition that can be checked.
        r48|clear|"creates a new customer contact" names the concrete business object and creation operation.
        r49|clear|"The contact should be created" asserts a definite, observable creation result.
        r50|clear|"customer details should be displayed" identifies the information and expected display state.
        r51|clear|"the customer logs on" identifies a definite authentication action for the customer just created.
        r52|clear|"served in a dark mug" specifies an observable serving-container property.
        r53|clear|"I do nothing" explicitly specifies that no user action occurs before checking the title.
        r54|clear|"I should see Guest book" identifies the definite text to check after submission.
        r55|clear|"I purchase a coffee" identifies the transaction and product without requiring interface details.
        r56|clear|"I receive it" refers directly to the coffee purchased in the preceding step.
        r57|clear|"I run 'ruby lint.rb'" specifies the command that the tester executes.
        r58|clear|"fail with exactly: A message" supplies the precise failure text to compare.
        r59|clear|"last used the app yesterday" specifies a definite day-relative usage condition.
        r60|clear|"notified about overdue tasks" identifies an observable notification and its subject.
        r61|clear|"last used the app earlier today" specifies a definite same-day usage condition.
        r62|clear|"not notified about overdue tasks" states an observable absence of the specified notification.
        r63|clear|"some results" provides a checkable nonempty search-result condition without requiring a particular count.
        r64|clear|"take a coffee" identifies the product and requested action without leaving an essential amount unspecified.
        r65|clear|"purchase a coffee" names a definite transaction whose discount result can be checked.
        r66|clear|"inventory count of coffee is > 3" supplies a precise numeric stock condition.
        r67|clear|"Gavel validates the HTTP message" identifies the validation operation against the expected status in the Background.
        r68|clear|"actual HTTP message is valid" asserts the validation result under the stated status-code expectation.
        r69|clear|"statusCode is valid" checks the actual 200 value against the Background's expected 200 value.
        r70|clear|"Gavel validates the HTTP message" identifies the operation applied to the stated 500 response.
        r71|clear|"actual HTTP message is NOT valid" states the definite failed-validation result for the mismatching status.
        r72|clear|"statusCode is NOT valid" checks the explicit mismatch between actual 500 and expected 200.
        r73|vague|"set POST employee service API endpoint" does not specify which endpoint receives the creation request.
        r74|vague|"set request header" leaves both the required header name and its value unspecified.
        r75|vague|"set PUT employee service API endpoint" leaves the update endpoint and target employee unspecified.
        r76|vague|"send GET HTTP request" leaves the requested resource unspecified within the update scenario.
        r77|vague|"set GET employee service API endpoint" does not identify which employee resource is requested.
        r78|vague|"set DELETE employee service API endpoint" does not identify the employee or resource to delete.
        r79|clear|"add a comment with name, email and body" specifies that all three comment fields are supplied.
        r80|clear|"see the comment on the blog" identifies the newly added comment and its expected presence.
        r81|clear|"add a comment with email and body" and the scenario title specify the missing-name input condition.
        r82|clear|"add a comment with name and email" and "without body" specify the body-free comment input.
        r83|new_action|"add a new person" performs a separate action after creating the address book.
        r84|multi_purpose|"create new address book" and "add a new person" exercise creation of two independently testable objects.
        r85|single_purpose|"take 50 coffees" tests one serving behaviour under the full-grounds condition.
        r86|same_result|"The ATM should return $45" is the scenario's first asserted result.
        r87|separate_result|"account balance is $55" checks the bank ledger independently of dispensing the cash.
        r88|same_result|"The ATM displays an error" is the first result asserted for the excessive withdrawal.
        r89|same_result|"default language should be updated" is the first outcome of the language change.
        r90|same_result|"default language should be updated to Italian" is the first asserted result.
        r91|same_result|"server has 1 active connections" is the first result asserted for client initialization.
        r92|same_result|"I should see Guest book" is the first outcome asserted after submitting the guest.
        r93|separate_result|"I should see John Doe" checks the guest's display independently of showing the "Guest book" heading.
        r94|same_result|"actual HTTP message is valid" is the first asserted validation result.
        r95|same_result|"statusCode is valid" adds the checked field's validity to the same message-validation result.
        r96|same_result|"actual HTTP message is NOT valid" is the first result of validating the mismatching response.
        r97|same_result|"statusCode is NOT valid" identifies the field responsible for the same failed message validation.
        r98|domain_knowledge|"The coffee machine" is the ordinary appliance assumed by a coffee-serving feature.
        r99|domain_knowledge|"the search engine" is an ordinary service available from the previously named Google Home Page.
        r100|domain_knowledge|"the search engine" is the ordinary Google search service established by the page context.
        r101|domain_knowledge|"The coffee machine" is the expected appliance whose settings this feature configures.
        r102|domain_knowledge|"the Nem platform" names the domain's platform for the account and XEM transfer.
        r103|domain_knowledge|"customer type" is an ordinary classification of the premium customer account being created.
        r104|domain_knowledge|"the coffee machine" is the appliance whose language and messages the feature configures.
        r105|domain_knowledge|"the machine" is the ordinary coffee dispenser associated with depositing money and buying coffee.
        r106|domain_knowledge|"the coffee button" is an ordinary control on the coffee machine used to buy coffee.
        r107|domain_knowledge|"the coffee button" is an ordinary dispensing control on the machine whose stock is stated.
        r108|domain_knowledge|"The coffee machine" is the ordinary appliance used by the coffee-serving feature.
        r109|domain_knowledge|"The date" is ordinary calendar knowledge for a shop's Tuesday closure rule.
        r110|domain_knowledge|"The date" is the ordinary calendar condition used by a Tuesday reorder rule.
        r111|domain_knowledge|"the date" is the ordinary calendar condition needed for a Monday discount rule.
        r112|domain_knowledge|"the sign-up page" is the ordinary registration page assumed by an account-creation feature.
        r113|domain_knowledge|"the firstname field" is an ordinary registration-form field for the user's first name.
        r114|domain_knowledge|"the sign-up button" is the ordinary submission control of the stated sign-up page.
        r115|purpose_clear|"Full grounds does not block coffee" identifies the serving requirement checked by "coffee should be served".
        r116|purpose_clear|"searched Cucumber" and "search results for Cucumber" identify the search-result behaviour being validated.
        r117|purpose_clear|"client is instantiated and creates a connection" identifies the connection-establishment requirement.
        r118|purpose_clear|"Dark coffee should be served in promo mugs" identifies the serving-container requirement despite the extra message assertion.
        r119|purpose_clear|"Greg posts to a client's blog" identifies the blog-posting permission requirement being checked.
        r120|purpose_clear|"Common search" with typing and search results identifies the search functionality being validated.
        r121|purpose_clear|"No messages are displayed when machine is shut down" identifies the shutdown-display requirement.
        r122|purpose_clear|"Add employee record" identifies record creation as the requirement despite underspecified request details.
        r123|purpose_clear|"Update employee record" identifies the intended update requirement despite the inconsistent GET request.
        r124|jargon|"client is initialized" uses a technical object-lifecycle term rather than a stakeholder-facing business state.
        r125|no_jargon|"server has active connections" counts the connections that this connection-management domain directly concerns.
        r126|jargon|"clients connection state" exposes an internal connection lifecycle property even with its literal value excluded.
        r127|no_jargon|"running a node" names a participant's ordinary activity in the blockchain-harvesting domain.
        r128|no_jargon|"delegated her account importance" names the Nem domain's delegation concept rather than an implementation mechanism.
        r129|no_jargon|"running a node" names a blockchain-domain role used in remote harvesting.
        r130|no_jargon|"harvests a block" and "remote account" name the platform's domain operations and objects.
        r131|no_jargon|"tries to harvest a block" describes the blockchain-domain operation under test.
        r132|jargon|"task in my database" refers to technical database execution within a search scenario.
        r133|no_jargon|"The actual" with excluded data values contains no remaining technical identifier or protocol term.
        r134|no_jargon|"is valid" with its subject supplied as excluded data contains no technical jargon itself.
        r135|no_jargon|"The actual" comparison uses ordinary wording once the quoted identifier and values are excluded.
        r136|no_jargon|"fields(name, email)" names everyday form fields within the displayed error message.
        r137|state|"the client is initialized" describes an already-established lifecycle state rather than performing initialization.
        r138|state|"I am on" the guest creation page states the user's existing location.
        r139|state|"Alice delegated her account importance" states an earlier delegation already in effect before harvesting.
        r140|state|"I have deposited 1$" states a completed deposit that holds before pressing the coffee button.
        r141|distinct_concept|"account" names the financial container whereas "balance" names the amount held in it.
        r142|distinct_concept|"balance" is a monetary property of the "bank account", rather than another name for it.
        r143|distinct_concept|"login" names authentication whereas "login page" names the interface where it occurs.
        r144|distinct_concept|"login" authenticates the user whereas "navigation" takes the user to the login page.
        r145|distinct_concept|"account" names the platform participant whereas "account harvest" describes its block-harvesting action.
        r146|distinct_concept|"contact" is the customer-contact record while "customer" identifies the separately created customer account.
        r147|distinct_concept|"customer contact" names a contact record whereas "customer" names the customer whose account can log on.
        r148|distinct_concept|"customer contact" names the contact object while "premium customer account" names an account with a specific customer tier.
        r149|synonym|"reduces cost" and "price of the coffee" both name the purchase amount discounted on Mondays.
        r150|distinct_concept|"app" names the application whereas "use" names the user's interaction with it.
        r151|distinct_concept|"response status code match" describes a matching condition of the "response status code", not another name for the code.
        '''
        answers={}
        for row in rows.strip().splitlines():
            item,label,reason=row.split('|',2)
            answers[item]={'label':label,'reason':reason}
        assert len(answers)==151
        path=Path('/app/.qabage-work/answers/review.json')
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps(answers,ensure_ascii=False,indent=2)+'\n')
        print(f'Wrote {len(answers)} review decisions with individual reasons.')
        PY
    Wrote 151 review decisions with individual reasons.
    ✓ • 0ms

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py validate --work /app/.qabage-work
    OK
    ✓ • 0ms

## Assistant

All 151 review decisions passed validation. I’m generating `qabage.json` and `qabage.xlsx`; verdicts that depend on my review will carry a ⚠ flag and a specific reason.

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py finalize --work /app/.qabage-work --out-json /app/qabage.json --out-xlsx /app/qabage.xlsx
    Wrote /app/qabage.json and /app/qabage.xlsx.
    
    Pooled results (satisfied / assessed; ⚠ = verdicts that depend on an LLM decision):
      Integrity                                              92.0%  (46/50)
      Essentiality                                           76.0%  (38/50)  ⚠ 4
      Singularity                                            76.0%  (38/50)  ⚠ 5
      Uniqueness                                             88.9%  (32/36)
      Completeness                                           56.0%  (28/50)  ⚠ 22
      Clarity                                                48.0%  (24/50)  ⚠ 12
      Focus                                                  52.0%  (26/50)  ⚠ 13
      Ubiquity                                               96.0%  (48/50)  ⚠ 1
      Integrity (semantic, Jev roles)                        84.0%  (42/50)  ⚠ 9
      Essentiality (a) extra material                       100.0%  (50/50)
      Essentiality (b) single event: When                    16.7%  (2/12)  ⚠ 1
      Essentiality (b) no actions in Given                   77.8%  (7/9)  ⚠ 3
      Singularity: separate results in Then                  78.0%  (39/50)  ⚠ 4
      Uniqueness (title)                                     88.9%  (32/36)
      Uniqueness across files (suite)                        90.9%  (20/22)
      Completeness (A) references                            75.6%  (31/41)  ⚠ 13
      Completeness (B) starting states                       76.0%  (38/50)  ⚠ 21
      Steps whose role matches their keyword                 93.1%  (189/203)
      Steps not vague                                        79.3%  (161/203)
      Steps without jargon                                   89.7%  (182/203)
      Steps declarative (not imperative)                     70.0%  (142/203)
      Scenarios with no QABAGE defect                        14.0%  (7/50)
    Rule decisions: 176; Jev undecided items: 165; decided by the LLM: 157 (flagged ⚠ for optional human review).
    ✓ • 191ms

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python - <<'PY'
        from pathlib import Path
        Path('/app/.qabage-suite-map.json').unlink()
        for name in ('qabage.json','qabage.xlsx'):
            path=Path('/app')/name
            print(f'{name}: {path.stat().st_size:,} bytes')
        PY
    qabage.json: 1,773,794 bytes
    qabage.xlsx: 227,685 bytes
    ✓ • 0ms

## Assistant

Created [qabage.xlsx](/app/qabage.xlsx) and [qabage.json](/app/qabage.json): 50 scenarios, 18 suites, literals excluded.

| Attribute | Satisfied / assessed |
|---|---:|
| Integrity | 46/50 — 92% |
| Essentiality | 38/50 — 76% |
| Singularity | 38/50 — 76% |
| Uniqueness | 32/36 — 88.9% |
| Completeness | 28/50 — 56% |
| Clarity | 24/50 — 48% |
| Focus | 26/50 — 52% |
| Ubiquity | 48/50 — 96% |

**7/50 scenarios have no QABAGE defect.** I resolved 157 judgments; dependent verdicts carry ⚠. No Jev calls failed, and validation passed.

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
  Thread name:         Assess QABAGE quality
  Collaboration mode:  Default
  Session:             01a110c2-d0c7-7391-baae-f0deefc20894

  Context window:      85% left (49.4K used / 258K)
  5h limit:            [██████████████████░░] 90% left (resets 2:26 PM)
  Weekly limit:        [████████████████████] 98% left
                       (resets 9:26 AM on 13 Oct)