"""
excel.py — write the workbook from the aggregated results. No model writes any cell.

Sheet order
  Summary                 every feature x every attribute, pooled totals, run cost/time
  F01 <file> ...          one sheet per feature file, top to bottom:
                            1 overall measures (official parser + gherkin-lint)
                            2 QABAGE attributes (+ sub-measures)
                            3 scenario verdicts (verdict + confidence per attribute)
                            4 scenario breakdown (every scenario-level decision)
                            5 step breakdown (every step-level decision)
                            6 Uniqueness pairs in this file, then across files of the suite
                            7 Completeness: references (A) and starting states (B)
  Terms <suite> ...       Ubiquity: non-preferred terms (confirmed pairs), groups, every checked pair, every term
  Method                  definitions, every Jev question verbatim, thresholds

Decision cells read "label (p=0.82)". p is Jev's mean probability of the defect over its samples.
"(rule)" = decided by code. "LLM" = Jev left the item undecided and the LLM decided it; such cells
carry ⚠ and the LLM's reason is in the next column or the breakdown.
"""
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

import config
import questions as Q
from aggregate import ATTRIBUTES, SUB_MEASURES

BOLD, TITLE = Font(bold=True), Font(bold=True, size=14)
SECTION = Font(bold=True, size=12, color="FFFFFF")
SECTION_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FILL = PatternFill("solid", fgColor="D9E1F2")
BAD, GOOD, UNSURE = (PatternFill("solid", fgColor=c) for c in ("F8CBAD", "C6EFCE", "FFEB9C"))
WRAP = Alignment(wrap_text=True, vertical="top")

GRANULARITY = {
    "Integrity": "scenario (rule); step roles by Jev (diagnostic)",
    "Essentiality": "scenario; (a) per step; (b) per When / Given step, counted",
    "Singularity": "scenario; outcome per Then step",
    "Uniqueness": "pair of scenarios in this file -> scenario; titles per pair; across files of the suite (sub-measure)",
    "Completeness": "scenario; (A) per reference, (B) per Then step",
    "Clarity": "step -> scenario",
    "Focus": "step and scenario -> scenario",
    "Ubiquity": "term pair in the suite -> scenario",
}
HOW = {
    "Integrity": "Rule: the scenario has a context (Given or Background), an event (When) and an outcome (Then).",
    "Essentiality": "Violated by a # comment in the scenario, a step with extra material, two or more When steps that are separate actions, or two or more Given steps that are actions. An And step is never a defect by itself.",
    "Singularity": "Violated by a second When-Then block (rule), an event triggering several behaviours, or a Then step asserting a result that could be verified in its own scenario (the paper's decomposition, Sect. 4.3).",
    "Uniqueness": "Violated when another scenario in the file is a full or semantic duplicate (same / same_data_varies). Duplicates across files of the suite are a separate sub-measure.",
    "Completeness": "Violated by an undefined Outline placeholder, a reference nothing introduces and a reader cannot assume (A), or a result that depends on an unstated starting state no other scenario establishes (B).",
    "Clarity": "Violated by a vague step or a step with jargon.",
    "Focus": "Violated by an imperative step, or when the validated requirement cannot be identified.",
    "Ubiquity": "Violated when the scenario uses a non-preferred name of a concept the suite names inconsistently.",
}


