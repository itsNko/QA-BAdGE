# Codex conversation

## User

$qabage-gherkin-jev Assess the QABAGE quality of features/. Each .feature file is its own suite, so the analysis has to be conducted per file. Exclude the parameters from the analysis.

## Assistant

I’m using the qabage-gherkin-jev skill to assess each `.feature` file as its own suite, excluding quoted values, placeholders, and numbers from wording and terminology judgments. I’ll check the environment, run the analysis, and produce `qabage.json` and `qabage.xlsx`.

## Activity

    $ cat /home/claudeuser/.codex/skills/qabage-gherkin-jev/SKILL.md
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
    ✓ • 0ms

## Activity

    $ pwd && rg --files -g 'AGENTS.md' -g '*.feature' -g '!node_modules' -g '!venv' -g '!.venv'
    /app
    features/R063.feature
    features/R003.feature
    features/R013.feature
    features/R012.feature
    features/R043.feature
    features/R031.feature
    features/R016.feature
    features/R052.feature
    features/R023.feature
    ✓ • 0ms

## Activity

    $ python3 /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/env.py check
    ENV OK — python: /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python  |  run the tool with this python.
    Jev: OPENROUTER_API_KEY is set (route=openrouter). Run `python3 scripts/jev_client.py selftest` once before a real analysis if you haven't already.
    {"env_home": "/home/claudeuser/.gherkin-quality-metrics", "python": "/home/claudeuser/.gherkin-quality-metrics/.venv/bin/python", "python_packages": {"gherkin-official": "42.0.1", "openpyxl": "3.1.5", "spacy": "3.8.7", "click": "8.5.0", "en_core_web_md": "3.8.0"}, "node": "v20.20.2", "node_packages": {"gherkin-lint": "4.2.4"}, "ok": true, "problems": [], "jev": {"route": "openrouter", "key_env_var": "OPENROUTER_API_KEY", "configured": true}}
    ✓ • 0ms

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/jev_client.py selftest
    Route: openrouter  Model: typesafe/jev-1.13  URL: https://openrouter.ai/api/v1/systemone
    
    Raw response (compare its shape to _extract_answer() in this file):
    {
      "model": "typesafe/jev-1.13-20260917",
      "answers": {
        "is_greeting": {
          "type": "noul",
          "noul": 0.96
        },
        "topic": {
          "type": "choice",
          "choice": "greeting",
          "probabilities": {
            "greeting": 0.7,
            "weather": 0.3,
            "other": 0
          },
          "confidence": 0.55
        }
      },
      "usage": {
        "input_tokens": 348,
        "output_tokens": 61,
        "cost": 1.4616e-05
      },
      "id": "gen-dec-1791968687-mJBlrP4XgsbX6OGoY0UQ",
      "provider": "TypeSafe"
    }
    
    Model that answered: typesafe/jev-1.13-20260917  input tokens: 348  latency: 0.371s
    
    Parsed:
      is_greeting: {'raw': {'type': 'noul', 'noul': 0.96}, 'noul': 0.96}
      topic: {'raw': {'type': 'choice', 'choice': 'greeting', 'probabilities': {'greeting': 0.7, 'weather': 0.3, 'other': 0}, 'confidence': 0.55}, 'choice': 'greeting', 'confidence': 0.55, 'probabilities': {'greeting': 0.7, 'weather': 0.3, 'other': 0}}
    
    LOOKS SANE — both answers match the obvious expectation.
    ✓ • 246ms

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py prepare features/ --scope per-file --literals exclude --work .qabage-work
    Prepared 9 file(s), 50 scenario(s), 9 suite(s) (per-file), literals exclude, en_core_web_md 3.8.0 [1.0s].
    Rule decisions: 135. Planned Jev: 313 call(s), 2677 question(s), ~663,028 input tokens per sample; x3 samples ~$0.0835.
    Next: run `jev`.
    ✓ • 1.20s

## Assistant

The environment and Jev connection checks passed. Preparation found 9 feature files and 50 scenarios. The run has 135 deterministic decisions and 313 Jev calls per sample; it’s using the default three samples, with an estimated cost of $0.0835.

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py jev --work .qabage-work
    Next: answer the review yourself (one read, one write), then `validate` and `finalize`.
      packets/review.md (140 review item(s) covering 145, 75 kB)  ->  answers/review.json
    Jev: 939 call(s) (3 samples each), 1 failed, 2,043,829 input tokens ($0.0858), 49.58s wall time, models ['typesafe/jev-1.13-20260917'].
    2677 item(s) decided by Jev: 219 violated, 2304 correct, 154 undecided; 0 unanswered (failed calls); 145 go to the LLM.
    Some Jev calls failed: items with no successful sample are in the review packet. If most calls failed, stop and check the key / route with `jev_client.py selftest` rather than sending everything to the LLM.
    ✓ • 49.62s

