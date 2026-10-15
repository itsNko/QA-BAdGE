"""
plan.py — turn parsed feature files into (1) rule decisions and (2) the questions to ask, with
the state each one is judged on (the packets show these states).
Everything is planned in `prepare`; nothing the LLM writes changes which questions exist.

Each question's state is the smallest self-sufficient unit (context rot: accuracy drops when the state
holds material the question does not need):
  background call : feature header + Background                      -> role of each Background step
  scenario call   : feature header + Background + scenario            -> every per-step and per-scenario
                    question that may depend on literal values
  wording call    : the same unit with literal values masked as ⟨value⟩ / ⟨n⟩ (literals = exclude)
                    -> jargon and imperative, which judge wording, not data
  pair call       : feature header + Background + scenarios A and B   -> Uniqueness, and whether one
                    scenario's outcome establishes a starting state the other depends on
  suite pair call : both feature headers + scenarios A and B of two files of one suite
                    -> Uniqueness across files (sub-measure)
  term call       : steps using each term, for a batch of candidate pairs -> Ubiquity

An item is one question about one unit. Item ids read left to right, e.g.
  F01:SC03:S2:vague    F01:SC03:S2:new_action    F01:SC02~SC05:duplicate
  F01:SC03:R1:ungrounded_reference    F01:SC03:S4<SC01:establishes   (does SC01 establish S4's state?)
  F01:SC02~F04:SC01:duplicate (across files)    U1:article|post:same_concept
"""
import json
from itertools import combinations

import config
import parse
import questions as Q
import rules
import terms

STAGE_OF_ROLE = {"context": "Given", "event": "When", "outcome": "Then"}


# ---------------------------------------------------------------------------
# Rendering units as judge state
# ---------------------------------------------------------------------------
def _show(text, masked):
    return parse.mask_display(text) if masked else text


def render_steps(steps, prefix, masked=False):
    lines = []
    for sid, step in zip(rules.step_ids(steps, prefix), steps):
        line = f"{sid} {step['kw']} {_show(step['text'], masked)}"
        if step.get("argument"):
            line += "\n    " + _show(step["argument"], masked).replace("\n", "\n    ")
        lines.append(line)
    return lines


def render_scenario(scenario, masked=False):
    unit = {"title": _show(scenario["title"], masked), "kind": scenario["kind"],
            "steps": render_steps(scenario["steps"], "S", masked)}
    if scenario["examples"] and not masked:
        unit["examples"] = [{"columns": ex["headers"], "first_rows": ex["rows"][:3]} for ex in scenario["examples"]]
    return unit


def feature_header(doc, masked=False):
    return {"title": _show(doc["title"] or "", masked), "description": _show(doc["description"], masked)}


def base_state(doc, masked=False):
    state = {"feature": feature_header(doc, masked)}
    if doc["background"]:
        state["background"] = render_steps(doc["background"], "B", masked)
    return state


# ---------------------------------------------------------------------------
def new_item(item_id, fid, question, unit, **refs):
    attribute = refs.pop("attribute", None) or Q.ATTRIBUTE_OF[question]
    return {"id": item_id, "fid": fid, "question": question, "attribute": attribute, "unit": unit, **refs}


def rule_item(item_id, fid, question, unit, label, flagged, **refs):
    item = new_item(item_id, fid, question, unit, **refs)
    item.update(decided_by="rule", label=label, flagged=flagged,
                confidence=1.0, low_confidence=False, needs_llm=False)
    return item


def question_tokens(question):
    return len(json.dumps(question)) // 4


def split_call(call):
    """Keep state + questions under config.MAX_TOKENS_PER_CALL: split big batches on the same state."""
    budget = config.MAX_TOKENS_PER_CALL - len(json.dumps(call["state"])) // 4
    chunks, current, size = [], {}, 0
    for qid, question in call["questions"].items():
        cost = question_tokens(question)
        if current and size + cost > budget:
            chunks.append(current)
            current, size = {}, 0
        current[qid] = question
        size += cost
    chunks.append(current)
    if len(chunks) == 1:
        return [call]
    return [{**call, "call_id": f"{call['call_id']}#{i}", "questions": chunk} for i, chunk in enumerate(chunks, 1)]