class Sheet:
    """Writes sections top to bottom and remembers column widths."""

    def __init__(self, ws):
        self.ws, self.row, self.widths = ws, 1, {}

    def title(self, text, subtitle=None):
        self.ws.cell(self.row, 1, text).font = TITLE
        self.row += 1
        if subtitle:
            self.ws.cell(self.row, 1, subtitle).alignment = Alignment(wrap_text=False)
            self.row += 1
        self.row += 1

    def section(self, text, note=None):
        cell = self.ws.cell(self.row, 1, text)
        cell.font, cell.fill = SECTION, SECTION_FILL
        self.row += 1
        if note:
            self.ws.cell(self.row, 1, note).font = Font(italic=True)
            self.row += 1

    def table(self, headers, rows, fills=None, widths=None, percent_cols=()):
        for col, header in enumerate(headers, 1):
            cell = self.ws.cell(self.row, col, header)
            cell.font, cell.fill, cell.alignment = BOLD, HEADER_FILL, WRAP
        self.row += 1
        for r, values in enumerate(rows):
            for col, value in enumerate(values, 1):
                cell = self.ws.cell(self.row, col, value)
                cell.alignment = WRAP
                if col - 1 in percent_cols and isinstance(value, (int, float)):
                    cell.number_format = "0.0%"
                fill = fills(r, col - 1, value) if fills else None
                if fill:
                    cell.fill = fill
            self.row += 1
        if not rows:
            self.ws.cell(self.row, 1, "(none)").font = Font(italic=True)
            self.row += 1
        for col, width in enumerate(widths or [], 1):
            self.widths[col] = max(self.widths.get(col, 0), width)
        self.row += 1

    def finish(self):
        for col, width in self.widths.items():
            self.ws.column_dimensions[get_column_letter(col)].width = width


# ---------------------------------------------------------------------------
# Cell helpers
# ---------------------------------------------------------------------------
def pct(measure):
    """A share as a fraction (formatted as %), or n/a when nothing was assessed."""
    return "n/a" if measure["pct"] is None else measure["pct"] / 100


def verdict_text(v):
    if v is None:
        return "n/a"
    return "violated" if v["violated"] else "satisfied"


def verdict_fill(value):
    return {"violated": BAD, "satisfied": GOOD}.get(value)


def evidence(item):
    """Where a decision came from: rule, LLM (with Jev's leaning p), or Jev's mean p / confidence."""
    if item["decided_by"] == "rule":
        return "rule"
    if item["decided_by"] in ("llm", "jev+llm"):
        return "LLM ⚠" + (f", Jev p={item['p']:.2f}" if item.get("p") is not None else ", no Jev answer")
    if item.get("p") is not None:
        return f"p={item['p']:.2f}"
    return f"conf={item['confidence']:.2f}" if item.get("confidence") is not None else "-"


def fmt_p(item):
    if item is None:
        return None
    flag = " ⚠" if item.get("low_confidence") and item["decided_by"] == "jev" else ""
    return f"{item['label']} ({evidence(item)}{flag})"


def index(items, *keys):
    return {tuple(i.get(k) for k in keys): i for i in items}


def conf_text(v):
    if v is None:
        return "-"
    conf = "-" if v["confidence"] is None else f"{v['confidence']:.2f}"
    return conf + (" ⚠" if v["low_confidence"] else "")