## Activity

    $ cat .qabage-work/packets/review.md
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
    
    ### vague  (Clarity)  allowed labels: vague | clear
    
    Clarity (QABAGE): a scenario must be written in a non-ambiguous manner. Answer yes only if a tester could not check step <step> as written: a value or object it depends on is left unstated (which form? what amount? some items?), it can be read in more than one way, or it is not a complete statement. Example of yes (adapted from the paper): the step 'Then the program should be: "..."' in 'Given the dishwasher is switched on, When I open the program menu, Then the program should be: "..."': the expected behaviour is not stated. Answer no if the step names a definite state, action or result that a tester can check, even when it gives no literal value and even if it is short, imperative, technical or misspelled: those are judged by other attributes. Generic examples of no (not from the paper): 'When I cancel my subscription', 'Then the order should be shipped', 'Given the printer has paper'. Example of no (adapted from the paper): 'Then my home station should be "Riverside"'.
    
    ### separate_result  (Singularity)  allowed labels: separate_result | same_result
    
    Singularity (QABAGE): every element of a scenario must serve the same single purpose. The paper splits an outcome that checks independent results into separate scenarios with the same Given and When: (adapted) 'Then the reservation should be created and the reservation summary should be displayed' becomes one scenario checking that the reservation is created and another checking that the reservation summary is displayed. Answer yes if step <step> asserts a result that could be verified in a scenario of its own, with the same Given and When, independently of the results asserted in the Then steps before it; or if the step itself asserts two such independent results. Answer no if the step asserts the scenario's first or only result, or only adds a detail of a result already asserted (its value, amount, count or another property of the same thing). Example of no (adapted from the paper): 'Then my home station should be "Riverside"'. Generic example of no (not from the paper): 'Then the order should be placed' followed by 'And the order should contain 3 items'. An And step is ordinary Gherkin syntax: judge what the step asserts, never its keyword.
    
    ### ungrounded_reference  (Completeness)  allowed labels: ungrounded | domain_knowledge
    
    Completeness (QABAGE), scenario level: a scenario is complete if all the information needed to understand and follow its steps in order is available. Step <step> refers to '<reference>' as something the reader already knows. No earlier step, Background, feature title or description, scenario title, or other scenario of this feature introduces it. Answer yes if a reader of this feature cannot take '<reference>' for granted, so the information needed to follow the step is missing. Answer no if '<reference>' is ordinary knowledge for this feature's domain, something any reader of the feature assumes exists (for example 'the home page' of a web application, 'the system', or the account of the logged-in user). Do not judge vagueness or wording (that is Clarity).
    
    ### duplicate  (Uniqueness)  allowed labels: same | same_data_varies | distinct_context | different
    
    Uniqueness (QABAGE): a scenario must be neither a full duplicate nor a semantic duplicate of another. A semantic duplicate reaches the same or an equivalent outcome with a differently worded event or context. How do scenarios A and B relate? Examples adapted from the paper, from one feature: mu1 'Given that travel card "TC-1042" is registered to me, When I set my home station to "Riverside", Then my home station should be "Riverside"'; mu2 'Given that travel card "TC-1042" is registered to me, When I set my home station to "Northgate", Then my home station should be "Northgate"'; mu3 'Given that travel card "TC-2277" is registered to me, When I set my home station to "Hillcrest", Then my home station should be set to "Hillcrest"'. mu1, mu2 and mu3 are semantic duplicates of each other. mu4 'Given that the rider is on the station preferences screen, When (s)he sets the home station to "Hillcrest", Then the home station should be set to "Hillcrest"' is NOT a duplicate of them, because it has a precondition (being on the station preferences screen) that the others lack, and that precondition changes the scenario. Generic example (not from the paper): 'When I top up card "TC-1042" with "20" credits, Then the top-up should be accepted' and 'When I top up card "TC-1042" with "0" credits, Then the top-up should be rejected' are NOT duplicates: the different value leads to the opposite outcome, so the outcomes are not equivalent.
    - `same`: Semantic duplicates: equivalent context, event and outcome; only the wording differs
    - `same_data_varies`: Semantic duplicates that differ only in concrete data values (card numbers, station names, numbers) and possibly minor wording, like mu1, mu2 and mu3, with equivalent outcomes
    - `distinct_context`: Not duplicates: similar event and outcome, but one has a precondition the other lacks, which changes what is tested, like mu4 versus mu1
    - `different`: Not duplicates: they test different behaviours or reach different outcomes, including when a different value produces a different or opposite outcome (accepted / rejected, valid / NOT valid)
    
    ### imperative  (Focus)  allowed labels: imperative | declarative
    
    Focus (QABAGE): a scenario must be declarative rather than imperative. It describes what should happen and which requirement it validates, and leaves out how the problem is solved. Answer yes if step <step> describes HOW the user operates the interface (entering values into fields, clicking buttons, navigating) or how the system is implemented, instead of WHAT the user achieves or what the system does. Examples of yes (adapted from the paper): 'When the librarian types <cardholder> into the name box', 'When the librarian presses the issue-card button', 'When I press "Book"'. Example of no (adapted from the paper): 'When I set my home station to "Riverside"'. Values written as ⟨value⟩ or ⟨n⟩ are data: do not judge them. Do not judge vagueness or jargon (that is Clarity).
    
    ### unstated_starting_state  (Completeness)  allowed labels: unstated_state | no_unstated_state
    
    Completeness (QABAGE): a scenario is complete if all the information needed to understand and follow its steps in order is available. The paper's example (adapted): 'Given the music app is running, When I add a song, Then the playlist contains "1" song' is incomplete unless the feature also specifies how the playlist is created, because the result 'contains "1" song' only follows if the playlist started empty. Answer yes if the result asserted in step <step> only follows if something was already true before the event (a starting amount, count, balance or status) that neither an earlier step of this scenario nor the Background states. Example of yes (adapted from the paper): 'Then the playlist contains "1" song' in that scenario. Answer no if the result follows from the steps as written, or does not depend on any starting value. Example of no (adapted from the paper): 'Then my home station should be "Riverside"' in 'Given that travel card "TC-1042" is registered to me, When I set my home station to "Riverside", Then my home station should be "Riverside"': the station expected is the station that was set.
    
    ### multi_purpose_events  (Singularity)  allowed labels: multi_purpose | single_purpose
    
    Singularity (QABAGE): every element of a scenario must serve the same single purpose; aggregating several behaviours into one scenario reduces its accuracy. Answer yes if the event (When steps) of this scenario triggers more than one independent behaviour, each of which could be the subject of its own scenario. Example of yes (adapted from the paper): 'Given I am on the room overview screen, When I press "Book", Then the reservation should be created and the reservation summary should be displayed, And When the guest checks in, Then the Gold Lounge pass should be issued': pressing Book and the guest checking in are two behaviours. Answer no if all When steps work together toward one behaviour: typing several fields and pressing issue-card is ONE behaviour (issuing a card); its many steps are judged by Essentiality, not here.
    
    ### purpose_unidentifiable  (Focus)  allowed labels: purpose_unclear | purpose_clear
    
    Focus (QABAGE): a clear and focused scenario describes what it should do and which requirement it is trying to validate. Answer yes if, from its title and steps, a reader cannot tell which requirement or business rule this scenario validates. Example of yes (adapted from the paper): 'Given the dishwasher is switched on, When I open the program menu, Then the program should be: "..."': the expected behaviour cannot easily be corresponded to the requirement it is meant to validate. Example of no (adapted from the paper): 'Given that travel card "TC-1042" is registered to me, When I set my home station to "Riverside", Then my home station should be "Riverside"': it validates that a rider can set the home station. Answer no whenever the validated behaviour is recognisable, even if the steps are imperative.
    
    ### jargon  (Clarity)  allowed labels: jargon | no_jargon
    
    Clarity (QABAGE): technical jargon should be avoided because it negates clarity. Answer yes if step <step> uses technical terms a business stakeholder would not understand, such as code identifiers, database tables, HTTP methods or status codes, CSS or XPath selectors, API endpoints, or internal component names. Answer no for business or domain words (including names of the domain's products, currencies or processes), and for everyday interface words such as page, button or field (interface operation is judged by Focus). Values written as ⟨value⟩ or ⟨n⟩ are data the program receives or returns: do not judge them. Example of no (adapted from the paper): 'When I set my home station to "Riverside"'. (The paper gives no example of jargon.)
    
    ### extraneous  (Essentiality)  allowed labels: extraneous | essential
    
    Essentiality (QABAGE), extra material: each step must state only its context, event or outcome. Explanations or details such as comments, references, descriptions of expected behaviour, extra steps or testing hints must be moved to other sections of the feature file. Answer yes only if step <step> contains such extra material IN ADDITION to what it states. Examples of yes (adapted from the paper): 'When I set my home station to "Riverside" (see ticket TRN-12)' (a reference) and 'Then my home station should be "Riverside" - also check it in the audit log' (a testing hint). Answer no if the step only states one context, event or outcome, even if it is long, imperative, vague or technical: those are judged by other attributes. Values written as <n> are Scenario Outline placeholders, never comments. Example of no (adapted from the paper): 'When the librarian types <cardholder> into the name box'.
    
    ### given_action  (Essentiality)  allowed labels: action | state
    
    Essentiality (QABAGE), single element: the context of a scenario states the preconditions that hold before its event; several preconditions are normal, because a context often needs more than one fact. Answer yes only if step <step> describes an ACTION performed in the scenario (something a user or the system does, such as scanning a ticket or opening a gate) rather than a state or fact that already holds. Answer no for states and facts, including a state reached by an earlier action ('I have uploaded the invoice', 'the card is registered'), and for a reserved place or a valid permit. An And step is ordinary Gherkin syntax: judge what the step states, never its keyword.
    
    ### same_concept  (Ubiquity)  allowed labels: synonym | distinct_concept
    
    Ubiquity (QABAGE): scenarios must use business terms consistently, one name per business concept. The state lists steps of this suite that use each term. Answer yes if, in those steps, '<term A>' and '<term B>' are two different names for the SAME business concept (synonyms), which makes the terminology inconsistent. Answer no if they name different concepts (different roles, states, objects or values), if one is a kind or a part of the other, or if they differ only in grammatical form (singular/plural, tense). (The paper gives no example for this attribute.)
    
    ## ITEMS  (id | text | target | why | Jev)
    
    ### vague
    r1 | T1 | step S3 | undecided | leans vague (p=0.59, samples [0.59, 0.61, 0.57])
    r2 | T3 | step S2 | undecided | leans clear (p=0.42, samples [0.42, 0.42, 0.42])
    r3 | T4 | step S2 | undecided | leans vague (p=0.53, samples [0.52, 0.57, 0.5])
    r4 | T4 | step S3 | undecided | leans clear (p=0.4267, samples [0.42, 0.43, 0.43])
    r5 | T5 | step S2 | undecided | leans clear (p=0.4167, samples [0.4, 0.42, 0.43])
    r6 | T7 | step S2 | undecided | leans vague (p=0.54, samples [0.56, 0.51, 0.55])
    r7 | T8 | step S2 | undecided | leans clear (p=0.36, samples [0.35, 0.35, 0.38])
    r8 | T9 | step S4 | undecided | leans vague (p=0.5167, samples [0.55, 0.48, 0.52])
    r9 | T11 | step S2 | undecided | leans vague (p=0.54, samples [0.54, 0.52, 0.56])
    r10 | T12 | step S1 | undecided | leans clear (p=0.4833, samples [0.47, 0.47, 0.51])
    r11 | T12 | step S2 | undecided | leans vague (p=0.5367, samples [0.56, 0.52, 0.53])
    r12 | T12 | step S3 | undecided | leans vague (p=0.5567, samples [0.58, 0.57, 0.52])
    r13 | T16 | step S1 | undecided | leans clear (p=0.3967, samples [0.38, 0.43, 0.38])
    r14 | T16 | step S2 | undecided | leans clear (p=0.4133, samples [0.43, 0.39, 0.42])
    r15 | T16 | step S3 | undecided | leans clear (p=0.3567, samples [0.35, 0.35, 0.37])
    r16 | T17 | step S1 | undecided | leans clear (p=0.3767, samples [0.37, 0.37, 0.39])
    r17 | T17 | step S3 | undecided | leans vague (p=0.6033, samples [0.61, 0.56, 0.64])
    r18 | T17 | step S4 | undecided | leans clear (p=0.4933, samples [0.49, 0.48, 0.51])
    r19 | T18 | step S1 | undecided | leans clear (p=0.4533, samples [0.46, 0.46, 0.44])
    r20 | T18 | step S3 | undecided | leans clear (p=0.3933, samples [0.42, 0.4, 0.36])
    r21 | T19 | step S1 | undecided | leans vague (p=0.58, samples [0.59, 0.55, 0.6])
    r22 | T20 | step S1 | undecided | leans vague (p=0.5467, samples [0.56, 0.54, 0.54])
    r23 | T20 | step S2 | undecided | leans vague (p=0.61, samples [0.63, 0.59, 0.61])
    r24 | T20 | step S3 | undecided | leans clear (p=0.46, samples [0.49, 0.44, 0.45])
    r25 | T22 | step S2 | undecided | leans clear (p=0.4767, samples [0.49, 0.46, 0.48])
    r26 | T22 | step S4 | undecided | leans clear (p=0.4367, samples [0.43, 0.48, 0.4])
    r27 | T23 | step S2 | undecided | leans clear (p=0.4667, samples [0.46, 0.47, 0.47])
    r28 | T24/S1, T25/S1 | step | undecided | leans clear (p=0.4833, samples [0.47, 0.5, 0.48])
    r29 | T24 | step S2 | undecided | leans vague (p=0.5167, samples [0.56, 0.5, 0.49])
    r30 | T25 | step S2 | undecided | leans vague (p=0.64, samples [0.61, 0.66, 0.65])
    r31 | T26 | step S2 | undecided | leans clear (p=0.49, samples [0.47, 0.49, 0.51])
    r32 | T27 | step S2 | undecided | leans clear (p=0.47, samples [0.49, 0.45, 0.47])
    r33 | T28 | step S2 | undecided | leans vague (p=0.6333, samples [0.64, 0.61, 0.65])
    r34 | T28 | step S3 | undecided | leans clear (p=0.3867, samples [0.38, 0.4, 0.38])
    r35 | T29 | step S2 | undecided | leans clear (p=0.41, samples [0.42, 0.39, 0.42])
    r36 | T30 | step S2 | undecided | leans vague (p=0.5133, samples [0.53, 0.5, 0.51])
    r37 | T30 | step S3 | undecided | leans clear (p=0.3867, samples [0.4, 0.38, 0.38])
    r38 | T31 | step S2 | undecided | leans vague (p=0.5633, samples [0.57, 0.55, 0.57])
    r39 | T32 | step S2 | undecided | leans vague (p=0.5567, samples [0.55, 0.55, 0.57])
    r40 | T33 | step S1 | undecided | leans vague (p=0.5467, samples [0.51, 0.55, 0.58])
    r41 | T33 | step S2 | undecided | leans clear (p=0.3867, samples [0.39, 0.37, 0.4])
    r42 | T34 | step S1 | undecided | leans vague (p=0.5167, samples [0.44, 0.58, 0.53])
    r43 | T34 | step S2 | undecided | leans clear (p=0.37, samples [0.35, 0.37, 0.39])
    r44 | T35 | step S3 | undecided | leans vague (p=0.59, samples [0.57, 0.59, 0.61])
    r45 | T36 | step S2 | undecided | leans clear (p=0.48, samples [0.46, 0.47, 0.51])
    r46 | T37/S2, T40/S2 | step | undecided | leans vague (p=0.54, samples [0.54, 0.55, 0.53])
    r47 | T38 | step S1 | undecided | leans clear (p=0.4033, samples [0.38, 0.41, 0.42])
    r48 | T40 | step S4 | undecided | leans clear (p=0.3733, samples [0.4, 0.36, 0.36])
    r49 | T41 | step S1 | undecided | leans clear (p=0.43, samples [0.45, 0.43, 0.41])
    r50 | T41 | step S2 | undecided | leans clear (p=0.4033, samples [0.35, 0.42, 0.44])
    r51 | T42 | step S2 | undecided | leans clear (p=0.4133, samples [0.41, 0.43, 0.4])
    r52 | T43 | step S1 | undecided | leans clear (p=0.35, samples [0.36, 0.36, 0.33])
    r53 | T45 | step S1 | undecided | leans vague (p=0.6333, samples [0.61, 0.63, 0.66])
    r54 | T48 | step S3 | undecided | leans clear (p=0.3667, samples [0.35, 0.38, 0.37])
    r55 | T49 | step S2 | undecided | leans clear (p=0.4167, samples [0.42, 0.4, 0.43])
    
    ### separate_result
    r56 | T2 | step S3 | undecided | leans separate_result (p=0.5967, samples [0.63, 0.55, 0.61])
    r57 | T2 | step S4 | undecided | leans same_result (p=0.49, samples [0.49, 0.47, 0.51])
    r58 | T3 | step S3 | undecided | leans separate_result (p=0.52, samples [0.53, 0.5, 0.53])
    r59 | T3 | step S4 | undecided | leans separate_result (p=0.5133, samples [0.51, 0.51, 0.52])
    r60 | T13 | step S3 | undecided | leans separate_result (p=0.6267, samples [0.61, 0.59, 0.68])
    r61 | T14 | step S3 | undecided | leans separate_result (p=0.6367, samples [0.65, 0.62, 0.64])
    r62 | T16 | step S3 | undecided | leans separate_result (p=0.5467, samples [0.51, 0.56, 0.57])
    r63 | T20 | step S3 | undecided | leans same_result (p=0.4467, samples [0.43, 0.45, 0.46])
    r64 | T20 | step S4 | undecided | leans same_result (p=0.3867, samples [0.37, 0.39, 0.4])
    r65 | T22 | step S3 | undecided | leans same_result (p=0.4233, samples [0.44, 0.42, 0.41])
    r66 | T22 | step S4 | undecided | leans separate_result (p=0.6467, samples [0.66, 0.64, 0.64])
    r67 | T28 | step S3 | undecided | leans separate_result (p=0.5, samples [0.5, 0.5, 0.5])
    r68 | T35 | step S4 | undecided | leans separate_result (p=0.64, samples [0.66, 0.63, 0.63])
    r69 | T37/S3, T41/S3 | step | undecided | leans separate_result (p=0.54, samples [0.58, 0.52, 0.52])
    r70 | T38 | step S3 | undecided | leans separate_result (p=0.6033, samples [0.56, 0.61, 0.64])
    r71 | T40 | step S3 | undecided | leans separate_result (p=0.57, samples [0.5, 0.6, 0.61])
    r72 | T42 | step S2 | undecided | leans separate_result (p=0.58, samples [0.6, 0.56, 0.58])
    r73 | T45 | step S3 | undecided | leans separate_result (p=0.5367, samples [0.47, 0.56, 0.58])
    r74 | T45 | step S4 | undecided | leans same_result (p=0.4467, samples [0.46, 0.44, 0.44])
    
    ### ungrounded_reference
    r75 | T6 | 'my profile page' in step S2 | undecided | leans domain_knowledge (p=0.3633, samples [0.38, 0.35, 0.36])
    r76 | T7 | 'my experience' in step S2 | undecided | leans domain_knowledge (p=0.41, samples [0.41, 0.41, 0.41])
    r77 | T7 | 'my profile page' in step S2 | undecided | leans domain_knowledge (p=0.3733, samples [0.36, 0.38, 0.38])
    r78 | T9 | 'my profile page' in step S2 | undecided | leans domain_knowledge (p=0.4033, samples [0.4, 0.41, 0.4])
    r79 | T29 | 'the link' in step S3 | undecided | leans ungrounded (p=0.54, samples [0.56, 0.53, 0.53])
    r80 | T36 | 'the Blitdraft system' in step S2 | undecided | leans domain_knowledge (p=0.35, samples [0.35, 0.34, 0.36])
    r81 | T37 | 'the option' in step S1 | undecided | leans ungrounded (p=0.6233, samples [0.63, 0.63, 0.61])
    r82 | T42 | 'their original format' in step S1 | undecided | leans domain_knowledge (p=0.4, samples [0.4, 0.4, 0.4])
    
    ### duplicate
    r83 | T10 | scenarios A and B | undecided | leans different (p=0.4, samples [0.42, 0.43, 0.35])
    
    ### imperative
    r84 | T11 | step S2 | undecided | leans declarative (p=0.35, samples [0.37, 0.34, 0.34])
    r85 | T25 | step S3 | undecided | leans declarative (p=0.3833, samples [0.44, 0.38, 0.33])
    r86 | T37/S2, T40/S2, T41/S2 | step | undecided | leans imperative (p=0.6333, samples [0.65, 0.65, 0.6])
    r87 | T40 | step S1 | undecided | leans imperative (p=0.5567, samples [0.56, 0.56, 0.55])
    r88 | T41 | step S1 | undecided | leans declarative (p=0.47, samples [0.48, 0.48, 0.45])
    r89 | T42 | step S1 | undecided | leans imperative (p=0.5433, samples [0.56, 0.55, 0.52])
    
    ### unstated_starting_state
    r90 | T12 | step S3 | undecided | leans no_unstated_state (p=0.4033, samples [0.37, 0.43, 0.41])
    
    ### multi_purpose_events
    r91 | T14 | the scenario | undecided | leans single_purpose (p=0.3733, samples [0.35, 0.37, 0.4])
    r92 | T15 | the scenario | undecided | leans multi_purpose (p=0.5267, samples [0.55, 0.53, 0.5])
    r93 | T17 | the scenario | undecided | leans multi_purpose (p=0.5067, samples [0.52, 0.47, 0.53])
    r94 | T43 | the scenario | undecided | leans multi_purpose (p=0.5267, samples [0.5, 0.55, 0.53])
    
    ### purpose_unidentifiable
    r95 | T19 | the scenario | undecided | leans purpose_clear (p=0.4567, samples [0.45, 0.45, 0.47])
    r96 | T21 | the scenario | undecided | leans purpose_unclear (p=0.5767, samples [0.58, 0.56, 0.59])
    r97 | T39 | the scenario | undecided | leans purpose_clear (p=0.4033, samples [0.42, 0.39, 0.4])
    
    ### jargon
    r98 | T21 | step S1 | undecided | leans jargon (p=0.5533, samples [0.58, 0.54, 0.54])
    r99 | T22 | step S2 | undecided | leans no_jargon (p=0.4133, samples [0.42, 0.41, 0.41])
    r100 | T24 | step S1 | undecided | leans no_jargon (p=0.4933, samples [0.48, 0.5, 0.5])
    r101 | T24 | step S3 | undecided | leans no_jargon (p=0.42, samples [0.42, 0.42, 0.42])
    r102 | T25 | step S1 | undecided | leans jargon (p=0.64, samples [0.64, 0.64, 0.64])
    r103 | T25 | step S3 | undecided | leans no_jargon (p=0.48, samples [0.5, 0.46, 0.48])
    r104 | T26 | step S1 | undecided | leans no_jargon (p=0.48, samples [0.46, 0.49, 0.49])
    r105 | T26 | step S2 | undecided | leans no_jargon (p=0.4833, samples [0.48, 0.5, 0.47])
    r106 | T27 | step S1 | undecided | leans no_jargon (p=0.4633, samples [0.47, 0.45, 0.47])
    r107 | T27 | step S2 | undecided | leans no_jargon (p=0.48, samples [0.49, 0.46, 0.49])
    r108 | T44 | step S2 | undecided | leans no_jargon (p=0.38, samples [0.39, 0.42, 0.33])
    r109 | T46 | step S2 | undecided | leans no_jargon (p=0.38, samples [0.37, 0.39, 0.38])
    r110 | T46 | step S4 | undecided | leans no_jargon (p=0.4133, samples [0.41, 0.39, 0.44])
    r111 | T47 | step S1 | undecided | leans no_jargon (p=0.45, samples [0.47, 0.43, 0.45])
    
    ### extraneous
    r112 | T42 | step S2 | undecided | leans essential (p=0.4067, samples [0.44, 0.38, 0.4])
    
    ### given_action
    r113 | T49 | step S1 | undecided | leans action (p=0.5433, samples [0.59, 0.51, 0.53])
    
    ### same_concept
    r114 | T50 | 'description' vs 'description field' | undecided | leans distinct_concept (p=0.44, samples [0.45, 0.44, 0.43])
    r115 | T50 | 'description' vs 'detail' | undecided | leans distinct_concept (p=0.48, samples [0.48, 0.49, 0.47])
    r116 | T50 | 'description' vs 'experience' | undecided | leans distinct_concept (p=0.4633, samples [0.49, 0.48, 0.42])
    r117 | T50 | 'description field' vs 'detail' | undecided | leans distinct_concept (p=0.45, samples [0.46, 0.46, 0.43])
    r118 | T50 | 'description field' vs 'experience' | undecided | leans distinct_concept (p=0.3733, samples [0.38, 0.36, 0.38])
    r119 | T51 | 'description field' vs 'profile detail' | undecided | leans distinct_concept (p=0.3533, samples [0.36, 0.34, 0.36])
    r120 | T51 | 'description field' vs 'way' | undecided | leans distinct_concept (p=0.37, samples [0.35, 0.39, 0.37])
    r121 | T52 | 'individual' vs 'priority applicant' | undecided | leans distinct_concept (p=0.3667, samples [0.35, 0.4, 0.35])
    r122 | T53 | 'priority' vs 'priority applicant' | undecided | leans distinct_concept (p=0.41, samples [0.4, 0.4, 0.43])
    r123 | T53 | 'priority applicant' vs 'recipient' | undecided | leans distinct_concept (p=0.48, samples [0.51, 0.46, 0.47])
    r124 | T54 | 'account' vs 'document issuance' | undecided | leans synonym (p=0.6067, samples [0.61, 0.58, 0.63])
    r125 | T55 | 'certificate' vs 'document issuance' | undecided | leans distinct_concept (p=0.4367, samples [0.46, 0.43, 0.42])
    r126 | T56 | 'document' vs 'document issuance' | undecided | leans distinct_concept (p=0.4833, samples [0.5, 0.5, 0.45])
    r127 | T56 | 'document' vs 'documentation' | undecided | leans distinct_concept (p=0.4067, samples [0.39, 0.42, 0.41])
    r128 | T57 | 'documentation' vs 'documentation requirement' | undecided | leans synonym (p=0.64, samples [0.63, 0.65, 0.64])
    r129 | T58 | 'documentation' vs 'requirement' | undecided | leans distinct_concept (p=0.35, samples [0.35, 0.36, 0.34])
    r130 | T59 | 'link' vs 'mapping' | undecided | leans distinct_concept (p=0.4067, samples [0.42, 0.38, 0.42])
    r131 | T60 | 'information' vs 'system report' | undecided | leans synonym (p=0.6467, samples [0.67, 0.65, 0.62])
    r132 | T61 | 'process' vs 'process communication' | undecided | leans distinct_concept (p=0.4067, samples [0.43, 0.39, 0.4])
    r133 | T62 | 'change' vs 'update' | undecided | leans distinct_concept (p=0.47, samples [0.46, 0.46, 0.49])
    r134 | T63 | 'conversion' vs 'format' | undecided | leans synonym (p=0.5233, samples [0.53, 0.52, 0.52])
    r135 | T64 | 'dataset' vs 'file' | undecided | leans distinct_concept (p=0.3633, samples [0.37, 0.35, 0.37])
    r136 | T64 | 'deposit' vs 'deposit file' | undecided | leans distinct_concept (p=0.48, samples [0.51, 0.46, 0.47])
    r137 | T65 | 'format' vs 'format conversion' | undecided | leans synonym (p=0.5067, samples [0.51, 0.5, 0.51])
    r138 | T66 | 'system' vs 'user interface' | undecided | leans synonym (p=0.55, samples [0.54, 0.55, 0.56])
    r139 | T66 | 'system' vs 'web interface' | undecided | leans distinct_concept (p=0.41, samples [0.41, 0.37, 0.45])
    r140 | T67 | 'jobseeker' vs 'jobseeker register' | undecided | leans distinct_concept (p=0.43, samples [0.46, 0.42, 0.41])
    
    ## TEXTS
    
    ### T1
    feature:
      title: Emergency Dispatch System
    background:
      B1 Given the dispatch system is operational
    scenario:
      title: Nearest available unit is assigned to a dispatched incident
      kind: Scenario
      steps:
        S1 Given an incident has been dispatched
        S2 And multiple units are available at varying distances from the incident location
        S3 When the system assigns a unit to the incident
        S4 Then the nearest available unit shall be assigned to the incident
    
    ### T2
    feature:
      title: Emergency Dispatch System
    background:
      B1 Given the dispatch system is operational
    scenario:
      title: Prevent assigning a unit already committed to another incident
      kind: Scenario
      steps:
        S1 Given a unit is currently committed to an incident
        S2 When a dispatcher attempts to assign that unit to a different incident
        S3 Then the assignment shall be rejected
        S4 And the unit shall remain assigned only to its original incident
    
    ### T3
    feature:
      title: Emergency Dispatch System
    background:
      B1 Given the dispatch system is operational
    scenario:
      title: Record the timeline of status changes for an incident
      kind: Scenario
      steps:
        S1 Given an incident exists in the system
        S2 When the incident undergoes one or more status changes
        S3 Then each status change shall be recorded with its corresponding timestamp
        S4 And the recorded timeline shall reflect the full sequence of status changes for the incident
    
    ### T4
    feature:
      title: Emergency Dispatch System
    background:
      B1 Given the dispatch system is operational
    scenario:
      title: Escalate an incident that remains unassigned beyond the threshold time
      kind: Scenario
      steps:
        S1 Given an incident has been created and remains unassigned
        S2 When the elapsed time since creation exceeds the defined escalation threshold
        S3 Then the incident shall be escalated
    
    ### T5
    feature:
      title: Emergency Dispatch System
    background:
      B1 Given the dispatch system is operational
    scenario:
      title: Incident is not escalated when assigned within the threshold time
      kind: Scenario
      steps:
        S1 Given an incident has been created
        S2 When a unit is assigned to the incident before the escalation threshold is reached
        S3 Then the incident shall not be escalated
    
    ### T6
    feature:
      title: Site member profile and certification applications
    scenario:
      title: Site member describes themselves in a semi-structured way
      kind: Scenario
      steps:
        S1 Given I am a site member
        S2 When I complete the semi-structured description fields on my profile page
        S3 Then my description is saved to my profile page
        S4 And other members can view my description on my page
    
    ### T7
    feature:
      title: Site member profile and certification applications
    scenario:
      title: Practitioner adds additional profile details
      kind: Scenario
      steps:
        S1 Given I am a certified Practitioner
        S2 When I add additional details about my experience to my profile page
        S3 Then the additional details are saved to my profile page
        S4 And other members can view my experience details on my page
    
    ### T8
    feature:
      title: Site member profile and certification applications
    scenario:
      title: Site member applies to become a Certified Scrum Trainer
      kind: Scenario
      steps:
        S1 Given I am a site member
        S2 When I fill out and submit the Certified Scrum Trainer application
        S3 Then my application to become a Certified Scrum Trainer is recorded
    
    ### T9
    feature:
      title: Site member profile and certification applications
    scenario:
      title: Trainer adds additional profile details
      kind: Scenario
      steps:
        S1 Given I am a certified Trainer
        S2 When I add additional details about myself to my profile page
        S3 Then the additional details are saved to my profile page
        S4 And other members can view my trainer details on my page
    
    ### T10
    feature:
      title: Site member profile and certification applications
    scenario_A:
      title: Site member applies to become a Certified Scrum Practitioner
      kind: Scenario
      steps:
        S1 Given I am a site member
        S2 When I fill out and submit the Certified Scrum Practitioner application
        S3 Then my application to become a Certified Scrum Practitioner is recorded
    scenario_B:
      title: Site member applies to become a Certified Scrum Trainer
      kind: Scenario
      steps:
        S1 Given I am a site member
        S2 When I fill out and submit the Certified Scrum Trainer application
        S3 Then my application to become a Certified Scrum Trainer is recorded
    
    ### T11
    feature:
      title: Public Housing Application Management
      description: As a housing authority, I want to manage housing applications
      so that eligible applicants can be placed on a waiting list and offered housing units fairly.
    scenario:
      title: Submitting a new housing application
      kind: Scenario
      steps:
        S1 Given an individual is not on the housing waiting list
        S2 When they apply for housing with their household details
        S3 Then their application should be successfully submitted for processing
    
    ### T12
    feature:
      title: Public Housing Application Management
      description: As a housing authority, I want to manage housing applications
      so that eligible applicants can be placed on a waiting list and offered housing units fairly.
    scenario:
      title: Placing an eligible applicant on the waiting list
      kind: Scenario
      steps:
        S1 Given an applicant has submitted an application with details that meet eligibility criteria
        S2 When their application is processed
        S3 Then they should be placed on the waiting list according to their calculated priority
    
    ### T13
    feature:
      title: Public Housing Application Management
      description: As a housing authority, I want to manage housing applications
      so that eligible applicants can be placed on a waiting list and offered housing units fairly.
    scenario:
      title: Attempting to submit a duplicate application
      kind: Scenario
      steps:
        S1 Given an applicant already has an active application on the waiting list
        S2 When they attempt to submit a new application
        S3 Then the system should reject the new application
        S4 And notify them that they already have an active application
    
    ### T14
    feature:
      title: Public Housing Application Management
      description: As a housing authority, I want to manage housing applications
      so that eligible applicants can be placed on a waiting list and offered housing units fairly.
    scenario:
      title: Applicant accepts a housing offer
      kind: Scenario
      steps:
        S1 Given an applicant has been offered a housing unit
        S2 When they formally accept the offer
        S3 Then their acceptance should be recorded against their application
        S4 And their application should be considered fulfilled and removed from the active waiting list
    
    ### T15
    feature:
      title: Public Housing Application Management
      description: As a housing authority, I want to manage housing applications
      so that eligible applicants can be placed on a waiting list and offered housing units fairly.
    scenario:
      title: Applicant refuses a housing offer
      kind: Scenario
      steps:
        S1 Given an applicant has been offered a housing unit
        S2 When they formally refuse the offer
        S3 Then their refusal should be recorded against their application
        S4 And the system should proceed to offer the unit to the next applicant on the waiting list
    
    ### T16
    feature:
      title: Contract Notice Publication and Criteria Specification
    scenario:
      title: Publishing a contract notice with criteria
      kind: Scenario
      steps:
        S1 Given a contracting authority is preparing to publish a contract notice
        S2 When the contract notice is published
        S3 Then it shall include the selection, qualification, and non-exclusion criteria
    
    ### T17
    feature:
      title: Contract Notice Publication and Criteria Specification
    scenario:
      title: Specifying documentation or criteria for economic operators
      kind: Scenario
      steps:
        S1 Given a contracting authority is defining requirements for economic operators
        S2 When specifying the requirements
        S3 Then the authority must either specify the documentation to be submitted by the economic operator
        S4 And the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator
    
    ### T18
    feature:
      title: Contract Notice Publication and Criteria Specification
    scenario:
      title: Consistency with directive 2004/18/EC
      kind: Scenario
      steps:
        S1 Given a contracting authority is setting criteria for economic operators
        S2 When defining the criteria
        S3 Then the criteria must be consistent with directive 2004/18/EC, Article 45
    
    ### T19
    feature:
      title: Contract Notice Publication and Criteria Specification
    scenario:
      title: Consideration of document issuance by countries
      kind: Scenario
      steps:
        S1 Given a contracting authority is specifying documentation requirements
        S2 When considering the issuance of documents or certificates
        S3 Then it must be taken into account that some countries do not issue such documents or certificates
    
    ### T20
    feature:
      title: Contract Notice Publication and Criteria Specification
    scenario:
      title: Mapping evidences to criteria
      kind: Scenario
      steps:
        S1 Given a contracting authority has defined criteria and evidences
        S2 When linking individual evidences to criteria
        S3 Then the link between individual evidences and the respective criteria must be precisely indicated and mapped
        S4 And this mapping should support economic operators in their activity
    
    ### T21
    feature:
      title: Interface-Mediated Communication with Thermostats and Units
    scenario:
      title: System provides operational reports to the supervisor
      kind: Scenario
      steps:
        S1 Given the THEMAS system is operational
        S2 When the supervisor requests a system report
        S3 Then the system shall provide a report containing information needed to run the system efficiently
    
    ### T22
    feature:
      title: Interface-Mediated Communication with Thermostats and Units
    scenario:
      title: Thermostat exposes only temperature values and settings
      kind: Scenario
      steps:
        S1 Given a thermostat is connected to the THEMAS system
        S2 When the system queries the thermostat for data
        S3 Then the thermostat shall only provide temperature values and temperature settings
        S4 And the thermostat shall not provide any other type of data
    
    ### T23
    feature:
      title: Interface-Mediated Communication with Thermostats and Units
    scenario:
      title: No confirmation signal is available after sending a control signal
      kind: Scenario
      steps:
        S1 Given a signal is sent to a heating or cooling unit
        S2 When the THEMAS system attempts to determine whether the unit realized the signal
        S3 Then no signal shall be available to confirm that the unit realized the sent signal
    
    ### T24
    feature:
      title: Interface-Mediated Communication with Thermostats and Units
    scenario:
      title: THEMAS system runs on Microsoft Windows NT
      kind: Scenario
      steps:
        S1 Given the THEMAS system is deployed
        S2 When the system is installed and executed
        S3 Then the system shall run on the Microsoft Windows NT operating system
    
    ### T25
    feature:
      title: Interface-Mediated Communication with Thermostats and Units
    scenario:
      title: Internal process communications operate on Windows NT
      kind: Scenario
      steps:
        S1 Given the THEMAS system is deployed
        S2 When internal processes communicate with each other
        S3 Then all internal process communications shall operate on the Microsoft Windows NT operating system
    
    ### T26
    feature:
      title: Interface-Mediated Communication with Thermostats and Units
    scenario:
      title: Communication with thermostats occurs through the interface
      kind: Scenario
      steps:
        S1 Given a thermostat is connected to the THEMAS system
        S2 When the THEMAS system communicates with the thermostat
        S3 Then the communication shall occur through the interface to the thermostat
    
    ### T27
    feature:
      title: Interface-Mediated Communication with Thermostats and Units
    scenario:
      title: Communication with heating and cooling units occurs through the interface
      kind: Scenario
      steps:
        S1 Given a heating or cooling unit is connected to the THEMAS system
        S2 When the THEMAS system communicates with the heating or cooling unit
        S3 Then the communication shall occur through the interface to the heating or cooling unit
    
    ### T28
    feature:
      title: Accessing and Sharing Repository Content
    background:
      B1 Given the repository contains research materials
    scenario:
      title: Accessing a collection within the repository
      kind: Scenario
      steps:
        S1 Given I am a faculty member
        S2 When I search for a collection within the repository
        S3 Then I can access the collection and its contents
    
    ### T29
    feature:
      title: Accessing and Sharing Repository Content
    background:
      B1 Given the repository contains research materials
    scenario:
      title: Directing students to an item within the repository
      kind: Scenario
      steps:
        S1 Given I am a faculty member
        S2 And I have found an item within the repository
        S3 When I share the link to the item with my students
        S4 Then my students can access the item
    
    ### T30
    feature:
      title: Accessing and Sharing Repository Content
    background:
      B1 Given the repository contains research materials
    scenario:
      title: Uploading data to the repository and associating it with a publication
      kind: Scenario
      steps:
        S1 Given I am a Cornell faculty member
        S2 And I have a publication and associated data
        S3 When I upload the data to the repository and associate it with the publication
        S4 Then the data is attributed to me along with the publication
    
    ### T31
    feature:
      title: Accessing and Sharing Repository Content
    background:
      B1 Given the repository contains research materials
    scenario:
      title: Selecting reports and datasets for email notifications
      kind: Scenario
      steps:
        S1 Given I am a patron
        S2 And I have selected reports and datasets to be notified about
        S3 When new versions of the selected reports and datasets are available
        S4 Then I receive an email notification about the new versions
    
    ### T32
    feature:
      title: Accessing and Sharing Repository Content
    background:
      B1 Given the repository contains research materials
    scenario:
      title: Deselecting reports and datasets for email notifications
      kind: Scenario
      steps:
        S1 Given I am a patron
        S2 And I have previously selected reports and datasets to be notified about
        S3 When I deselect the reports and datasets
        S4 Then I no longer receive email notifications about new versions
    
    ### T33
    feature:
      title: 2010 Blitdraft function access and user administration
    scenario:
      title: User views the hyperlinks and descriptions specified in the related UIS
      kind: Scenario
      steps:
        S1 Given the related UIS specifies hyperlinks and descriptions for available functions
        S2 When the user views the available functions
        S3 Then the system displays all hyperlinks specified in the related UIS
        S4 And the system displays the description for each hyperlink specified in the related UIS
    
    ### T34
    feature:
      title: 2010 Blitdraft function access and user administration
    scenario:
      title: User chooses a function by clicking its hyperlink
      kind: Scenario
      steps:
        S1 Given the related UIS specifies a hyperlink for a function
        S2 And the system is displaying that hyperlink
        S3 When the user clicks the hyperlink
        S4 Then the system displays the operational page specified for that function
    
    ### T35
    feature:
      title: 2010 Blitdraft function access and user administration
    scenario:
      title: Admin creates a new user and assigns specified roles
      kind: Scenario
      steps:
        S1 Given a user has admin privileges
        S2 And the new user is not found in the Blitdraft system
        S3 When the admin creates the new user with specified role(s)
        S4 Then the system adds the new user
        S5 And the system associates the new user with the specified role(s)
    
    ### T36
    feature:
      title: 2010 Blitdraft function access and user administration
    scenario:
      title: Admin attempts to create a user that already exists
      kind: Scenario
      steps:
        S1 Given a user has admin privileges
        S2 And the new user is found in the Blitdraft system
        S3 When the admin attempts to create the new user
        S4 Then the system displays an error message
    
    ### T37
    feature:
      title: Dataset Deposit and Management
    background:
      B1 Given the depositor is logged into the web interface
    scenario:
      title: Deposit datasets through a simple web interface
      kind: Scenario
      steps:
        S1 When the depositor selects the option to deposit a dataset
        S2 And the depositor uploads the dataset files
        S3 Then the dataset should be successfully deposited
        S4 And the depositor should receive a confirmation of the deposit
    
    ### T38
    feature:
      title: Dataset Deposit and Management
    background:
      B1 Given the depositor is logged into the web interface
    scenario:
      title: Maintain datasets through the web interface
      kind: Scenario
      steps:
        S1 When the depositor accesses their deposited datasets
        S2 And the depositor makes changes to a dataset
        S3 Then the changes should be saved successfully
        S4 And the depositor should receive a confirmation of the update
    
    ### T39
    feature:
      title: Dataset Deposit and Management
    background:
      B1 Given the depositor is logged into the web interface
    scenario:
      title: Familiar user interface for depositors
      kind: Scenario
      steps:
        S1 Given the depositor is using the web interface
        S2 Then the interface should be consistent with other University systems
    
    ### T40
    feature:
      title: Dataset Deposit and Management
    background:
      B1 Given the depositor is logged into the web interface
    scenario:
      title: Deposit datasets through Pure
      kind: Scenario
      steps:
        S1 When the depositor chooses to deposit a dataset through Pure
        S2 And the depositor uploads the dataset files
        S3 Then the dataset should be successfully deposited in Pure
        S4 And the depositor should receive a confirmation of the deposit
    
    ### T41
    feature:
      title: Dataset Deposit and Management
    background:
      B1 Given the depositor is logged into the web interface
    scenario:
      title: Deposit datasets through Virtual Research Environments
      kind: Scenario
      steps:
        S1 When the depositor uses a Virtual Research Environment to deposit a dataset
        S2 And the depositor uploads the dataset files
        S3 Then the dataset should be successfully deposited
        S4 And the depositor should receive a confirmation of the deposit
    
    ### T42
    feature:
      title: Dataset Deposit and Management
    background:
      B1 Given the depositor is logged into the web interface
    scenario:
      title: Deposit files without format conversion
      kind: Scenario
      steps:
        S1 When the depositor uploads files in their original format
        S2 Then the files should be accepted for deposit without requiring conversion
        S3 And the depositor should receive a confirmation of the deposit
    
    ### T43
    feature:
      title: Employment Services Centre
    scenario:
      title: Jobseeker registers and uploads a curriculum vitae
      kind: Scenario
      steps:
        S1 Given an unregistered jobseeker
        S2 When the jobseeker registers with declared skills:
            | skill |
            | Java |
            | SQL |
        S3 And the jobseeker uploads curriculum vitae "cv.pdf"
        S4 Then the jobseeker is registered
        S5 And curriculum vitae "cv.pdf" is associated with the jobseeker
    
    ### T44
    feature:
      title: Employment Services Centre
    scenario:
      title: Jobseeker registers and uploads a curriculum vitae
      kind: Scenario
      steps:
        S1 Given an unregistered jobseeker
        S2 When the jobseeker registers with declared skills:
            | skill |
            | Java |
            | SQL |
        S3 And the jobseeker uploads curriculum vitae ⟨value⟩
        S4 Then the jobseeker is registered
        S5 And curriculum vitae ⟨value⟩ is associated with the jobseeker
    
    ### T45
    feature:
      title: Employment Services Centre
    scenario:
      title: Employer posts a vacancy with required skills
      kind: Scenario
      steps:
        S1 Given a registered employer
        S2 When the employer posts a vacancy "Software Developer" with required skills:
            | skill |
            | Java |
            | SQL |
        S3 Then the vacancy "Software Developer" is available
        S4 And the vacancy has the required skills:
            | skill |
            | Java |
            | SQL |
    
    ### T46
    feature:
      title: Employment Services Centre
    scenario:
      title: Employer posts a vacancy with required skills
      kind: Scenario
      steps:
        S1 Given a registered employer
        S2 When the employer posts a vacancy ⟨value⟩ with required skills:
            | skill |
            | Java |
            | SQL |
        S3 Then the vacancy ⟨value⟩ is available
        S4 And the vacancy has the required skills:
            | skill |
            | Java |
            | SQL |
    
    ### T47
    feature:
      title: Employment Services Centre
    scenario:
      title: Jobseeker is matched to a vacancy based on declared skills
      kind: Scenario
      steps:
        S1 Given a registered jobseeker with declared skills:
            | skill |
            | Java |
            | SQL |
        S2 And a vacancy ⟨value⟩ with required skills:
            | skill |
            | Java |
            | SQL |
        S3 When vacancy matching is performed
        S4 Then the jobseeker is matched to the vacancy ⟨value⟩
    
    ### T48
    feature:
      title: Employment Services Centre
    scenario:
      title: Jobseeker is matched to a vacancy based on declared skills
      kind: Scenario
      steps:
        S1 Given a registered jobseeker with declared skills:
            | skill |
            | Java |
            | SQL |
        S2 And a vacancy "Software Developer" with required skills:
            | skill |
            | Java |
            | SQL |
        S3 When vacancy matching is performed
        S4 Then the jobseeker is matched to the vacancy "Software Developer"
    
    ### T49
    feature:
      title: Employment Services Centre
    scenario:
      title: Employer is notified when a new application is received
      kind: Scenario
      steps:
        S1 Given a registered employer posted the vacancy "Software Developer"
        S2 And a registered jobseeker is matched to the vacancy "Software Developer"
        S3 When the jobseeker applies to the matched vacancy "Software Developer"
        S4 Then the employer is notified that a new application was received for the vacancy "Software Developer"
    
    ### T50
    steps_using_each_term:
      application:
        I fill out and submit the Certified Scrum Practitioner application
        my application to become a Certified Scrum Practitioner is recorded
        I fill out and submit the Certified Scrum Trainer application
        my application to become a Certified Scrum Trainer is recorded
      description:
        my description is saved to my profile page
        other members can view my description on my page
      description field:
        I complete the semi-structured description fields on my profile page
      detail:
        I add additional details about my experience to my profile page
        the additional details are saved to my profile page
        I add additional details about myself to my profile page
        other members can view my trainer details on my page
      experience:
        I add additional details about my experience to my profile page
      experience detail:
        other members can view my experience details on my page
      practitioner:
        Practitioner adds additional profile details
        I am a certified Practitioner
      profile detail:
        Practitioner adds additional profile details
        Trainer adds additional profile details
      site member:
        Site member describes themselves in a semi-structured way
        I am a site member
        Site member applies to become a Certified Scrum Practitioner
        Site member applies to become a Certified Scrum Trainer
      trainer:
        Trainer adds additional profile details
        I am a certified Trainer
      way:
        Site member describes themselves in a semi-structured way
    
    ### T51
    steps_using_each_term:
      description field:
        I complete the semi-structured description fields on my profile page
      detail:
        I add additional details about my experience to my profile page
        the additional details are saved to my profile page
        I add additional details about myself to my profile page
        other members can view my trainer details on my page
      experience detail:
        other members can view my experience details on my page
      member:
        other members can view my description on my page
        other members can view my experience details on my page
        other members can view my trainer details on my page
      page:
        other members can view my description on my page
        other members can view my experience details on my page
        other members can view my trainer details on my page
      practitioner:
        Practitioner adds additional profile details
        I am a certified Practitioner
      profile detail:
        Practitioner adds additional profile details
        Trainer adds additional profile details
      site member:
        Site member describes themselves in a semi-structured way
        I am a site member
        Site member applies to become a Certified Scrum Practitioner
        Site member applies to become a Certified Scrum Trainer
      trainer:
        Trainer adds additional profile details
        I am a certified Trainer
      way:
        Site member describes themselves in a semi-structured way
    
    ### T52
    steps_using_each_term:
      housing waiting list:
        an individual is not on the housing waiting list
      individual:
        an individual is not on the housing waiting list
      offer:
        an offer should be made to the applicant with the highest priority
        they formally accept the offer
        they formally refuse the offer
      priority:
        they should be placed on the waiting list according to their calculated priority
        an offer should be made to the applicant with the highest priority
      priority applicant:
        Offering a unit to the highest-priority applicant
      processing:
        their application should be successfully submitted for processing
      recipient:
        the system searches for a recipient for the available unit
      refusal:
        their refusal should be recorded against their application
      system:
        the system should reject the new application
        the system searches for a recipient for the available unit
        the system should proceed to offer the unit to the next applicant on the waiting list
      unit:
        Offering a unit to the highest-priority applicant
        the system searches for a recipient for the available unit
        the system should proceed to offer the unit to the next applicant on the waiting list
    
    ### T53
    steps_using_each_term:
      priority:
        they should be placed on the waiting list according to their calculated priority
        an offer should be made to the applicant with the highest priority
      priority applicant:
        Offering a unit to the highest-priority applicant
      processing:
        their application should be successfully submitted for processing
      recipient:
        the system searches for a recipient for the available unit
      refusal:
        their refusal should be recorded against their application
      system:
        the system should reject the new application
        the system searches for a recipient for the available unit
        the system should proceed to offer the unit to the next applicant on the waiting list
      unit:
        Offering a unit to the highest-priority applicant
        the system searches for a recipient for the available unit
        the system should proceed to offer the unit to the next applicant on the waiting list
      waiting list:
        Placing an eligible applicant on the waiting list
        they should be placed on the waiting list according to their calculated priority
        an applicant already has an active application on the waiting list
        there are multiple eligible applicants on the waiting list
    
    ### T54
    steps_using_each_term:
      account:
        it must be taken into account that some countries do not issue such documents or certificates
      activity:
        this mapping should support economic operators in their activity
      authority:
        the authority must either specify the documentation to be submitted by the economic operator
      consideration:
        Consideration of document issuance by countries
      consistency:
        Consistency with directive 2004/18/EC
      contract notice:
        Publishing a contract notice with criteria
        a contracting authority is preparing to publish a contract notice
        the contract notice is published
      contracting authority:
        a contracting authority is preparing to publish a contract notice
        a contracting authority is defining requirements for economic operators
        a contracting authority is setting criteria for economic operators
        a contracting authority is specifying documentation requirements
      criterion:
        Publishing a contract notice with criteria
        it shall include the selection, qualification, and non-exclusion criteria
        Specifying documentation or criteria for economic operators
        the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator
      document issuance:
        Consideration of document issuance by countries
      documentation:
        Specifying documentation or criteria for economic operators
        the authority must either specify the documentation to be submitted by the economic operator
      documentation requirement:
        a contracting authority is specifying documentation requirements
      evidence:
        a contracting authority has defined criteria and evidences
        linking individual evidences to criteria
        the link between individual evidences and the respective criteria must be precisely indicated and mapped
      exclusion:
        the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator
    
    ### T55
    steps_using_each_term:
      certificate:
        considering the issuance of documents or certificates
        it must be taken into account that some countries do not issue such documents or certificates
      consideration:
        Consideration of document issuance by countries
      consistency:
        Consistency with directive 2004/18/EC
      document issuance:
        Consideration of document issuance by countries
      documentation:
        Specifying documentation or criteria for economic operators
        the authority must either specify the documentation to be submitted by the economic operator
      documentation requirement:
        a contracting authority is specifying documentation requirements
      evidence:
        a contracting authority has defined criteria and evidences
        linking individual evidences to criteria
        the link between individual evidences and the respective criteria must be precisely indicated and mapped
      exclusion:
        the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator
      link:
        the link between individual evidences and the respective criteria must be precisely indicated and mapped
      mapping:
        Mapping evidences to criteria
        this mapping should support economic operators in their activity
      operator:
        Specifying documentation or criteria for economic operators
        a contracting authority is defining requirements for economic operators
        the authority must either specify the documentation to be submitted by the economic operator
        the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator
      qualification:
        it shall include the selection, qualification, and non-exclusion criteria
      requirement:
        a contracting authority is defining requirements for economic operators
        specifying the requirements
      selection:
        it shall include the selection, qualification, and non-exclusion criteria
        the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator
    
    ### T56
    steps_using_each_term:
      criterion:
        Publishing a contract notice with criteria
        it shall include the selection, qualification, and non-exclusion criteria
        Specifying documentation or criteria for economic operators
        the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator
      document:
        considering the issuance of documents or certificates
        it must be taken into account that some countries do not issue such documents or certificates
      document issuance:
        Consideration of document issuance by countries
      documentation:
        Specifying documentation or criteria for economic operators
        the authority must either specify the documentation to be submitted by the economic operator
      documentation requirement:
        a contracting authority is specifying documentation requirements
      evidence:
        a contracting authority has defined criteria and evidences
        linking individual evidences to criteria
        the link between individual evidences and the respective criteria must be precisely indicated and mapped
      exclusion:
        the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator
      link:
        the link between individual evidences and the respective criteria must be precisely indicated and mapped
      mapping:
        Mapping evidences to criteria
        this mapping should support economic operators in their activity
      operator:
        Specifying documentation or criteria for economic operators
        a contracting authority is defining requirements for economic operators
        the authority must either specify the documentation to be submitted by the economic operator
        the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator
      qualification:
        it shall include the selection, qualification, and non-exclusion criteria
      requirement:
        a contracting authority is defining requirements for economic operators
        specifying the requirements
      selection:
        it shall include the selection, qualification, and non-exclusion criteria
        the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator
    
    ### T57
    steps_using_each_term:
      document issuance:
        Consideration of document issuance by countries
      documentation:
        Specifying documentation or criteria for economic operators
        the authority must either specify the documentation to be submitted by the economic operator
      documentation requirement:
        a contracting authority is specifying documentation requirements
      evidence:
        a contracting authority has defined criteria and evidences
        linking individual evidences to criteria
        the link between individual evidences and the respective criteria must be precisely indicated and mapped
      exclusion:
        the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator
      link:
        the link between individual evidences and the respective criteria must be precisely indicated and mapped
      mapping:
        Mapping evidences to criteria
        this mapping should support economic operators in their activity
      operator:
        Specifying documentation or criteria for economic operators
        a contracting authority is defining requirements for economic operators
        the authority must either specify the documentation to be submitted by the economic operator
        the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator
      qualification:
        it shall include the selection, qualification, and non-exclusion criteria
      requirement:
        a contracting authority is defining requirements for economic operators
        specifying the requirements
      selection:
        it shall include the selection, qualification, and non-exclusion criteria
        the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator
    
    ### T58
    steps_using_each_term:
      documentation:
        Specifying documentation or criteria for economic operators
        the authority must either specify the documentation to be submitted by the economic operator
      documentation requirement:
        a contracting authority is specifying documentation requirements
      evidence:
        a contracting authority has defined criteria and evidences
        linking individual evidences to criteria
        the link between individual evidences and the respective criteria must be precisely indicated and mapped
      exclusion:
        the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator
      issuance:
        considering the issuance of documents or certificates
      link:
        the link between individual evidences and the respective criteria must be precisely indicated and mapped
      mapping:
        Mapping evidences to criteria
        this mapping should support economic operators in their activity
      qualification:
        it shall include the selection, qualification, and non-exclusion criteria
      requirement:
        a contracting authority is defining requirements for economic operators
        specifying the requirements
      selection:
        it shall include the selection, qualification, and non-exclusion criteria
        the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator
    
    ### T59
    steps_using_each_term:
      exclusion:
        the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator
      issuance:
        considering the issuance of documents or certificates
      link:
        the link between individual evidences and the respective criteria must be precisely indicated and mapped
      mapping:
        Mapping evidences to criteria
        this mapping should support economic operators in their activity
      operator:
        Specifying documentation or criteria for economic operators
        a contracting authority is defining requirements for economic operators
        the authority must either specify the documentation to be submitted by the economic operator
        the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator
      qualification:
        it shall include the selection, qualification, and non-exclusion criteria
      requirement:
        a contracting authority is defining requirements for economic operators
        specifying the requirements
      selection:
        it shall include the selection, qualification, and non-exclusion criteria
        the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator
    
    ### T60
    steps_using_each_term:
      information:
        the system shall provide a report containing information needed to run the system efficiently
      interface:
        Communication with thermostats occurs through the interface
        the communication shall occur through the interface to the thermostat
        Communication with heating and cooling units occurs through the interface
        the communication shall occur through the interface to the heating or cooling unit
      operating system:
        the system shall run on the Microsoft Windows NT operating system
        all internal process communications shall operate on the Microsoft Windows NT operating system
      process:
        internal processes communicate with each other
      process communication:
        Internal process communications operate on Windows NT
        all internal process communications shall operate on the Microsoft Windows NT operating system
      setting:
        Thermostat exposes only temperature values and settings
      signal:
        a signal is sent to a heating or cooling unit
        the THEMAS system attempts to determine whether the unit realized the signal
        no signal shall be available to confirm that the unit realized the sent signal
      supervisor:
        System provides operational reports to the supervisor
        the supervisor requests a system report
      system report:
        the supervisor requests a system report
      temperature setting:
        the thermostat shall only provide temperature values and temperature settings
      temperature value:
        Thermostat exposes only temperature values and settings
        the thermostat shall only provide temperature values and temperature settings
      thermostat:
        a thermostat is connected to the THEMAS system
        the system queries the thermostat for data
        the thermostat shall only provide temperature values and temperature settings
        the thermostat shall not provide any other type of data
      type:
        the thermostat shall not provide any other type of data
    
    ### T61
    steps_using_each_term:
      process:
        internal processes communicate with each other
      process communication:
        Internal process communications operate on Windows NT
        all internal process communications shall operate on the Microsoft Windows NT operating system
      report:
        System provides operational reports to the supervisor
        the system shall provide a report containing information needed to run the system efficiently
      setting:
        Thermostat exposes only temperature values and settings
      signal:
        a signal is sent to a heating or cooling unit
        the THEMAS system attempts to determine whether the unit realized the signal
        no signal shall be available to confirm that the unit realized the sent signal
      supervisor:
        System provides operational reports to the supervisor
        the supervisor requests a system report
      system:
        System provides operational reports to the supervisor
        the THEMAS system is operational
        the system shall provide a report containing information needed to run the system efficiently
        a thermostat is connected to the THEMAS system
      system report:
        the supervisor requests a system report
      temperature setting:
        the thermostat shall only provide temperature values and temperature settings
      temperature value:
        Thermostat exposes only temperature values and settings
        the thermostat shall only provide temperature values and temperature settings
      thermostat:
        a thermostat is connected to the THEMAS system
        the system queries the thermostat for data
        the thermostat shall only provide temperature values and temperature settings
        the thermostat shall not provide any other type of data
      type:
        the thermostat shall not provide any other type of data
      unit:
        a signal is sent to a heating or cooling unit
        the THEMAS system attempts to determine whether the unit realized the signal
        no signal shall be available to confirm that the unit realized the sent signal
        Communication with heating and cooling units occurs through the interface
    
    ### T62
    steps_using_each_term:
      change:
        the depositor makes changes to a dataset
        the changes should be saved successfully
      confirmation:
        the depositor should receive a confirmation of the deposit
        the depositor should receive a confirmation of the update
      conversion:
        the files should be accepted for deposit without requiring conversion
      deposit:
        the depositor should receive a confirmation of the deposit
        the files should be accepted for deposit without requiring conversion
      deposit dataset:
        Deposit datasets through a simple web interface
        Deposit datasets through Pure
        Deposit datasets through Virtual Research Environments
      deposit file:
        Deposit files without format conversion
      file:
        the depositor uploads the dataset files
        the depositor uploads files in their original format
        the files should be accepted for deposit without requiring conversion
      format:
        the depositor uploads files in their original format
      format conversion:
        Deposit files without format conversion
      interface:
        the interface should be consistent with other University systems
      option:
        the depositor selects the option to deposit a dataset
      system:
        the interface should be consistent with other University systems
      update:
        the depositor should receive a confirmation of the update
    
    ### T63
    steps_using_each_term:
      confirmation:
        the depositor should receive a confirmation of the deposit
        the depositor should receive a confirmation of the update
      conversion:
        the files should be accepted for deposit without requiring conversion
      dataset:
        the depositor selects the option to deposit a dataset
        the dataset should be successfully deposited
        Maintain datasets through the web interface
        the depositor accesses their deposited datasets
      deposit dataset:
        Deposit datasets through a simple web interface
        Deposit datasets through Pure
        Deposit datasets through Virtual Research Environments
      deposit file:
        Deposit files without format conversion
      depositor:
        the depositor is logged into the web interface
        the depositor selects the option to deposit a dataset
        the depositor uploads the dataset files
        the depositor should receive a confirmation of the deposit
      format:
        the depositor uploads files in their original format
      interface:
        the interface should be consistent with other University systems
      option:
        the depositor selects the option to deposit a dataset
      system:
        the interface should be consistent with other University systems
      update:
        the depositor should receive a confirmation of the update
      user interface:
        Familiar user interface for depositors
      web interface:
        the depositor is logged into the web interface
        Deposit datasets through a simple web interface
        Maintain datasets through the web interface
        the depositor is using the web interface
    
    ### T64
    steps_using_each_term:
      conversion:
        the files should be accepted for deposit without requiring conversion
      dataset:
        the depositor selects the option to deposit a dataset
        the dataset should be successfully deposited
        Maintain datasets through the web interface
        the depositor accesses their deposited datasets
      deposit:
        the depositor should receive a confirmation of the deposit
        the files should be accepted for deposit without requiring conversion
      deposit dataset:
        Deposit datasets through a simple web interface
        Deposit datasets through Pure
        Deposit datasets through Virtual Research Environments
      deposit file:
        Deposit files without format conversion
      file:
        the depositor uploads the dataset files
        the depositor uploads files in their original format
        the files should be accepted for deposit without requiring conversion
      format:
        the depositor uploads files in their original format
      format conversion:
        Deposit files without format conversion
      interface:
        the interface should be consistent with other University systems
      system:
        the interface should be consistent with other University systems
      update:
        the depositor should receive a confirmation of the update
      user interface:
        Familiar user interface for depositors
      web interface:
        the depositor is logged into the web interface
        Deposit datasets through a simple web interface
        Maintain datasets through the web interface
        the depositor is using the web interface
    
    ### T65
    steps_using_each_term:
      format:
        the depositor uploads files in their original format
      format conversion:
        Deposit files without format conversion
      interface:
        the interface should be consistent with other University systems
      option:
        the depositor selects the option to deposit a dataset
      system:
        the interface should be consistent with other University systems
      update:
        the depositor should receive a confirmation of the update
      user interface:
        Familiar user interface for depositors
      web interface:
        the depositor is logged into the web interface
        Deposit datasets through a simple web interface
        Maintain datasets through the web interface
        the depositor is using the web interface
    
    ### T66
    steps_using_each_term:
      format conversion:
        Deposit files without format conversion
      interface:
        the interface should be consistent with other University systems
      option:
        the depositor selects the option to deposit a dataset
      system:
        the interface should be consistent with other University systems
      update:
        the depositor should receive a confirmation of the update
      user interface:
        Familiar user interface for depositors
      web interface:
        the depositor is logged into the web interface
        Deposit datasets through a simple web interface
        Maintain datasets through the web interface
        the depositor is using the web interface
    
    ### T67
    steps_using_each_term:
      jobseeker:
        an unregistered jobseeker
        the jobseeker uploads curriculum vitae "cv.pdf"
        the jobseeker is registered
        curriculum vitae "cv.pdf" is associated with the jobseeker
      jobseeker register:
        Jobseeker registers and uploads a curriculum vitae
        the jobseeker registers with declared skills:
      skill:
        the jobseeker registers with declared skills:
        Employer posts a vacancy with required skills
        the employer posts a vacancy "Software Developer" with required skills:
        the vacancy has the required skills:
      vacancy:
        Employer posts a vacancy with required skills
        the employer posts a vacancy "Software Developer" with required skills:
        the vacancy "Software Developer" is available
        the vacancy has the required skills:
      vacancy matching:
        vacancy matching is performed
    ✓ • 0ms

## Assistant

Jev completed in about 50 seconds at a cost of $0.0858. One of 939 calls failed, but every item received a successful answer. I’ll now decide the 140 grouped items that Jev left uncertain, validate those decisions, and generate the reports.

## Activity

    $ sed -n '/^r66 /,/^### T28$/p' .qabage-work/packets/review.md
    r66 | T22 | step S4 | undecided | leans separate_result (p=0.6467, samples [0.66, 0.64, 0.64])
    r67 | T28 | step S3 | undecided | leans separate_result (p=0.5, samples [0.5, 0.5, 0.5])
    r68 | T35 | step S4 | undecided | leans separate_result (p=0.64, samples [0.66, 0.63, 0.63])
    r69 | T37/S3, T41/S3 | step | undecided | leans separate_result (p=0.54, samples [0.58, 0.52, 0.52])
    r70 | T38 | step S3 | undecided | leans separate_result (p=0.6033, samples [0.56, 0.61, 0.64])
    r71 | T40 | step S3 | undecided | leans separate_result (p=0.57, samples [0.5, 0.6, 0.61])
    r72 | T42 | step S2 | undecided | leans separate_result (p=0.58, samples [0.6, 0.56, 0.58])
    r73 | T45 | step S3 | undecided | leans separate_result (p=0.5367, samples [0.47, 0.56, 0.58])
    r74 | T45 | step S4 | undecided | leans same_result (p=0.4467, samples [0.46, 0.44, 0.44])
    
    ### ungrounded_reference
    r75 | T6 | 'my profile page' in step S2 | undecided | leans domain_knowledge (p=0.3633, samples [0.38, 0.35, 0.36])
    r76 | T7 | 'my experience' in step S2 | undecided | leans domain_knowledge (p=0.41, samples [0.41, 0.41, 0.41])
    r77 | T7 | 'my profile page' in step S2 | undecided | leans domain_knowledge (p=0.3733, samples [0.36, 0.38, 0.38])
    r78 | T9 | 'my profile page' in step S2 | undecided | leans domain_knowledge (p=0.4033, samples [0.4, 0.41, 0.4])
    r79 | T29 | 'the link' in step S3 | undecided | leans ungrounded (p=0.54, samples [0.56, 0.53, 0.53])
    r80 | T36 | 'the Blitdraft system' in step S2 | undecided | leans domain_knowledge (p=0.35, samples [0.35, 0.34, 0.36])
    r81 | T37 | 'the option' in step S1 | undecided | leans ungrounded (p=0.6233, samples [0.63, 0.63, 0.61])
    r82 | T42 | 'their original format' in step S1 | undecided | leans domain_knowledge (p=0.4, samples [0.4, 0.4, 0.4])
    
    ### duplicate
    r83 | T10 | scenarios A and B | undecided | leans different (p=0.4, samples [0.42, 0.43, 0.35])
    
    ### imperative
    r84 | T11 | step S2 | undecided | leans declarative (p=0.35, samples [0.37, 0.34, 0.34])
    r85 | T25 | step S3 | undecided | leans declarative (p=0.3833, samples [0.44, 0.38, 0.33])
    r86 | T37/S2, T40/S2, T41/S2 | step | undecided | leans imperative (p=0.6333, samples [0.65, 0.65, 0.6])
    r87 | T40 | step S1 | undecided | leans imperative (p=0.5567, samples [0.56, 0.56, 0.55])
    r88 | T41 | step S1 | undecided | leans declarative (p=0.47, samples [0.48, 0.48, 0.45])
    r89 | T42 | step S1 | undecided | leans imperative (p=0.5433, samples [0.56, 0.55, 0.52])
    
    ### unstated_starting_state
    r90 | T12 | step S3 | undecided | leans no_unstated_state (p=0.4033, samples [0.37, 0.43, 0.41])
    
    ### multi_purpose_events
    r91 | T14 | the scenario | undecided | leans single_purpose (p=0.3733, samples [0.35, 0.37, 0.4])
    r92 | T15 | the scenario | undecided | leans multi_purpose (p=0.5267, samples [0.55, 0.53, 0.5])
    r93 | T17 | the scenario | undecided | leans multi_purpose (p=0.5067, samples [0.52, 0.47, 0.53])
    r94 | T43 | the scenario | undecided | leans multi_purpose (p=0.5267, samples [0.5, 0.55, 0.53])
    
    ### purpose_unidentifiable
    r95 | T19 | the scenario | undecided | leans purpose_clear (p=0.4567, samples [0.45, 0.45, 0.47])
    r96 | T21 | the scenario | undecided | leans purpose_unclear (p=0.5767, samples [0.58, 0.56, 0.59])
    r97 | T39 | the scenario | undecided | leans purpose_clear (p=0.4033, samples [0.42, 0.39, 0.4])
    
    ### jargon
    r98 | T21 | step S1 | undecided | leans jargon (p=0.5533, samples [0.58, 0.54, 0.54])
    r99 | T22 | step S2 | undecided | leans no_jargon (p=0.4133, samples [0.42, 0.41, 0.41])
    r100 | T24 | step S1 | undecided | leans no_jargon (p=0.4933, samples [0.48, 0.5, 0.5])
    r101 | T24 | step S3 | undecided | leans no_jargon (p=0.42, samples [0.42, 0.42, 0.42])
    r102 | T25 | step S1 | undecided | leans jargon (p=0.64, samples [0.64, 0.64, 0.64])
    r103 | T25 | step S3 | undecided | leans no_jargon (p=0.48, samples [0.5, 0.46, 0.48])
    r104 | T26 | step S1 | undecided | leans no_jargon (p=0.48, samples [0.46, 0.49, 0.49])
    r105 | T26 | step S2 | undecided | leans no_jargon (p=0.4833, samples [0.48, 0.5, 0.47])
    r106 | T27 | step S1 | undecided | leans no_jargon (p=0.4633, samples [0.47, 0.45, 0.47])
    r107 | T27 | step S2 | undecided | leans no_jargon (p=0.48, samples [0.49, 0.46, 0.49])
    r108 | T44 | step S2 | undecided | leans no_jargon (p=0.38, samples [0.39, 0.42, 0.33])
    r109 | T46 | step S2 | undecided | leans no_jargon (p=0.38, samples [0.37, 0.39, 0.38])
    r110 | T46 | step S4 | undecided | leans no_jargon (p=0.4133, samples [0.41, 0.39, 0.44])
    r111 | T47 | step S1 | undecided | leans no_jargon (p=0.45, samples [0.47, 0.43, 0.45])
    
    ### extraneous
    r112 | T42 | step S2 | undecided | leans essential (p=0.4067, samples [0.44, 0.38, 0.4])
    
    ### given_action
    r113 | T49 | step S1 | undecided | leans action (p=0.5433, samples [0.59, 0.51, 0.53])
    
    ### same_concept
    r114 | T50 | 'description' vs 'description field' | undecided | leans distinct_concept (p=0.44, samples [0.45, 0.44, 0.43])
    r115 | T50 | 'description' vs 'detail' | undecided | leans distinct_concept (p=0.48, samples [0.48, 0.49, 0.47])
    r116 | T50 | 'description' vs 'experience' | undecided | leans distinct_concept (p=0.4633, samples [0.49, 0.48, 0.42])
    r117 | T50 | 'description field' vs 'detail' | undecided | leans distinct_concept (p=0.45, samples [0.46, 0.46, 0.43])
    r118 | T50 | 'description field' vs 'experience' | undecided | leans distinct_concept (p=0.3733, samples [0.38, 0.36, 0.38])
    r119 | T51 | 'description field' vs 'profile detail' | undecided | leans distinct_concept (p=0.3533, samples [0.36, 0.34, 0.36])
    r120 | T51 | 'description field' vs 'way' | undecided | leans distinct_concept (p=0.37, samples [0.35, 0.39, 0.37])
    r121 | T52 | 'individual' vs 'priority applicant' | undecided | leans distinct_concept (p=0.3667, samples [0.35, 0.4, 0.35])
    r122 | T53 | 'priority' vs 'priority applicant' | undecided | leans distinct_concept (p=0.41, samples [0.4, 0.4, 0.43])
    r123 | T53 | 'priority applicant' vs 'recipient' | undecided | leans distinct_concept (p=0.48, samples [0.51, 0.46, 0.47])
    r124 | T54 | 'account' vs 'document issuance' | undecided | leans synonym (p=0.6067, samples [0.61, 0.58, 0.63])
    r125 | T55 | 'certificate' vs 'document issuance' | undecided | leans distinct_concept (p=0.4367, samples [0.46, 0.43, 0.42])
    r126 | T56 | 'document' vs 'document issuance' | undecided | leans distinct_concept (p=0.4833, samples [0.5, 0.5, 0.45])
    r127 | T56 | 'document' vs 'documentation' | undecided | leans distinct_concept (p=0.4067, samples [0.39, 0.42, 0.41])
    r128 | T57 | 'documentation' vs 'documentation requirement' | undecided | leans synonym (p=0.64, samples [0.63, 0.65, 0.64])
    r129 | T58 | 'documentation' vs 'requirement' | undecided | leans distinct_concept (p=0.35, samples [0.35, 0.36, 0.34])
    r130 | T59 | 'link' vs 'mapping' | undecided | leans distinct_concept (p=0.4067, samples [0.42, 0.38, 0.42])
    r131 | T60 | 'information' vs 'system report' | undecided | leans synonym (p=0.6467, samples [0.67, 0.65, 0.62])
    r132 | T61 | 'process' vs 'process communication' | undecided | leans distinct_concept (p=0.4067, samples [0.43, 0.39, 0.4])
    r133 | T62 | 'change' vs 'update' | undecided | leans distinct_concept (p=0.47, samples [0.46, 0.46, 0.49])
    r134 | T63 | 'conversion' vs 'format' | undecided | leans synonym (p=0.5233, samples [0.53, 0.52, 0.52])
    r135 | T64 | 'dataset' vs 'file' | undecided | leans distinct_concept (p=0.3633, samples [0.37, 0.35, 0.37])
    r136 | T64 | 'deposit' vs 'deposit file' | undecided | leans distinct_concept (p=0.48, samples [0.51, 0.46, 0.47])
    r137 | T65 | 'format' vs 'format conversion' | undecided | leans synonym (p=0.5067, samples [0.51, 0.5, 0.51])
    r138 | T66 | 'system' vs 'user interface' | undecided | leans synonym (p=0.55, samples [0.54, 0.55, 0.56])
    r139 | T66 | 'system' vs 'web interface' | undecided | leans distinct_concept (p=0.41, samples [0.41, 0.37, 0.45])
    r140 | T67 | 'jobseeker' vs 'jobseeker register' | undecided | leans distinct_concept (p=0.43, samples [0.46, 0.42, 0.41])
    
    ## TEXTS
    
    ### T1
    feature:
      title: Emergency Dispatch System
    background:
      B1 Given the dispatch system is operational
    scenario:
      title: Nearest available unit is assigned to a dispatched incident
      kind: Scenario
      steps:
        S1 Given an incident has been dispatched
        S2 And multiple units are available at varying distances from the incident location
        S3 When the system assigns a unit to the incident
        S4 Then the nearest available unit shall be assigned to the incident
    
    ### T2
    feature:
      title: Emergency Dispatch System
    background:
      B1 Given the dispatch system is operational
    scenario:
      title: Prevent assigning a unit already committed to another incident
      kind: Scenario
      steps:
        S1 Given a unit is currently committed to an incident
        S2 When a dispatcher attempts to assign that unit to a different incident
        S3 Then the assignment shall be rejected
        S4 And the unit shall remain assigned only to its original incident
    
    ### T3
    feature:
      title: Emergency Dispatch System
    background:
      B1 Given the dispatch system is operational
    scenario:
      title: Record the timeline of status changes for an incident
      kind: Scenario
      steps:
        S1 Given an incident exists in the system
        S2 When the incident undergoes one or more status changes
        S3 Then each status change shall be recorded with its corresponding timestamp
        S4 And the recorded timeline shall reflect the full sequence of status changes for the incident
    
    ### T4
    feature:
      title: Emergency Dispatch System
    background:
      B1 Given the dispatch system is operational
    scenario:
      title: Escalate an incident that remains unassigned beyond the threshold time
      kind: Scenario
      steps:
        S1 Given an incident has been created and remains unassigned
        S2 When the elapsed time since creation exceeds the defined escalation threshold
        S3 Then the incident shall be escalated
    
    ### T5
    feature:
      title: Emergency Dispatch System
    background:
      B1 Given the dispatch system is operational
    scenario:
      title: Incident is not escalated when assigned within the threshold time
      kind: Scenario
      steps:
        S1 Given an incident has been created
        S2 When a unit is assigned to the incident before the escalation threshold is reached
        S3 Then the incident shall not be escalated
    
    ### T6
    feature:
      title: Site member profile and certification applications
    scenario:
      title: Site member describes themselves in a semi-structured way
      kind: Scenario
      steps:
        S1 Given I am a site member
        S2 When I complete the semi-structured description fields on my profile page
        S3 Then my description is saved to my profile page
        S4 And other members can view my description on my page
    
    ### T7
    feature:
      title: Site member profile and certification applications
    scenario:
      title: Practitioner adds additional profile details
      kind: Scenario
      steps:
        S1 Given I am a certified Practitioner
        S2 When I add additional details about my experience to my profile page
        S3 Then the additional details are saved to my profile page
        S4 And other members can view my experience details on my page
    
    ### T8
    feature:
      title: Site member profile and certification applications
    scenario:
      title: Site member applies to become a Certified Scrum Trainer
      kind: Scenario
      steps:
        S1 Given I am a site member
        S2 When I fill out and submit the Certified Scrum Trainer application
        S3 Then my application to become a Certified Scrum Trainer is recorded
    
    ### T9
    feature:
      title: Site member profile and certification applications
    scenario:
      title: Trainer adds additional profile details
      kind: Scenario
      steps:
        S1 Given I am a certified Trainer
        S2 When I add additional details about myself to my profile page
        S3 Then the additional details are saved to my profile page
        S4 And other members can view my trainer details on my page
    
    ### T10
    feature:
      title: Site member profile and certification applications
    scenario_A:
      title: Site member applies to become a Certified Scrum Practitioner
      kind: Scenario
      steps:
        S1 Given I am a site member
        S2 When I fill out and submit the Certified Scrum Practitioner application
        S3 Then my application to become a Certified Scrum Practitioner is recorded
    scenario_B:
      title: Site member applies to become a Certified Scrum Trainer
      kind: Scenario
      steps:
        S1 Given I am a site member
        S2 When I fill out and submit the Certified Scrum Trainer application
        S3 Then my application to become a Certified Scrum Trainer is recorded
    
    ### T11
    feature:
      title: Public Housing Application Management
      description: As a housing authority, I want to manage housing applications
      so that eligible applicants can be placed on a waiting list and offered housing units fairly.
    scenario:
      title: Submitting a new housing application
      kind: Scenario
      steps:
        S1 Given an individual is not on the housing waiting list
        S2 When they apply for housing with their household details
        S3 Then their application should be successfully submitted for processing
    
    ### T12
    feature:
      title: Public Housing Application Management
      description: As a housing authority, I want to manage housing applications
      so that eligible applicants can be placed on a waiting list and offered housing units fairly.
    scenario:
      title: Placing an eligible applicant on the waiting list
      kind: Scenario
      steps:
        S1 Given an applicant has submitted an application with details that meet eligibility criteria
        S2 When their application is processed
        S3 Then they should be placed on the waiting list according to their calculated priority
    
    ### T13
    feature:
      title: Public Housing Application Management
      description: As a housing authority, I want to manage housing applications
      so that eligible applicants can be placed on a waiting list and offered housing units fairly.
    scenario:
      title: Attempting to submit a duplicate application
      kind: Scenario
      steps:
        S1 Given an applicant already has an active application on the waiting list
        S2 When they attempt to submit a new application
        S3 Then the system should reject the new application
        S4 And notify them that they already have an active application
    
    ### T14
    feature:
      title: Public Housing Application Management
      description: As a housing authority, I want to manage housing applications
      so that eligible applicants can be placed on a waiting list and offered housing units fairly.
    scenario:
      title: Applicant accepts a housing offer
      kind: Scenario
      steps:
        S1 Given an applicant has been offered a housing unit
        S2 When they formally accept the offer
        S3 Then their acceptance should be recorded against their application
        S4 And their application should be considered fulfilled and removed from the active waiting list
    
    ### T15
    feature:
      title: Public Housing Application Management
      description: As a housing authority, I want to manage housing applications
      so that eligible applicants can be placed on a waiting list and offered housing units fairly.
    scenario:
      title: Applicant refuses a housing offer
      kind: Scenario
      steps:
        S1 Given an applicant has been offered a housing unit
        S2 When they formally refuse the offer
        S3 Then their refusal should be recorded against their application
        S4 And the system should proceed to offer the unit to the next applicant on the waiting list
    
    ### T16
    feature:
      title: Contract Notice Publication and Criteria Specification
    scenario:
      title: Publishing a contract notice with criteria
      kind: Scenario
      steps:
        S1 Given a contracting authority is preparing to publish a contract notice
        S2 When the contract notice is published
        S3 Then it shall include the selection, qualification, and non-exclusion criteria
    
    ### T17
    feature:
      title: Contract Notice Publication and Criteria Specification
    scenario:
      title: Specifying documentation or criteria for economic operators
      kind: Scenario
      steps:
        S1 Given a contracting authority is defining requirements for economic operators
        S2 When specifying the requirements
        S3 Then the authority must either specify the documentation to be submitted by the economic operator
        S4 And the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator
    
    ### T18
    feature:
      title: Contract Notice Publication and Criteria Specification
    scenario:
      title: Consistency with directive 2004/18/EC
      kind: Scenario
      steps:
        S1 Given a contracting authority is setting criteria for economic operators
        S2 When defining the criteria
        S3 Then the criteria must be consistent with directive 2004/18/EC, Article 45
    
    ### T19
    feature:
      title: Contract Notice Publication and Criteria Specification
    scenario:
      title: Consideration of document issuance by countries
      kind: Scenario
      steps:
        S1 Given a contracting authority is specifying documentation requirements
        S2 When considering the issuance of documents or certificates
        S3 Then it must be taken into account that some countries do not issue such documents or certificates
    
    ### T20
    feature:
      title: Contract Notice Publication and Criteria Specification
    scenario:
      title: Mapping evidences to criteria
      kind: Scenario
      steps:
        S1 Given a contracting authority has defined criteria and evidences
        S2 When linking individual evidences to criteria
        S3 Then the link between individual evidences and the respective criteria must be precisely indicated and mapped
        S4 And this mapping should support economic operators in their activity
    
    ### T21
    feature:
      title: Interface-Mediated Communication with Thermostats and Units
    scenario:
      title: System provides operational reports to the supervisor
      kind: Scenario
      steps:
        S1 Given the THEMAS system is operational
        S2 When the supervisor requests a system report
        S3 Then the system shall provide a report containing information needed to run the system efficiently
    
    ### T22
    feature:
      title: Interface-Mediated Communication with Thermostats and Units
    scenario:
      title: Thermostat exposes only temperature values and settings
      kind: Scenario
      steps:
        S1 Given a thermostat is connected to the THEMAS system
        S2 When the system queries the thermostat for data
        S3 Then the thermostat shall only provide temperature values and temperature settings
        S4 And the thermostat shall not provide any other type of data
    
    ### T23
    feature:
      title: Interface-Mediated Communication with Thermostats and Units
    scenario:
      title: No confirmation signal is available after sending a control signal
      kind: Scenario
      steps:
        S1 Given a signal is sent to a heating or cooling unit
        S2 When the THEMAS system attempts to determine whether the unit realized the signal
        S3 Then no signal shall be available to confirm that the unit realized the sent signal
    
    ### T24
    feature:
      title: Interface-Mediated Communication with Thermostats and Units
    scenario:
      title: THEMAS system runs on Microsoft Windows NT
      kind: Scenario
      steps:
        S1 Given the THEMAS system is deployed
        S2 When the system is installed and executed
        S3 Then the system shall run on the Microsoft Windows NT operating system
    
    ### T25
    feature:
      title: Interface-Mediated Communication with Thermostats and Units
    scenario:
      title: Internal process communications operate on Windows NT
      kind: Scenario
      steps:
        S1 Given the THEMAS system is deployed
        S2 When internal processes communicate with each other
        S3 Then all internal process communications shall operate on the Microsoft Windows NT operating system
    
    ### T26
    feature:
      title: Interface-Mediated Communication with Thermostats and Units
    scenario:
      title: Communication with thermostats occurs through the interface
      kind: Scenario
      steps:
        S1 Given a thermostat is connected to the THEMAS system
        S2 When the THEMAS system communicates with the thermostat
        S3 Then the communication shall occur through the interface to the thermostat
    
    ### T27
    feature:
      title: Interface-Mediated Communication with Thermostats and Units
    scenario:
      title: Communication with heating and cooling units occurs through the interface
      kind: Scenario
      steps:
        S1 Given a heating or cooling unit is connected to the THEMAS system
        S2 When the THEMAS system communicates with the heating or cooling unit
        S3 Then the communication shall occur through the interface to the heating or cooling unit
    
    ### T28
    ✓ • 0ms

## Activity

    $ sed -n '/^### T28$/,/^### T55$/p' .qabage-work/packets/review.md
    ### T28
    feature:
      title: Accessing and Sharing Repository Content
    background:
      B1 Given the repository contains research materials
    scenario:
      title: Accessing a collection within the repository
      kind: Scenario
      steps:
        S1 Given I am a faculty member
        S2 When I search for a collection within the repository
        S3 Then I can access the collection and its contents
    
    ### T29
    feature:
      title: Accessing and Sharing Repository Content
    background:
      B1 Given the repository contains research materials
    scenario:
      title: Directing students to an item within the repository
      kind: Scenario
      steps:
        S1 Given I am a faculty member
        S2 And I have found an item within the repository
        S3 When I share the link to the item with my students
        S4 Then my students can access the item
    
    ### T30
    feature:
      title: Accessing and Sharing Repository Content
    background:
      B1 Given the repository contains research materials
    scenario:
      title: Uploading data to the repository and associating it with a publication
      kind: Scenario
      steps:
        S1 Given I am a Cornell faculty member
        S2 And I have a publication and associated data
        S3 When I upload the data to the repository and associate it with the publication
        S4 Then the data is attributed to me along with the publication
    
    ### T31
    feature:
      title: Accessing and Sharing Repository Content
    background:
      B1 Given the repository contains research materials
    scenario:
      title: Selecting reports and datasets for email notifications
      kind: Scenario
      steps:
        S1 Given I am a patron
        S2 And I have selected reports and datasets to be notified about
        S3 When new versions of the selected reports and datasets are available
        S4 Then I receive an email notification about the new versions
    
    ### T32
    feature:
      title: Accessing and Sharing Repository Content
    background:
      B1 Given the repository contains research materials
    scenario:
      title: Deselecting reports and datasets for email notifications
      kind: Scenario
      steps:
        S1 Given I am a patron
        S2 And I have previously selected reports and datasets to be notified about
        S3 When I deselect the reports and datasets
        S4 Then I no longer receive email notifications about new versions
    
    ### T33
    feature:
      title: 2010 Blitdraft function access and user administration
    scenario:
      title: User views the hyperlinks and descriptions specified in the related UIS
      kind: Scenario
      steps:
        S1 Given the related UIS specifies hyperlinks and descriptions for available functions
        S2 When the user views the available functions
        S3 Then the system displays all hyperlinks specified in the related UIS
        S4 And the system displays the description for each hyperlink specified in the related UIS
    
    ### T34
    feature:
      title: 2010 Blitdraft function access and user administration
    scenario:
      title: User chooses a function by clicking its hyperlink
      kind: Scenario
      steps:
        S1 Given the related UIS specifies a hyperlink for a function
        S2 And the system is displaying that hyperlink
        S3 When the user clicks the hyperlink
        S4 Then the system displays the operational page specified for that function
    
    ### T35
    feature:
      title: 2010 Blitdraft function access and user administration
    scenario:
      title: Admin creates a new user and assigns specified roles
      kind: Scenario
      steps:
        S1 Given a user has admin privileges
        S2 And the new user is not found in the Blitdraft system
        S3 When the admin creates the new user with specified role(s)
        S4 Then the system adds the new user
        S5 And the system associates the new user with the specified role(s)
    
    ### T36
    feature:
      title: 2010 Blitdraft function access and user administration
    scenario:
      title: Admin attempts to create a user that already exists
      kind: Scenario
      steps:
        S1 Given a user has admin privileges
        S2 And the new user is found in the Blitdraft system
        S3 When the admin attempts to create the new user
        S4 Then the system displays an error message
    
    ### T37
    feature:
      title: Dataset Deposit and Management
    background:
      B1 Given the depositor is logged into the web interface
    scenario:
      title: Deposit datasets through a simple web interface
      kind: Scenario
      steps:
        S1 When the depositor selects the option to deposit a dataset
        S2 And the depositor uploads the dataset files
        S3 Then the dataset should be successfully deposited
        S4 And the depositor should receive a confirmation of the deposit
    
    ### T38
    feature:
      title: Dataset Deposit and Management
    background:
      B1 Given the depositor is logged into the web interface
    scenario:
      title: Maintain datasets through the web interface
      kind: Scenario
      steps:
        S1 When the depositor accesses their deposited datasets
        S2 And the depositor makes changes to a dataset
        S3 Then the changes should be saved successfully
        S4 And the depositor should receive a confirmation of the update
    
    ### T39
    feature:
      title: Dataset Deposit and Management
    background:
      B1 Given the depositor is logged into the web interface
    scenario:
      title: Familiar user interface for depositors
      kind: Scenario
      steps:
        S1 Given the depositor is using the web interface
        S2 Then the interface should be consistent with other University systems
    
    ### T40
    feature:
      title: Dataset Deposit and Management
    background:
      B1 Given the depositor is logged into the web interface
    scenario:
      title: Deposit datasets through Pure
      kind: Scenario
      steps:
        S1 When the depositor chooses to deposit a dataset through Pure
        S2 And the depositor uploads the dataset files
        S3 Then the dataset should be successfully deposited in Pure
        S4 And the depositor should receive a confirmation of the deposit
    
    ### T41
    feature:
      title: Dataset Deposit and Management
    background:
      B1 Given the depositor is logged into the web interface
    scenario:
      title: Deposit datasets through Virtual Research Environments
      kind: Scenario
      steps:
        S1 When the depositor uses a Virtual Research Environment to deposit a dataset
        S2 And the depositor uploads the dataset files
        S3 Then the dataset should be successfully deposited
        S4 And the depositor should receive a confirmation of the deposit
    
    ### T42
    feature:
      title: Dataset Deposit and Management
    background:
      B1 Given the depositor is logged into the web interface
    scenario:
      title: Deposit files without format conversion
      kind: Scenario
      steps:
        S1 When the depositor uploads files in their original format
        S2 Then the files should be accepted for deposit without requiring conversion
        S3 And the depositor should receive a confirmation of the deposit
    
    ### T43
    feature:
      title: Employment Services Centre
    scenario:
      title: Jobseeker registers and uploads a curriculum vitae
      kind: Scenario
      steps:
        S1 Given an unregistered jobseeker
        S2 When the jobseeker registers with declared skills:
            | skill |
            | Java |
            | SQL |
        S3 And the jobseeker uploads curriculum vitae "cv.pdf"
        S4 Then the jobseeker is registered
        S5 And curriculum vitae "cv.pdf" is associated with the jobseeker
    
    ### T44
    feature:
      title: Employment Services Centre
    scenario:
      title: Jobseeker registers and uploads a curriculum vitae
      kind: Scenario
      steps:
        S1 Given an unregistered jobseeker
        S2 When the jobseeker registers with declared skills:
            | skill |
            | Java |
            | SQL |
        S3 And the jobseeker uploads curriculum vitae ⟨value⟩
        S4 Then the jobseeker is registered
        S5 And curriculum vitae ⟨value⟩ is associated with the jobseeker
    
    ### T45
    feature:
      title: Employment Services Centre
    scenario:
      title: Employer posts a vacancy with required skills
      kind: Scenario
      steps:
        S1 Given a registered employer
        S2 When the employer posts a vacancy "Software Developer" with required skills:
            | skill |
            | Java |
            | SQL |
        S3 Then the vacancy "Software Developer" is available
        S4 And the vacancy has the required skills:
            | skill |
            | Java |
            | SQL |
    
    ### T46
    feature:
      title: Employment Services Centre
    scenario:
      title: Employer posts a vacancy with required skills
      kind: Scenario
      steps:
        S1 Given a registered employer
        S2 When the employer posts a vacancy ⟨value⟩ with required skills:
            | skill |
            | Java |
            | SQL |
        S3 Then the vacancy ⟨value⟩ is available
        S4 And the vacancy has the required skills:
            | skill |
            | Java |
            | SQL |
    
    ### T47
    feature:
      title: Employment Services Centre
    scenario:
      title: Jobseeker is matched to a vacancy based on declared skills
      kind: Scenario
      steps:
        S1 Given a registered jobseeker with declared skills:
            | skill |
            | Java |
            | SQL |
        S2 And a vacancy ⟨value⟩ with required skills:
            | skill |
            | Java |
            | SQL |
        S3 When vacancy matching is performed
        S4 Then the jobseeker is matched to the vacancy ⟨value⟩
    
    ### T48
    feature:
      title: Employment Services Centre
    scenario:
      title: Jobseeker is matched to a vacancy based on declared skills
      kind: Scenario
      steps:
        S1 Given a registered jobseeker with declared skills:
            | skill |
            | Java |
            | SQL |
        S2 And a vacancy "Software Developer" with required skills:
            | skill |
            | Java |
            | SQL |
        S3 When vacancy matching is performed
        S4 Then the jobseeker is matched to the vacancy "Software Developer"
    
    ### T49
    feature:
      title: Employment Services Centre
    scenario:
      title: Employer is notified when a new application is received
      kind: Scenario
      steps:
        S1 Given a registered employer posted the vacancy "Software Developer"
        S2 And a registered jobseeker is matched to the vacancy "Software Developer"
        S3 When the jobseeker applies to the matched vacancy "Software Developer"
        S4 Then the employer is notified that a new application was received for the vacancy "Software Developer"
    
    ### T50
    steps_using_each_term:
      application:
        I fill out and submit the Certified Scrum Practitioner application
        my application to become a Certified Scrum Practitioner is recorded
        I fill out and submit the Certified Scrum Trainer application
        my application to become a Certified Scrum Trainer is recorded
      description:
        my description is saved to my profile page
        other members can view my description on my page
      description field:
        I complete the semi-structured description fields on my profile page
      detail:
        I add additional details about my experience to my profile page
        the additional details are saved to my profile page
        I add additional details about myself to my profile page
        other members can view my trainer details on my page
      experience:
        I add additional details about my experience to my profile page
      experience detail:
        other members can view my experience details on my page
      practitioner:
        Practitioner adds additional profile details
        I am a certified Practitioner
      profile detail:
        Practitioner adds additional profile details
        Trainer adds additional profile details
      site member:
        Site member describes themselves in a semi-structured way
        I am a site member
        Site member applies to become a Certified Scrum Practitioner
        Site member applies to become a Certified Scrum Trainer
      trainer:
        Trainer adds additional profile details
        I am a certified Trainer
      way:
        Site member describes themselves in a semi-structured way
    
    ### T51
    steps_using_each_term:
      description field:
        I complete the semi-structured description fields on my profile page
      detail:
        I add additional details about my experience to my profile page
        the additional details are saved to my profile page
        I add additional details about myself to my profile page
        other members can view my trainer details on my page
      experience detail:
        other members can view my experience details on my page
      member:
        other members can view my description on my page
        other members can view my experience details on my page
        other members can view my trainer details on my page
      page:
        other members can view my description on my page
        other members can view my experience details on my page
        other members can view my trainer details on my page
      practitioner:
        Practitioner adds additional profile details
        I am a certified Practitioner
      profile detail:
        Practitioner adds additional profile details
        Trainer adds additional profile details
      site member:
        Site member describes themselves in a semi-structured way
        I am a site member
        Site member applies to become a Certified Scrum Practitioner
        Site member applies to become a Certified Scrum Trainer
      trainer:
        Trainer adds additional profile details
        I am a certified Trainer
      way:
        Site member describes themselves in a semi-structured way
    
    ### T52
    steps_using_each_term:
      housing waiting list:
        an individual is not on the housing waiting list
      individual:
        an individual is not on the housing waiting list
      offer:
        an offer should be made to the applicant with the highest priority
        they formally accept the offer
        they formally refuse the offer
      priority:
        they should be placed on the waiting list according to their calculated priority
        an offer should be made to the applicant with the highest priority
      priority applicant:
        Offering a unit to the highest-priority applicant
      processing:
        their application should be successfully submitted for processing
      recipient:
        the system searches for a recipient for the available unit
      refusal:
        their refusal should be recorded against their application
      system:
        the system should reject the new application
        the system searches for a recipient for the available unit
        the system should proceed to offer the unit to the next applicant on the waiting list
      unit:
        Offering a unit to the highest-priority applicant
        the system searches for a recipient for the available unit
        the system should proceed to offer the unit to the next applicant on the waiting list
    
    ### T53
    steps_using_each_term:
      priority:
        they should be placed on the waiting list according to their calculated priority
        an offer should be made to the applicant with the highest priority
      priority applicant:
        Offering a unit to the highest-priority applicant
      processing:
        their application should be successfully submitted for processing
      recipient:
        the system searches for a recipient for the available unit
      refusal:
        their refusal should be recorded against their application
      system:
        the system should reject the new application
        the system searches for a recipient for the available unit
        the system should proceed to offer the unit to the next applicant on the waiting list
      unit:
        Offering a unit to the highest-priority applicant
        the system searches for a recipient for the available unit
        the system should proceed to offer the unit to the next applicant on the waiting list
      waiting list:
        Placing an eligible applicant on the waiting list
        they should be placed on the waiting list according to their calculated priority
        an applicant already has an active application on the waiting list
        there are multiple eligible applicants on the waiting list
    
    ### T54
    steps_using_each_term:
      account:
        it must be taken into account that some countries do not issue such documents or certificates
      activity:
        this mapping should support economic operators in their activity
      authority:
        the authority must either specify the documentation to be submitted by the economic operator
      consideration:
        Consideration of document issuance by countries
      consistency:
        Consistency with directive 2004/18/EC
      contract notice:
        Publishing a contract notice with criteria
        a contracting authority is preparing to publish a contract notice
        the contract notice is published
      contracting authority:
        a contracting authority is preparing to publish a contract notice
        a contracting authority is defining requirements for economic operators
        a contracting authority is setting criteria for economic operators
        a contracting authority is specifying documentation requirements
      criterion:
        Publishing a contract notice with criteria
        it shall include the selection, qualification, and non-exclusion criteria
        Specifying documentation or criteria for economic operators
        the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator
      document issuance:
        Consideration of document issuance by countries
      documentation:
        Specifying documentation or criteria for economic operators
        the authority must either specify the documentation to be submitted by the economic operator
      documentation requirement:
        a contracting authority is specifying documentation requirements
      evidence:
        a contracting authority has defined criteria and evidences
        linking individual evidences to criteria
        the link between individual evidences and the respective criteria must be precisely indicated and mapped
      exclusion:
        the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator
    
    ### T55
    ✓ • 0ms

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python - <<'PY'
        import json
        answers = {
        "r1": {"label":"clear","reason":"The action 'assigns a unit to the incident' identifies an observable assignment."},
        "r2": {"label":"clear","reason":"'One or more status changes' identifies the events whose recording is checked."},
        "r3": {"label":"clear","reason":"'Exceeds the defined escalation threshold' specifies a checkable comparison against a configured threshold."},
        "r4": {"label":"clear","reason":"'The incident shall be escalated' states a definite incident status outcome."},
        "r5": {"label":"clear","reason":"'Before the escalation threshold is reached' defines the timing condition for assignment."},
        "r6": {"label":"clear","reason":"'Add additional details about my experience' identifies profile content being added."},
        "r7": {"label":"clear","reason":"'Submit the Certified Scrum Trainer application' names the specific application and action."},
        "r8": {"label":"clear","reason":"'Other members can view my trainer details' specifies the audience and visible profile content."},
        "r9": {"label":"clear","reason":"'Apply for housing with their household details' identifies the application and its input category."},
        "r10": {"label":"clear","reason":"'Details that meet eligibility criteria' states an eligible application as the precondition."},
        "r11": {"label":"clear","reason":"'Their application is processed' identifies the system event applied to the submitted application."},
        "r12": {"label":"clear","reason":"'Placed on the waiting list according to their calculated priority' specifies the placement rule."},
        "r13": {"label":"clear","reason":"'Preparing to publish a contract notice' identifies the authority's current activity."},
        "r14": {"label":"clear","reason":"'The contract notice is published' names an observable publication event."},
        "r15": {"label":"clear","reason":"'Selection, qualification, and non-exclusion criteria' identifies the required contents of the notice."},
        "r16": {"label":"clear","reason":"'Defining requirements for economic operators' identifies the authority's activity and affected parties."},
        "r17": {"label":"vague","reason":"'Must either specify the documentation' introduces an alternative without completing the either-or condition."},
        "r18": {"label":"vague","reason":"'And the criteria' lacks a predicate and does not resolve the preceding incomplete alternative."},
        "r19": {"label":"clear","reason":"'Setting criteria for economic operators' names the authority's current activity."},
        "r20": {"label":"clear","reason":"'Consistent with directive 2004/18/EC, Article 45' identifies a specific standard for checking criteria."},
        "r21": {"label":"clear","reason":"'Specifying documentation requirements' identifies the authority's activity without requiring literal document values."},
        "r22": {"label":"clear","reason":"'Has defined criteria and evidences' states the existence of the objects being linked."},
        "r23": {"label":"clear","reason":"'Linking individual evidences to criteria' identifies the association being established."},
        "r24": {"label":"clear","reason":"'The link between individual evidences and the respective criteria' identifies the mapping to check."},
        "r25": {"label":"clear","reason":"'Queries the thermostat for data' specifies the actor, device, and retrieval action."},
        "r26": {"label":"clear","reason":"'Shall not provide any other type of data' excludes categories beyond the preceding temperature data."},
        "r27": {"label":"clear","reason":"'Determine whether the unit realized the signal' identifies the confirmation the system seeks."},
        "r28": {"label":"clear","reason":"'The THEMAS system is deployed' states a definite existing system condition."},
        "r29": {"label":"clear","reason":"'Search for a collection within the repository' identifies the searchable object and location."},
        "r30": {"label":"clear","reason":"'A publication and associated data' states that both objects exist with their association."},
        "r31": {"label":"clear","reason":"'I have found an item within the repository' establishes the item subsequently shared."},
        "r32": {"label":"clear","reason":"'Upload the data ... and associate it with the publication' specifies both actions on established objects."},
        "r33": {"label":"clear","reason":"'Selected reports and datasets to be notified about' states the patron's notification subscriptions."},
        "r34": {"label":"clear","reason":"'New versions of the selected reports and datasets are available' identifies the notification trigger."},
        "r35": {"label":"clear","reason":"'Have previously selected reports and datasets' establishes the subscriptions being deselected."},
        "r36": {"label":"clear","reason":"'Have a publication and associated data' establishes the content needed for the upload."},
        "r37": {"label":"clear","reason":"'Associate it with the publication' identifies the relationship established alongside uploading the data."},
        "r38": {"label":"clear","reason":"'Selected reports and datasets to be notified about' names the existing subscription state."},
        "r39": {"label":"clear","reason":"'Previously selected reports and datasets' identifies the existing subscriptions affected by deselection."},
        "r40": {"label":"clear","reason":"'The related UIS specifies hyperlinks and descriptions' defines the source of expected interface content."},
        "r41": {"label":"clear","reason":"'The user views the available functions' identifies the interface content being viewed."},
        "r42": {"label":"clear","reason":"'The related UIS specifies a hyperlink for a function' establishes the hyperlink's specification."},
        "r43": {"label":"clear","reason":"'The system is displaying that hyperlink' refers directly to the hyperlink established previously."},
        "r44": {"label":"clear","reason":"'Creates the new user with specified role(s)' identifies user creation with role assignment."},
        "r45": {"label":"clear","reason":"'The new user is found in the Blitdraft system' establishes the duplicate-user condition."},
        "r46": {"label":"clear","reason":"'Uploads the dataset files' identifies the depositor's input for the dataset deposit."},
        "r47": {"label":"clear","reason":"'Accesses their deposited datasets' identifies the depositor's existing content being accessed."},
        "r48": {"label":"clear","reason":"'Receive a confirmation of the deposit' names a definite notification outcome."},
        "r49": {"label":"clear","reason":"'Uses a Virtual Research Environment to deposit a dataset' identifies the deposit channel and action."},
        "r50": {"label":"clear","reason":"'Uploads the dataset files' identifies the files supplied through the research environment."},
        "r51": {"label":"clear","reason":"'Accepted for deposit without requiring conversion' states a definite acceptance condition."},
        "r52": {"label":"clear","reason":"'An unregistered jobseeker' establishes the person's registration status before the event."},
        "r53": {"label":"clear","reason":"'A registered employer' states the actor's existing registration status."},
        "r54": {"label":"clear","reason":"'Vacancy matching is performed' identifies the matching operation on the established jobseeker and vacancy."},
        "r55": {"label":"clear","reason":"'A registered jobseeker is matched to the vacancy' establishes the applicant's existing match."},
        "r56": {"label":"same_result","reason":"'The assignment shall be rejected' is the scenario's first asserted result."},
        "r57": {"label":"same_result","reason":"'Remain assigned only to its original incident' specifies the unchanged assignment after rejection."},
        "r58": {"label":"same_result","reason":"'Recorded with its corresponding timestamp' describes the first result and its timestamp property."},
        "r59": {"label":"same_result","reason":"'The recorded timeline' adds sequence completeness to the status records already asserted."},
        "r60": {"label":"same_result","reason":"'Reject the new application' is the first outcome asserted for duplicate submission."},
        "r61": {"label":"same_result","reason":"'Acceptance should be recorded' is the first result asserted after accepting the offer."},
        "r62": {"label":"same_result","reason":"'Selection, qualification, and non-exclusion criteria' are content properties of the same published notice."},
        "r63": {"label":"same_result","reason":"'The link ... must be precisely indicated and mapped' asserts the scenario's first mapping result."},
        "r64": {"label":"separate_result","reason":"'Support economic operators in their activity' asserts usefulness independently of the mapping's existence."},
        "r65": {"label":"same_result","reason":"'Temperature values and temperature settings' describes allowed contents of one thermostat response."},
        "r66": {"label":"same_result","reason":"'Not provide any other type of data' restates the restriction already expressed by 'only'."},
        "r67": {"label":"same_result","reason":"'Access the collection and its contents' describes access to the collection including its constituent materials."},
        "r68": {"label":"same_result","reason":"'The system adds the new user' is the scenario's first asserted creation result."},
        "r69": {"label":"same_result","reason":"'The dataset should be successfully deposited' is the first deposit outcome in both scenarios."},
        "r70": {"label":"same_result","reason":"'The changes should be saved successfully' is the first asserted maintenance result."},
        "r71": {"label":"same_result","reason":"'Successfully deposited in Pure' states the first outcome and its destination."},
        "r72": {"label":"same_result","reason":"'Accepted for deposit without requiring conversion' describes one acceptance result with a format condition."},
        "r73": {"label":"same_result","reason":"'The vacancy ... is available' is the first asserted result of posting the vacancy."},
        "r74": {"label":"same_result","reason":"'The vacancy has the required skills' adds content properties to the vacancy already asserted available."},
        "r75": {"label":"domain_knowledge","reason":"'My profile page' is ordinary account content for a site member."},
        "r76": {"label":"domain_knowledge","reason":"'My experience' is ordinary personal information for a certified practitioner."},
        "r77": {"label":"domain_knowledge","reason":"'My profile page' is an ordinary member page in the profile-management domain."},
        "r78": {"label":"domain_knowledge","reason":"'My profile page' is an ordinary account page for a certified trainer."},
        "r79": {"label":"domain_knowledge","reason":"'The link to the item' is the ordinary repository address of the item already found."},
        "r80": {"label":"domain_knowledge","reason":"'The Blitdraft system' names the application identified by the feature title."},
        "r81": {"label":"domain_knowledge","reason":"'The option to deposit a dataset' is an ordinary action in a dataset-deposit interface."},
        "r82": {"label":"domain_knowledge","reason":"'Their original format' is an intrinsic property of files being uploaded."},
        "r83": {"label":"different","reason":"'Certified Scrum Practitioner' and 'Certified Scrum Trainer' identify different certification applications rather than literal data variants."},
        "r84": {"label":"declarative","reason":"'Apply for housing' describes the business action without interface operations."},
        "r85": {"label":"imperative","reason":"'Internal process communications ... Microsoft Windows NT operating system' specifies implementation rather than business behaviour."},
        "r86": {"label":"declarative","reason":"'Uploads the dataset files' describes supplying deposit content without interface mechanics."},
        "r87": {"label":"declarative","reason":"'Deposit a dataset through Pure' identifies the supported business channel without navigation instructions."},
        "r88": {"label":"declarative","reason":"'Uses a Virtual Research Environment to deposit a dataset' states a supported deposit channel."},
        "r89": {"label":"declarative","reason":"'Uploads files in their original format' expresses the deposit requirement without interface operations."},
        "r90": {"label":"no_unstated_state","reason":"'Placed on the waiting list' follows from processing the eligible application without assuming an initial count."},
        "r91": {"label":"single_purpose","reason":"'Formally accept the offer' is the only event triggered by the scenario."},
        "r92": {"label":"single_purpose","reason":"'Formally refuse the offer' is a single event despite its multiple asserted consequences."},
        "r93": {"label":"single_purpose","reason":"'Specifying the requirements' triggers one requirements-definition behaviour."},
        "r94": {"label":"multi_purpose","reason":"'Registers with declared skills' and 'uploads curriculum vitae' trigger independently testable registration and document-upload behaviours."},
        "r95": {"label":"purpose_clear","reason":"'Some countries do not issue such documents' identifies the documentation-availability constraint being validated."},
        "r96": {"label":"purpose_clear","reason":"'Supervisor requests a system report' identifies the operational-reporting requirement despite unspecified report contents."},
        "r97": {"label":"purpose_clear","reason":"'Interface should be consistent with other University systems' identifies the interface-consistency requirement."},
        "r98": {"label":"no_jargon","reason":"'THEMAS system' names the domain's product rather than an internal component."},
        "r99": {"label":"no_jargon","reason":"'Queries the thermostat for data' uses ordinary device-communication language within this feature's domain."},
        "r100": {"label":"no_jargon","reason":"'The THEMAS system is deployed' uses understandable product and availability language."},
        "r101": {"label":"jargon","reason":"'Microsoft Windows NT operating system' specifies a technical platform beyond ordinary business terminology."},
        "r102": {"label":"no_jargon","reason":"'The THEMAS system is deployed' states product availability without internal technical identifiers."},
        "r103": {"label":"jargon","reason":"'Internal process communications' describes software internals rather than business domain concepts."},
        "r104": {"label":"no_jargon","reason":"'A thermostat is connected' uses ordinary heating-control domain terminology."},
        "r105": {"label":"no_jargon","reason":"'Communicates with the thermostat' describes domain device interaction without technical protocols."},
        "r106": {"label":"no_jargon","reason":"'A heating or cooling unit is connected' names ordinary domain equipment."},
        "r107": {"label":"no_jargon","reason":"'Communicates with the heating or cooling unit' uses domain concepts without implementation identifiers."},
        "r108": {"label":"no_jargon","reason":"'Declared skills' makes Java and SQL employment qualifications rather than implementation jargon."},
        "r109": {"label":"no_jargon","reason":"'Required skills' uses Java and SQL as vacancy qualifications in the employment domain."},
        "r110": {"label":"no_jargon","reason":"'The vacancy has the required skills' describes job qualifications rather than software implementation."},
        "r111": {"label":"no_jargon","reason":"'Jobseeker with declared skills' treats Java and SQL as applicant qualifications."},
        "r112": {"label":"essential","reason":"'Without requiring conversion' specifies the acceptance condition rather than adding a testing hint."},
        "r113": {"label":"state","reason":"'A registered employer posted the vacancy' establishes an existing vacancy created before this scenario's event."},
        "r114": {"label":"distinct_concept","reason":"'Description' is saved content whereas 'description fields' are the interface containers completed."},
        "r115": {"label":"distinct_concept","reason":"'Description' is the basic profile narrative whereas 'additional details' extend practitioner or trainer profiles."},
        "r116": {"label":"distinct_concept","reason":"'Experience' is a person's background whereas 'description' is profile content describing the person."},
        "r117": {"label":"distinct_concept","reason":"'Description fields' are input containers whereas 'additional details' are the information added."},
        "r118": {"label":"distinct_concept","reason":"'Description fields' hold content whereas 'experience' is a person's professional background."},
        "r119": {"label":"distinct_concept","reason":"'Description field' names an input container whereas 'profile details' names profile information."},
        "r120": {"label":"distinct_concept","reason":"'Semi-structured way' describes the manner of writing whereas 'description fields' names inputs."},
        "r121": {"label":"distinct_concept","reason":"'Highest-priority applicant' is a specific applicant category within the broader group of individuals."},
        "r122": {"label":"distinct_concept","reason":"'Priority' is a ranking property whereas 'priority applicant' identifies a person with that property."},
        "r123": {"label":"distinct_concept","reason":"'Recipient' names a prospective offer recipient whereas 'highest-priority applicant' is a specific candidate category."},
        "r124": {"label":"distinct_concept","reason":"'Taken into account' is an idiom for consideration whereas 'document issuance' names a process."},
        "r125": {"label":"distinct_concept","reason":"'Certificates' are issued objects whereas 'document issuance' is the process producing documents."},
        "r126": {"label":"distinct_concept","reason":"'Documents' are issued objects whereas 'document issuance' is an activity."},
        "r127": {"label":"distinct_concept","reason":"'Documents' are individual issued items whereas 'documentation' names the collection required for submission."},
        "r128": {"label":"distinct_concept","reason":"'Documentation' names submitted material whereas 'documentation requirements' names constraints on that material."},
        "r129": {"label":"distinct_concept","reason":"'Documentation' is submitted evidence whereas 'requirements' also includes criteria operators must fulfil."},
        "r130": {"label":"synonym","reason":"'This mapping' refers directly to the 'link' between individual evidences and respective criteria."},
        "r131": {"label":"distinct_concept","reason":"'Report containing information' explicitly distinguishes report contents from the report itself."},
        "r132": {"label":"distinct_concept","reason":"'Internal processes' are communicating entities whereas 'process communications' are their interactions."},
        "r133": {"label":"synonym","reason":"'Confirmation of the update' refers to the saved 'changes' made to the dataset."},
        "r134": {"label":"distinct_concept","reason":"'Conversion' changes representation whereas 'original format' names the existing representation."},
        "r135": {"label":"distinct_concept","reason":"'Dataset files' explicitly identifies files as constituent objects of a dataset."},
        "r136": {"label":"distinct_concept","reason":"'Deposit files' is a particular deposit action whereas 'deposit' also refers to dataset deposits generally."},
        "r137": {"label":"distinct_concept","reason":"'Format conversion' is a transformation whereas 'original format' is a file property."},
        "r138": {"label":"distinct_concept","reason":"'Interface ... consistent with other University systems' distinguishes an interface from the systems it resembles."},
        "r139": {"label":"distinct_concept","reason":"'Web interface' is the depositor's access surface whereas 'University systems' are whole applications."},
        "r140": {"label":"distinct_concept","reason":"'Jobseeker registers' describes registration whereas 'jobseeker' identifies the person performing it."}
        }
        with open('.qabage-work/answers/review.json','w') as f:
            json.dump(answers,f,indent=2)
        print(f'Wrote {len(answers)} review decisions.')
        PY
    Wrote 140 review decisions.
    ✓ • 0ms

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py validate --work .qabage-work
    OK
    ✓ • 0ms

## Activity

    $ /home/claudeuser/.gherkin-quality-metrics/.venv/bin/python /home/claudeuser/.codex/skills/qabage-gherkin-jev/scripts/qabage.py finalize --work .qabage-work --out-json qabage.json --out-xlsx qabage.xlsx
    Wrote qabage.json and qabage.xlsx.
    
    Pooled results (satisfied / assessed; ⚠ = verdicts that depend on an LLM decision):
      Integrity                                              98.0%  (49/50)
      Essentiality                                           88.0%  (44/50)  ⚠ 2
      Singularity                                            68.0%  (34/50)  ⚠ 7
      Uniqueness                                             96.0%  (48/50)  ⚠ 2
      Completeness                                           84.0%  (42/50)  ⚠ 7
      Clarity                                                66.0%  (33/50)  ⚠ 26
      Focus                                                  86.0%  (43/50)  ⚠ 8
      Ubiquity                                               86.0%  (43/50)  ⚠ 2
      Integrity (semantic, Jev roles)                        94.0%  (47/50)  ⚠ 2
      Essentiality (a) extra material                        98.0%  (49/50)  ⚠ 1
      Essentiality (b) single event: When                     0.0%  (0/5)
      Essentiality (b) no actions in Given                  100.0%  (12/12)  ⚠ 1
      Singularity: separate results in Then                  68.0%  (34/50)  ⚠ 7
      Uniqueness (title)                                    100.0%  (50/50)
      Uniqueness across files (suite)                          n/a  (0/0)
      Completeness (A) references                            83.3%  (40/48)  ⚠ 6
      Completeness (B) starting states                      100.0%  (50/50)  ⚠ 1
      Steps whose role matches their keyword                 97.8%  (180/184)
      Steps not vague                                        91.7%  (166/181)
      Steps without jargon                                   96.7%  (175/181)
      Steps declarative (not imperative)                     96.7%  (175/181)
      Scenarios with no QABAGE defect                        34.0%  (17/50)
    Rule decisions: 135; Jev undecided items: 154; decided by the LLM: 145 (flagged ⚠ for optional human review).
    ✓ • 196ms

## Assistant

Assessed 9 files independently (50 scenarios), excluding parameters. Per-file results: [Excel workbook](/app/qabage.xlsx) · [JSON report](/app/qabage.json).

| Attribute | Satisfied scenarios, pooled |
|---|---:|
| Integrity | 49/50 (98%) |
| Essentiality | 44/50 (88%) |
| Singularity | 34/50 (68%) |
| Uniqueness | 48/50 (96%) |
| Completeness | 42/50 (84%) |
| Clarity | 33/50 (66%) |
| Focus | 43/50 (86%) |
| Ubiquity | 43/50 (86%) |

17/50 scenarios had no QABAGE defect. **54 scenario-attribute verdicts carry ⚠**, based on 145 LLM item decisions. Validation passed; one Jev call failed, but every item received a successful answer.

╭────────────────────────────────────────────╮
│                                            │
│     Codex Token Usage Report - Session     │
│                                            │
╰────────────────────────────────────────────╯

┌─────────────────────────────────────────────────────────────────────────────┬───────────────┬───────────┬───────────┬────────────┬───────────────┬─────────────┬───────────────┬─────────────┐
│ Session                                                                     │ Models        │     Input │    Output │  Reasoning │  Cache Create │  Cache Read │  Total Tokens │  Cost (USD) │
├─────────────────────────────────────────────────────────────────────────────┼───────────────┼───────────┼───────────┼────────────┼───────────────┼─────────────┼───────────────┼─────────────┤
│ 2026/10/14/rollout-2026-10-14T09-03-32-01a139a7-0fd6-7fd2-9b8c-6309dedd6d13 │ - gpt-6.1-sol │    38,667 │     7,378 │      1,865 │             0 │     375,680 │       421,725 │       $0.19 │
├─────────────────────────────────────────────────────────────────────────────┼───────────────┼───────────┼───────────┼────────────┼───────────────┼─────────────┼───────────────┼─────────────┤
│ Total                                                                       │               │    38,667 │     7,378 │      1,865 │             0 │     375,680 │       421,725 │       $0.19 │
└─────────────────────────────────────────────────────────────────────────────┴───────────────┴───────────┴───────────┴────────────┴───────────────┴─────────────┴───────────────┴─────────────┘

Session: 2026/10/14/rollout-2026-10-14T09-03-32-01a139a7-0fd6-7fd2-9b8c-6309dedd6d13
  Duration:      5.2 min
  Input tokens:  38,667
  Output tokens: 7,378
  Cached tokens: 375,680
  Total tokens:  421,725
  Est. cost:     $0.188682