class Planner:
    """Collects rule items, judged items and calls; `ask` registers one question on one call."""

    def __init__(self):
        self.rule_items, self.judged_items, self.calls = [], [], []

    def call(self, call_id, kind, fid, state):
        call = {"call_id": call_id, "kind": kind, "fid": fid, "state": state, "questions": {}}
        self.calls.append(call)
        return call

    def ask(self, call, item_id, question_key, question, unit, fid, **refs):
        call["questions"][item_id] = question
        self.judged_items.append(new_item(item_id, fid, question_key, unit, call_id=call["call_id"], **refs))

    def rule(self, *args, **kwargs):
        self.rule_items.append(rule_item(*args, **kwargs))

    def finish(self):
        """Drop empty calls, split large ones, and point every item at the chunk that carries it."""
        split = [chunk for call in self.calls if call["questions"] for chunk in split_call(call)]
        chunk_of = {qid: chunk["call_id"] for chunk in split for qid in chunk["questions"]}
        for item in self.judged_items:
            item["call_id"] = chunk_of[item["id"]]
        return self.rule_items, self.judged_items, split


# ---------------------------------------------------------------------------
# One feature file
# ---------------------------------------------------------------------------
def plan_file(file, planner, literals):
    fid, doc = file["fid"], file["doc"]
    masked = literals == "exclude"

    # -- Background: roles only (Integrity, diagnostic) ------------------------
    if doc["background"]:
        call = planner.call(f"{fid}:BG", "background", fid, base_state(doc))
        for step_id, step in zip(rules.step_ids(doc["background"], "B"), doc["background"]):
            planner.ask(call, f"{fid}:BG:{step_id}:role", "role", Q.role(step_id), "step", fid,
                        sid="BG", step=step_id, keyword_stage=step["stage"])

    # -- Scenarios ----------------------------------------------------------------
    for sc in doc["scenarios"]:
        sid, prefix = sc["sid"], f"{fid}:{sc['sid']}"
        verdict = rules.integrity(sc)
        planner.rule(f"{prefix}:integrity", fid, "integrity", "scenario",
                     "integrous" if verdict["ok"] else "missing " + ", ".join(verdict["missing"]),
                     not verdict["ok"], sid=sid, attribute="Integrity")
        for comment in rules.comments_in_body(sc):
            planner.rule(f"{prefix}:L{comment['line']}:comment", fid, "comment_in_body", "scenario",
                         comment["text"], True, sid=sid, attribute="Essentiality")
        if rules.second_when_then_block(sc):
            planner.rule(f"{prefix}:second_block", fid, "second_when_then_block", "scenario",
                         "When after Then", True, sid=sid, attribute="Singularity")
        for name in rules.undefined_placeholders(sc):
            planner.rule(f"{prefix}:placeholder:{name}", fid, "undefined_placeholder", "scenario",
                         f"<{name}> has no Examples column", True, sid=sid, attribute="Completeness")

        call = planner.call(prefix, "scenario", fid, {**base_state(doc), "scenario": render_scenario(sc)})
        wording = (planner.call(f"{prefix}#wording", "scenario_wording", fid,
                                {**base_state(doc, masked=True), "scenario": render_scenario(sc, masked=True)})
                   if masked else call)
        dimensions = rules.steps_by_dimension(sc)

        for step_id, step in zip(rules.step_ids(sc["steps"]), sc["steps"]):
            refs = {"sid": sid, "step": step_id}
            planner.ask(call, f"{prefix}:{step_id}:role", "role", Q.role(step_id), "step", fid,
                        keyword_stage=step["stage"], **refs)
            planner.ask(call, f"{prefix}:{step_id}:extraneous", "extraneous", Q.extraneous(step_id), "step", fid, **refs)
            vague_rule = (("unstated_value" if rules.unstated_value(step) else None)
                          or ("unbound_placeholder" if rules.unbound_placeholder(step, sc) else None)
                          or ("fragment" if rules.fragment(step) else None))
            if vague_rule:
                planner.rule(f"{prefix}:{step_id}:vague", fid, "vague", "step", "vague", True, rule=vague_rule, **refs)
            else:
                planner.ask(call, f"{prefix}:{step_id}:vague", "vague", Q.vague(step_id), "step", fid, **refs)
            if rules.jargon_by_rule(step, literals):
                planner.rule(f"{prefix}:{step_id}:jargon", fid, "jargon", "step", "jargon", True,
                             rule="technical_token", **refs)
            else:
                planner.ask(wording, f"{prefix}:{step_id}:jargon", "jargon", Q.jargon(step_id), "step", fid, **refs)
            if rules.imperative_by_rule(step, literals):
                planner.rule(f"{prefix}:{step_id}:imperative", fid, "imperative", "step", "imperative", True,
                             rule="interface_verb", **refs)
            else:
                planner.ask(wording, f"{prefix}:{step_id}:imperative", "imperative", Q.imperative(step_id),
                            "step", fid, **refs)
            # Essentiality (b): per step, counted in code (2+ actions in one dimension)
            if step["stage"] == "When" and len(dimensions["When"]) >= 2:
                planner.ask(call, f"{prefix}:{step_id}:new_action", "new_action", Q.new_action(step_id),
                            "step", fid, **refs)
            if step["stage"] == "Given" and len(dimensions["Given"]) >= 2:
                planner.ask(call, f"{prefix}:{step_id}:given_action", "given_action", Q.given_action(step_id),
                            "step", fid, **refs)
            # Singularity and Completeness (B): per Then step
            if step["stage"] == "Then":
                planner.ask(call, f"{prefix}:{step_id}:separate_result", "separate_result",
                            Q.separate_result(step_id), "step", fid, **refs)
                planner.ask(call, f"{prefix}:{step_id}:unstated_starting_state", "unstated_starting_state",
                            Q.unstated_starting_state(step_id), "step", fid, **refs)

        # Completeness (A): definite references in context and event, grounded by code first
        for n, (index, step_id, phrase) in enumerate(rules.references(sc), 1):
            refs = {"sid": sid, "step": step_id, "reference": phrase["text"]}
            source = rules.ground_reference(phrase, index, sc, doc)
            if source:
                planner.rule(f"{prefix}:R{n}:reference", fid, "reference_grounded", "reference",
                             f"grounded: {source}", False, attribute="Completeness", **refs)
            else:
                planner.ask(call, f"{prefix}:R{n}:ungrounded_reference", "ungrounded_reference",
                            Q.ungrounded_reference(phrase["text"], step_id), "reference", fid, **refs)

        if dimensions["When"]:
            planner.ask(call, f"{prefix}:multi_purpose_events", "multi_purpose_events", Q.multi_purpose_events(),
                        "scenario", fid, sid=sid)
        planner.ask(call, f"{prefix}:purpose_unidentifiable", "purpose_unidentifiable", Q.purpose_unidentifiable(),
                    "scenario", fid, sid=sid)

    # -- Pairs of scenarios in this file -----------------------------------------------
    pairs = list(combinations(doc["scenarios"], 2))
    file["pairs_total"] = len(pairs)
    if len(pairs) > config.MAX_PAIRS_PER_FEATURE:
        pairs = sorted(pairs, key=lambda p: rules.lexical_similarity(*p), reverse=True)[:config.MAX_PAIRS_PER_FEATURE]
    file["pairs_judged"] = len(pairs)
    providers = {}   # (dependent sid, step id) -> provider scenarios (Completeness B)
    for sc in doc["scenarios"]:
        for step_id, step in zip(rules.step_ids(sc["steps"]), sc["steps"]):
            if step["stage"] == "Then":
                for other in rules.outcome_providers(sc, step, doc):
                    providers.setdefault((sc["sid"], other["sid"]), []).append(step_id)

    judged_ids = {(a["sid"], b["sid"]) for a, b in pairs}
    for a, b in combinations(doc["scenarios"], 2):
        judged = (a["sid"], b["sid"]) in judged_ids
        prefix = f"{fid}:{a['sid']}~{b['sid']}"
        call = planner.call(prefix, "pair", fid,
                            {**base_state(doc), "scenario_A": render_scenario(a), "scenario_B": render_scenario(b)})
        pair_refs = {"sid": a["sid"], "sid_b": b["sid"], "scope": "feature"}
        if judged:
            by_rule = rules.duplicate_by_rule(a, b)
            if by_rule:
                planner.rule(f"{prefix}:duplicate", fid, "duplicate", "pair", by_rule, True, **pair_refs)
            else:
                planner.ask(call, f"{prefix}:duplicate", "duplicate", Q.duplicate(), "pair", fid, **pair_refs)
            if rules.same_title_by_rule(a, b):
                planner.rule(f"{prefix}:titles_same", fid, "titles_same", "pair", "same_title", True, **pair_refs)
            elif a["title"].strip() and b["title"].strip():
                planner.ask(call, f"{prefix}:titles_same", "titles_same", Q.titles_same(), "pair", fid, **pair_refs)
        for dependent, provider, dep_letter, prov_letter in ((a, b, "A", "B"), (b, a, "B", "A")):
            for step_id in providers.get((dependent["sid"], provider["sid"]), []):
                planner.ask(call, f"{fid}:{dependent['sid']}:{step_id}<{provider['sid']}:establishes", "establishes",
                            Q.establishes(dep_letter, step_id, prov_letter), "provider", fid,
                            sid=dependent["sid"], step=step_id, sid_b=provider["sid"])