# ---------------------------------------------------------------------------
def write_summary(wb, results):
    s = Sheet(wb.active)
    s.ws.title = "Summary"
    run = results["run"]
    s.title("QABAGE quality of Gherkin scenarios",
            "MOCK RUN — pseudo-random answers, NOT a real analysis" if run.get("mock") else
            f"Jev model: {', '.join(run['jev'].get('models', []))}   Scope: {run['scope']}   Literals: {run['literals']}")
    s.section("Attributes per feature (share of scenarios that satisfy each attribute)",
              "Unit: scenario. ⚠ columns count verdicts that depend on an LLM decision (Jev undecided): optional human review.")
    headers = ["Feature", "File", "Suite", "Scenarios", "Written steps", "Lint violations"]
    headers += [h for a in ATTRIBUTES for h in (a, f"{a} ⚠")] + ["No defect"]
    rows = []
    for f in results["summary"]["features"]:
        row = [f["fid"], f["path"], f["suite"], f["scenarios"], f["written_steps"], f["lint_violations"]]
        for a in ATTRIBUTES:
            row += [pct(f["attributes"][a]), f["attributes"][a]["low_confidence"]]
        rows.append(row + [pct(f["no_defect"])])
    pooled = results["summary"]["pooled"]
    total = ["ALL", "(pooled over scenarios)", "", sum(r[3] for r in rows), sum(r[4] for r in rows),
             sum(r[5] or 0 for r in rows)]
    for a in ATTRIBUTES:
        total += [pct(pooled[a]), pooled[a]["low_confidence"]]
    rows.append(total + [pct(pooled["Scenarios with no QABAGE defect"])])
    percent = {6 + 2 * n for n in range(len(ATTRIBUTES))} | {len(headers) - 1}
    s.table(headers, rows, widths=[8, 34, 10, 10, 10, 10] + [12, 5] * len(ATTRIBUTES) + [10], percent_cols=percent)
    s.section("Sub-measures (pooled)")
    s.table(["Sub-measure", "Satisfied", "Assessed", "%", "⚠"],
            [[n, pooled[n]["satisfied"], pooled[n]["assessed"], pct(pooled[n]), pooled[n]["low_confidence"]]
             for n in SUB_MEASURES], percent_cols={3}, widths=[40, 10, 10, 10, 6])
    s.section("Ubiquity: groups of synonymous terms per suite")
    s.table(["Suite", "Groups named with 2+ terms"],
            [[k, n] for k, n in results["summary"]["inconsistent_concepts"].items()])
    s.section("Run")
    jev = run["jev"]
    s.table(["Measure", "Value"], [
        ["Jev samples per item (mean of samples)", run["settings"]["samples"]],
        ["Jev calls incl. samples (failed)", f"{jev['calls']} ({jev['failed_calls']})"],
        ["Jev input tokens" + (" (partly estimated)" if jev["tokens_estimated"] else ""), jev["input_tokens"]],
        ["Jev cost (USD, at $%.3f/MTok input)" % config.PRICE_PER_MILLION_INPUT_TOKENS, jev["cost_usd"]],
        ["Jev wall time (s) / mean call latency (s)", f"{jev['wall_seconds']} / {jev['mean_call_latency_s']}"],
        ["Items decided by rule", run["rule_items"]],
        ["Items answered by Jev: violated / correct / undecided", f"{jev['violated']} / {jev['correct']} / {jev['undecided']}"],
        ["Items decided by the LLM (undecided or unanswered; flagged ⚠)", run["llm_items"]],
        ["Band margin per attribute", ", ".join(f"{a} {m}" for a, m in run["settings"]["band_margin"].items())],
        ["Linguistic model", f"spaCy {run['nlp']['spacy']}, {run['nlp']['model']} {run['nlp']['model_version']}"],
    ], widths=[45, 60])
    s.finish()


def write_feature(wb, f):
    s = Sheet(wb.create_sheet(f"{f['fid']} {f['path'].split('/')[-1]}"[:31]))
    s.title(f"{f['fid']}  {f['path']}", f"Feature: {f['title'] or '(untitled)'}   Suite: {f['suite']}")
    o = f["overall"]

    s.section("1. Overall measures (official Cucumber parser and gherkin-lint)")
    s.table(["Measure", "Value"], [
        ["Valid Gherkin (official parser)", "yes" if o["parse_valid"] else "NO: " + "; ".join(e["message"] for e in o["parse_errors"])],
        ["Scenarios (of which Scenario Outlines)", f"{o['scenarios']} ({o['scenario_outlines']})"],
        ["Background steps", o["background_steps"]], ["Scenario steps", o["scenario_steps"]],
        ["Written steps (Background once + scenarios)", o["written_steps"]],
        ["Steps per scenario: mean / median / max", f"{o['steps_per_scenario_mean']} / {o['steps_per_scenario_median']} / {o['steps_per_scenario_max']}"],
        ["Effective steps per scenario, incl. Background (mean)", o["effective_steps_per_scenario_mean"]],
        ["gherkin-lint violations", o["lint_violations"] if o["lint_violations"] is not None else "n/a (invalid file)"],
        ["gherkin-lint violations per 100 written steps", o["lint_violations_per_100_steps"]],
        ["gherkin-lint violations by rule", ", ".join(f"{k}: {v}" for k, v in o["lint_by_rule"].items()) or "-"],
    ], widths=[48, 60])

    s.section("2. QABAGE attributes", "Share of scenarios that satisfy each attribute at its granularity. ⚠ = depends on an LLM decision.")
    m = f["measures"]
    rows = [[a, GRANULARITY[a], m[a]["satisfied"], m[a]["assessed"], pct(m[a]), m[a]["low_confidence"],
             ", ".join(f"{k}: {v}" for k, v in m[a]["decided_by"].items()), HOW[a]] for a in ATTRIBUTES]
    s.table(["Attribute", "Granularity", "Satisfied", "Assessed", "%", "⚠", "Decided by", "How"],
            rows, widths=[26, 30, 10, 10, 8, 10, 22, 70], percent_cols={4})
    sub = [name for name in m if name not in ATTRIBUTES]
    s.table(["Sub-measure", "Satisfied", "Assessed", "%", "⚠"],
            [[n, m[n]["satisfied"], m[n]["assessed"], pct(m[n]), m[n].get("low_confidence", "")] for n in sub],
            percent_cols={3})

    s.section("3. Scenario verdicts", "Confidence: for a violation, the strongest defect; for a pass, the weakest decision. ⚠ = depends on an LLM decision.")
    headers = ["Scenario", "Line", "Title"] + [h for a in ATTRIBUTES for h in (a, "conf")] + ["Defects"]
    rows = []
    for sc in f["scenarios"]:
        row = [sc["sid"], sc["line"], sc["title"]]
        for a in ATTRIBUTES:
            v = sc["verdicts"][a]
            row += [verdict_text(v), conf_text(v)]
        rows.append(row + [len(sc["defects"])])
    s.table(headers, rows, fills=lambda r, c, v: verdict_fill(v), widths=[9, 6, 34] + [11, 8] * len(ATTRIBUTES) + [8])

    write_scenario_breakdown(s, f)
    write_step_breakdown(s, f)
    write_pairs(s, f)
    write_completeness(s, f)
    s.finish()


def write_scenario_breakdown(s, f):
    s.section("4. Scenario breakdown", "Every scenario-level decision. p = Jev's mean probability that the defect is present.")
    items = f["items"]
    by = index(items, "sid", "question")
    headers = ["Scenario", "Integrity: missing (rule)", "Integrity (semantic): P context / event / outcome",
               "Ess. (a) # comments", "Ess. (a) steps with extra material", "Ess. (b) actions in When (of When steps)",
               "Ess. (b) actions in Given (of Given steps)", "Steps G/W/T",
               "Sing. 2nd When-Then block", "Sing. multi-purpose events", "Sing. Then steps with a separate result",
               "Compl. (A) references not grounded", "Compl. (B) unstated starting states", "Compl. undefined placeholders",
               "Uniqueness across files (suite)", "Focus: purpose unidentifiable", "Ubiquity: non-preferred terms"]
    rows = []
    for sc in f["scenarios"]:
        sid = sc["sid"]
        own = [i for i in items if i.get("sid") == sid]
        semantic = sc["sub"]["Integrity (semantic, Jev roles)"]
        dims = sc["dimension_steps"]
        ubiquity = sc["verdicts"]["Ubiquity"]
        cross = sc["sub"]["Uniqueness across files (suite)"]
        states = [x for x in f["starting_state_findings"] if x["sid"] == sid and x["flagged"]]
        rows.append([
            sid, by[(sid, "integrity")]["label"],
            " / ".join(f"{semantic['presence'][p]:.2f}" for p in ("context", "event", "outcome")) if semantic else "-",
            "; ".join(i["label"] for i in own if i["question"] == "comment_in_body") or "-",
            ", ".join(f"{i['step']} ({evidence(i)})" for i in own if i["question"] == "extraneous" and i["flagged"]) or "-",
            f"{sc['event_actions']} of {dims['When']}" if sc["event_actions"] is not None else "-",
            f"{sc['given_actions']} of {dims['Given']}" if sc["given_actions"] is not None else "-",
            f"{dims['Given']}/{dims['When']}/{dims['Then']}",
            "yes" if (sid, "second_when_then_block") in by else "no",
            fmt_p(by.get((sid, "multi_purpose_events"))) or "-",
            ", ".join(f"{i['step']} ({evidence(i)})" for i in own if i["question"] == "separate_result" and i["flagged"]) or "-",
            ", ".join(f"'{i['reference']}' {i['step']} ({evidence(i)})" for i in own
                      if i["question"] == "ungrounded_reference" and i["flagged"]) or "-",
            ", ".join(x["step"] for x in states) or "-",
            ", ".join(i["label"].split()[0] for i in own if i["question"] == "undefined_placeholder") or "-",
            verdict_text(cross) if cross else "n/a",
            fmt_p(by.get((sid, "purpose_unidentifiable"))) or "-",
            ", ".join(ubiquity["evidence"]) if ubiquity and ubiquity["violated"] else "-",
        ])
    s.table(headers, rows, widths=[9] + [16] * (len(headers) - 1))