# ---------------------------------------------------------------------------
# Across files of one suite: Uniqueness sub-measure
# ---------------------------------------------------------------------------
def plan_suite_pairs(state, planner):
    for suite_key, suite_name in state["suite_keys"].items():
        files = [f for f in state["files"] if f["suite"] == suite_name]
        pairs = [(fa, a, fb, b) for fa, fb in combinations(files, 2)
                 for a in fa["doc"]["scenarios"] for b in fb["doc"]["scenarios"]]
        total = len(pairs)
        if total > config.MAX_CROSS_FILE_PAIRS_PER_SUITE:
            pairs = sorted(pairs, key=lambda p: rules.lexical_similarity(p[1], p[3]),
                           reverse=True)[:config.MAX_CROSS_FILE_PAIRS_PER_SUITE]
        state.setdefault("cross_file_pairs", {})[suite_key] = {"total": total, "judged": len(pairs)}
        for fa, a, fb, b in pairs:
            prefix = f"{fa['fid']}:{a['sid']}~{fb['fid']}:{b['sid']}"
            refs = {"sid": a["sid"], "fid_b": fb["fid"], "sid_b": b["sid"], "scope": "suite", "suite": suite_key}
            by_rule = rules.duplicate_by_rule(a, b)
            if by_rule:
                planner.rule(f"{prefix}:duplicate", fa["fid"], "duplicate", "pair", by_rule, True, **refs)
                continue
            state_ab = {"feature_A": feature_header(fa["doc"]), "scenario_A": render_scenario(a),
                        "feature_B": feature_header(fb["doc"]), "scenario_B": render_scenario(b)}
            call = planner.call(prefix, "suite_pair", fa["fid"], state_ab)
            planner.ask(call, f"{prefix}:duplicate", "duplicate", Q.duplicate(), "pair", fa["fid"], **refs)