STEP_QUESTIONS = [("extraneous", "Extra material"), ("new_action", "New action (When)"),
                  ("given_action", "Action (Given)"), ("separate_result", "Separate result (Then)"),
                  ("unstated_starting_state", "Unstated starting state (Then)"), ("vague", "Vague"),
                  ("jargon", "Jargon"), ("imperative", "Imperative")]


def write_step_breakdown(s, f):
    s.section("5. Step breakdown",
              "Role: what Jev says the step describes, versus its keyword (diagnostic). LLM reasons are given for every item Jev left undecided.")
    items = f["items"]
    by = index([i for i in items if i["unit"] == "step"], "sid", "step", "question")
    headers = ["Scenario", "Step", "Keyword", "Stage", "Text", "Role (Jev)", "Role conf", "Matches keyword"]
    headers += [name for _, name in STEP_QUESTIONS] + ["LLM reasons"]
    rows = []
    for sid, steps, prefix in [("BG", f["background"], "B")] + [(sc["sid"], sc["steps"], "S") for sc in f["scenarios"]]:
        for n, step in enumerate(steps, 1):
            step_id = f"{prefix}{n}"
            role = by.get((sid, step_id, "role"))
            decisions = [by.get((sid, step_id, q)) for q, _ in STEP_QUESTIONS]
            reasons = " | ".join(f"{d['question']}: {d['reason']}" for d in decisions if d and d.get("reason"))
            rows.append([
                sid, step_id, step["kw"], step["stage"], step["text"],
                role["label"] if role and role.get("label") else "-",
                f"{role['confidence']:.2f}{' ⚠' if role['low_confidence'] else ''}" if role and role.get("confidence") is not None else "-",
                ("no" if role["flagged"] else "yes") if role and role.get("label") else "-",
                *(fmt_p(d) or "-" for d in decisions), reasons or "-",
            ])
    s.table(headers, rows, fills=lambda r, c, v: BAD if c == 7 and v == "no" else None,
            widths=[9, 6, 9, 8, 50, 10, 9, 9] + [18] * len(STEP_QUESTIONS) + [50])


def write_pairs(s, f):
    pairs = [i for i in f["items"] if i["question"] == "duplicate"]
    titles = {(i["sid"], i["sid_b"]): i for i in f["items"] if i["question"] == "titles_same"}
    titles_of = {sc["sid"]: sc["title"] for sc in f["scenarios"]}
    order = {"same": 0, "same_data_varies": 1, "distinct_context": 2, "different": 3}
    pairs.sort(key=lambda i: (not i["flagged"], order.get(i["label"], 9), -(i.get("p") or 1)))

    s.section("6. Uniqueness pairs", f"Violations (same, same_data_varies) first. Pairs judged: {f['pairs_judged']} of {f['pairs_total']}."
              + (f"  Duplicate groups: {', '.join('+'.join(g) for g in f['uniqueness_groups'])}" if f["uniqueness_groups"] else ""))
    rows = []
    for i in pairs:
        probs = i.get("probabilities") or {}
        title = titles.get((i["sid"], i["sid_b"]))
        rows.append([i["sid"], i["sid_b"], titles_of[i["sid"]], titles_of[i["sid_b"]], i["label"],
                     "yes" if i["flagged"] else "no", i.get("p"),
                     ", ".join(f"{k} {v:.2f}" for k, v in probs.items()) or "(rule)",
                     fmt_p(title) or "-", evidence(i), i.get("reason", "")])
    s.table(["A", "B", "Title A", "Title B", "Relation", "Violation", "P(violation)", "Jev mean probabilities",
             "Titles same?", "Decided by", "LLM reason"], rows,
            fills=lambda r, c, v: BAD if c == 5 and v == "yes" else None, widths=[7, 7, 30, 30, 16, 9, 10, 40, 22, 16, 40])

    cross = sorted(f.get("cross_file_items", []), key=lambda i: (not i["flagged"], -(i.get("p") or 1)))
    s.section("6b. Uniqueness across files of the suite (sub-measure; the paper's Uniqueness is within one file)")
    s.table(["File A", "A", "File B", "B", "Relation", "Violation", "P(violation)", "Decided by", "LLM reason"],
            [[i["fid"], i["sid"], i["fid_b"], i["sid_b"], i["label"], "yes" if i["flagged"] else "no", i.get("p"),
              evidence(i), i.get("reason", "")] for i in cross],
            fills=lambda r, c, v: BAD if c == 5 and v == "yes" else None)


def write_completeness(s, f):
    items = f["items"]
    refs = [i for i in items if i["question"] in ("reference_grounded", "ungrounded_reference")]
    s.section("7. Completeness (A): references in context and event",
              "Grounded by code where possible (earlier step, Background, titles, description, another scenario); "
              "otherwise Jev judges whether a reader can take the reference for granted.")
    s.table(["Scenario", "Step", "Reference", "Grounded by / verdict", "Violation", "Decided by", "LLM reason"],
            [[i["sid"], i["step"], i["reference"], i["label"], "yes" if i["flagged"] else "no", evidence(i),
              i.get("reason", "")] for i in sorted(refs, key=lambda i: (i["sid"], i["step"], i["id"]))],
            fills=lambda r, c, v: BAD if c == 4 and v == "yes" else None)
    s.section("7b. Completeness (B): starting states of outcomes",
              "A Then step whose result depends on a starting state no step states, unless another scenario's outcome establishes it.")
    rows = []
    for x in f["starting_state_findings"]:
        provs = "; ".join(f"{p['sid_b']}: {p['label']} ({evidence(p)}{', moot' if p.get('moot') else ''})" for p in x["providers"])
        rows.append([x["sid"], x["step"], fmt_p(x["unstated"]), provs or "-", "yes" if x["flagged"] else "no", x["label"]])
    s.table(["Scenario", "Step", "Unstated starting state?", "Other scenarios' outcomes", "Violation", "Result"], rows,
            fills=lambda r, c, v: BAD if c == 4 and v == "yes" else None, widths=[9, 6, 30, 50, 9, 30])


def write_terms(wb, suite):
    s = Sheet(wb.create_sheet(f"Terms {suite['key']}"[:31]))
    s.title(f"Ubiquity — suite {suite['key']}: {suite['name']}", f"Files: {', '.join(suite['files'])}")
    s.section("Non-preferred terms (each one makes a scenario that uses it violate Ubiquity)",
              "A term is non-preferred when Jev confirmed it as a synonym of a term the suite uses more often (ties alphabetical).")
    s.table(["Term", "Use instead", "Evidence"],
            [[t, ", ".join(e["preferred"] for e in entries), ", ".join(e["item"] for e in entries)]
             for t, entries in suite["non_preferred"].items()], widths=[22, 30, 60])
    s.section("Groups of connected synonym pairs (for reading only; verdicts use the direct pairs above)")
    s.table(["Terms (most used first)", "Uses per term", "Evidence (Jev mean p)"],
            [[", ".join(g["terms"]), ", ".join(f"{t}: {n}" for t, n in g["uses"].items()),
              ", ".join(f"{'/'.join(i['terms'])} {evidence(i)}" for i in g["items"])]
             for g in suite["groups"]], widths=[30, 30, 60])
    s.section("Every checked term pair", f"Candidates: {suite.get('candidate_mode') or '-'}.")
    pairs = sorted(suite["pairs"], key=lambda i: (not i["flagged"], -(i.get("p") or 0)))
    s.table(["Term A", "Term B", "Synonym?", "p", "Decided by", "LLM reason"],
            [[i["terms"][0], i["terms"][1], "yes" if i["flagged"] else "no", i.get("p"), evidence(i),
              i.get("reason", "")] for i in pairs],
            fills=lambda r, c, v: BAD if c == 2 and v == "yes" else None)
    s.section("Terms extracted from the suite (noun phrases; proper names excluded)")
    s.table(["Term", "Head noun", "Steps and titles using it"],
            [[t, info["head"], info["count"]] for t, info in suite["terms"].items()], widths=[30, 20, 12])
    s.finish()