# ---------------------------------------------------------------------------
# Ubiquity: deterministic candidate pairs, batched per suite
# ---------------------------------------------------------------------------
def plan_terms(state, planner):
    for suite_key, suite_name in state["suite_keys"].items():
        files = [f for f in state["files"] if f["suite"] == suite_name]
        index = terms.suite_terms(files)
        candidates, mode = terms.candidate_pairs(index)
        state.setdefault("terms", {})[suite_key] = {
            "terms": {t: {k: v for k, v in info.items() if k != "examples"} for t, info in index["terms"].items()},
            "candidates": len(candidates), "mode": mode}
        for n in range(0, len(candidates), config.TERM_PAIRS_PER_CALL):
            batch = candidates[n:n + config.TERM_PAIRS_PER_CALL]
            involved = sorted({t for pair in batch for t in pair})
            call = planner.call(f"{suite_key}:T{n // config.TERM_PAIRS_PER_CALL + 1}", "term_pairs", None,
                                {"steps_using_each_term": {t: index["terms"][t]["examples"] for t in involved}})
            for a, b in batch:
                planner.ask(call, f"{suite_key}:{a}|{b}:same_concept", "same_concept", Q.same_concept(a, b),
                            "term_pair", None, suite=suite_key, terms=[a, b], source=mode)


def plan_all(state, literals):
    planner = Planner()
    for file in state["files"]:
        plan_file(file, planner, literals)
    plan_suite_pairs(state, planner)
    plan_terms(state, planner)
    return planner.finish()