def write_method(wb, results):
    s = Sheet(wb.create_sheet("Method"))
    s.title("Method", "QABAGE (Wautelet et al.): code decides what it can, Jev judges bounded questions (averaged over samples, "
                      "three-way band), the LLM decides only what Jev leaves undecided.")
    s.section("Attributes")
    s.table(["Attribute", "Granularity", "How the scenario verdict is decided"],
            [[a, GRANULARITY[a], HOW[a]] for a in ATTRIBUTES], widths=[16, 40, 100])
    s.section("Every question Jev receives (verbatim; {step}/{A}/{B} filled per item)")
    samples = [("role", Q.role("S{n}")), ("extraneous", Q.extraneous("S{n}")), ("new_action", Q.new_action("S{n}")),
               ("given_action", Q.given_action("S{n}")), ("multi_purpose_events", Q.multi_purpose_events()),
               ("separate_result", Q.separate_result("S{n}")), ("duplicate", Q.duplicate()), ("titles_same", Q.titles_same()),
               ("ungrounded_reference", Q.ungrounded_reference("{reference}", "S{n}")),
               ("unstated_starting_state", Q.unstated_starting_state("S{n}")),
               ("establishes", Q.establishes("{A}", "S{n}", "{B}")),
               ("vague", Q.vague("S{n}")), ("jargon", Q.jargon("S{n}")), ("imperative", Q.imperative("S{n}")),
               ("purpose_unidentifiable", Q.purpose_unidentifiable()), ("same_concept", Q.same_concept("{a}", "{b}"))]
    s.table(["Question", "Attribute", "Type", "Instructions", "Options / labels (yes, no)"],
            [[key, Q.ATTRIBUTE_OF[key], q["type"], q["instructions"],
              "; ".join(f"{k}: {v}" for k, v in q["criteria"].items()) if q.get("criteria") else " / ".join(Q.LABELS[key])]
             for key, q in samples], widths=[24, 14, 8, 110, 60])
    s.section("Thresholds")
    s.table(["Setting", "Value"],
            [["Jev samples per item", results["run"]["settings"]["samples"]]]
            + [[f"Band margin: {a}", m] for a, m in results["run"]["settings"]["band_margin"].items()]
            + [["Role (diagnostic): minimum confidence", config.CHOICE_MIN_CONFIDENCE],
               ["Role (diagnostic): minimum top-2 margin", config.CHOICE_MIN_MARGIN],
               ["Max pairs per feature", config.MAX_PAIRS_PER_FEATURE],
               ["Max cross-file pairs per suite", config.MAX_CROSS_FILE_PAIRS_PER_SUITE],
               ["Term pairs judged exhaustively up to", config.TERM_PAIRS_EXHAUSTIVE_MAX],
               ["Nearest terms kept above that", config.TERM_NEIGHBOURS],
               ["Literals", results["run"]["literals"]]])
    s.finish()


def write(results, path):
    wb = Workbook()
    write_summary(wb, results)
    for feature in results["features"]:
        write_feature(wb, feature)
    for suite in results["suites"]:
        write_terms(wb, suite)
    write_method(wb, results)
    wb.save(path)
