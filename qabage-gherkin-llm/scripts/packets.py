"""
packets.py — the judge: the LLM running the skill answers every question that code cannot decide.

The planned questions (plan.py) are written into packets for the agent running the skill:
  * one packet per feature file (packets/F01.md, ...): the feature's own questions (steps,
    references, scenarios, pairs of scenarios in the file);
  * one packet per suite that needs one (packets/U01.md, ...): Uniqueness across files of the suite
    and the Ubiquity term pairs.
Each question's definition appears once per packet, in canonical form (the item's step, reference or
scenario letters are on the item line); each scenario text appears once. The texts are rendered from
the same states as qabage-gherkin-jev uses, including the masked "wording view" for jargon and
imperative items when literals are excluded.

Every item must be answered. Labels are final (no probabilities, no ⚠). A label that marks a defect
(or counts toward one) needs one specific sentence as its reason (config.REASONS = "all": every
label); validate() checks every answer before finalize uses it.
"""
import json
from pathlib import Path

import config
import plan
import questions as Q

KEYWORD_ROLE = {"Given": "context", "When": "event", "Then": "outcome"}
PACKET_DIR = "packets"
ANSWER_DIR = "answers"
INDEX = "packet_index.json"     # packet id -> {short id: item id} (never shown to the agent)

TASK = """\
Answer every item below yourself, judging each one only by its question's definition (QUESTIONS),
on the texts in this packet. Each item line gives its id, its question and its target.
  - Use one of the question's allowed labels.
  - A label marked * in QUESTIONS needs a reason: ONE specific sentence of at least {min_words} words
    about THIS text, saying what in the text decides the label (quote a word or phrase from it).
    Generic phrases are rejected, and the same sentence may be used for at most {max_same} items in
    the whole run. Other labels need no reason.
  - Items marked "wording view" are judged on the wording view of the scenario, where values are
    masked as ⟨value⟩ / ⟨n⟩.

Write ONE JSON object to {answer_path}, in one write, with every item id as a key:
  {{"q1": "<label>", "q2": {{"label": "<label*>", "reason": "<one sentence>"}}}}
Decide each item directly from the definition; do not deliberate at length, re-read this packet, or
open other files. Then go to the next packet.
"""


def answer_path(packet_id):
    return f"{ANSWER_DIR}/{packet_id}.json"


# ---------------------------------------------------------------------------
# Labels and reasons
# ---------------------------------------------------------------------------
def allowed_labels(item):
    if item["question"] == "role":
        return list(Q.role("S1")["criteria"])
    if item["question"] == "duplicate":
        return list(Q.duplicate()["criteria"])
    if item["question"] == "establishes":
        return list(Q.establishes("A", "S1", "B")["criteria"])
    return list(Q.LABELS[item["question"]])


def defect_labels(item):
    """Labels that mark a defect, or count toward one (new_action, given_action)."""
    question = item["question"]
    if question in Q.CHOICE_VIOLATIONS:
        return set(Q.CHOICE_VIOLATIONS[question])
    if question == "role":
        return set()
    return {Q.LABELS[question][0]}


def needs_reason(item, label):
    if item["question"] in Q.DIAGNOSTIC:
        return False
    if config.REASONS == "all":
        return True
    if item["question"] == "establishes":   # it only cancels a defect found by another question
        return False
    return label in defect_labels(item)


def is_defect(item, label):
    if item["question"] == "role":
        return label != KEYWORD_ROLE[item["keyword_stage"]]
    return label in defect_labels(item)


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------
def canonical_question(item):
    """(group key, question) with the item's own targets replaced by placeholders, so each
    definition is printed once however many items use it."""
    q = item["question"]
    builder = getattr(Q, q)
    if q in ("role", "extraneous", "vague", "jargon", "imperative", "new_action", "given_action",
             "separate_result", "unstated_starting_state"):
        return q, builder("<step>")
    if q == "ungrounded_reference":
        return q, builder("<reference>", "<step>")
    if q == "establishes":
        return q, builder("<dependent>", "<step>", "<provider>")
    if q == "same_concept":
        return q, builder("<term A>", "<term B>")
    return q, builder()


def render_text(state, indent=""):
    """Compact plain-text rendering of a state (no JSON punctuation to re-read)."""
    lines = []
    for key, value in state.items():
        if value in (None, "", [], {}):
            continue
        if isinstance(value, dict):
            lines.append(f"{indent}{key}:")
            lines += render_text(value, indent + "  ")
        elif isinstance(value, list):
            lines.append(f"{indent}{key}:")
            for entry in value:
                if isinstance(entry, dict):
                    lines.append(f"{indent}  - " + "; ".join(f"{k}: {v}" for k, v in entry.items()))
                else:
                    lines.append(f"{indent}  " + str(entry).replace("\n", "\n" + indent + "  "))
        else:
            lines.append(f"{indent}{key}: {value}")
    return lines


def scenario_lines(unit):
    lines = [f"title: {unit['title']}" + (f"  ({unit['kind']})" if unit["kind"] != "Scenario" else "")]
    lines += [f"  {s}".replace("\n", "\n  ") for s in unit["steps"]]
    for ex in unit.get("examples", []):
        lines.append(f"  examples: columns {ex['columns']}; first rows {ex['first_rows']}")
    return lines


def target_of(item):
    unit, question = item["unit"], item["question"]
    if unit == "step":
        view = " (wording view)" if question in ("jargon", "imperative") and item.get("wording") else ""
        return f"step {item['step']}{view}"
    if unit == "reference":
        return f"'{item['reference']}' in step {item['step']}"
    if unit == "pair":
        return "scenarios A and B"
    if unit == "provider":   # A is the earlier scenario of the pair
        dependent_is_a = item["sid"] < item["sid_b"]
        return (f"dependent = scenario {'A' if dependent_is_a else 'B'} step {item['step']}, "
                f"provider = scenario {'B' if dependent_is_a else 'A'}")
    if unit == "term_pair":
        return f"'{item['terms'][0]}' vs '{item['terms'][1]}'"
    return "the scenario"


def question_section(items):
    groups = {}
    for item in items:
        key, question = canonical_question(item)
        groups.setdefault(key, (question, item))
    lines = ["## QUESTIONS", ""]
    for key, (question, first) in groups.items():
        labels = [f"{label}*" if needs_reason(first, label) else label for label in allowed_labels(first)]
        lines += [f"### {key}  ({first['attribute']})  allowed labels: {' | '.join(labels)}", "",
                  question["instructions"]]
        if question.get("criteria") and question["type"] == "choice":
            lines += [f"- `{k}`: {v}" for k, v in question["criteria"].items()]
        lines.append("")
    return lines


class Packet:
    def __init__(self, packet_id, header):
        self.id, self.lines, self.index, self.n = packet_id, header, {}, 0

    def add(self, item, target=None):
        self.n += 1
        qid = f"q{self.n}"
        self.index[qid] = item["id"]
        key, _ = canonical_question(item)
        self.lines.append(f"{qid} | {key} | {target or target_of(item)}")


def task(packet_id):
    return TASK.format(answer_path=answer_path(packet_id), min_words=config.MIN_REASON_WORDS,
                       max_same=config.MAX_SAME_REASON)


# ---------------------------------------------------------------------------
def write_packets(work, state, calls, items):
    """Write every packet. Returns {packet id: {short id: item id}}."""
    work = Path(work)
    (work / PACKET_DIR).mkdir(parents=True, exist_ok=True)
    (work / ANSWER_DIR).mkdir(parents=True, exist_ok=True)
    masked = state["literals"] == "exclude"
    differs = {(f["fid"], sc["sid"]) for f in state["files"] for sc in f["doc"]["scenarios"]
               if masked and plan.render_scenario(sc, masked=True)["steps"] != plan.render_scenario(sc)["steps"]}
    for item in items:   # jargon and imperative are asked on the wording view (plan.py), when it differs
        if item["question"] in ("jargon", "imperative") and (item.get("fid"), item.get("sid")) in differs:
            item["wording"] = True
    total = len(state["files"])
    indexes, packets = {}, []

    for n, file in enumerate(state["files"], 1):
        fid, doc = file["fid"], file["doc"]
        own = [i for i in items if i.get("fid") == fid and i.get("scope") != "suite" and i["unit"] != "term_pair"]
        if not own:
            continue
        p = Packet(fid, [f"# Judge packet {fid} ({n} of {total} feature files): {file['rel']}", "", task(fid)])
        p.lines += question_section(own)
        p.lines += ["## FEATURE", ""] + render_text(plan.feature_header(doc))
        if doc["background"]:
            p.lines += ["background:"] + [f"  {s}" for s in plan.render_steps(doc["background"], "B")]
        p.lines.append("")
        for sc in doc["scenarios"]:
            full = plan.render_scenario(sc)
            p.lines += [f"## {sc['sid']}", *scenario_lines(full)]
            if masked:
                wording = plan.render_scenario(sc, masked=True)
                if wording["steps"] != full["steps"]:
                    p.lines += ["  wording view (values masked):"] + [f"    {s}" for s in wording["steps"]]
            p.lines.append("")
        p.lines += ["## ITEMS  (id | question | target)", ""]
        background = [i for i in own if i.get("sid") == "BG"]
        if background:
            p.lines.append("### Background")
            for item in background:
                p.add(item)
            p.lines.append("")
        for sc in doc["scenarios"]:
            group = [i for i in own if i.get("sid") == sc["sid"] and i["unit"] in ("step", "reference", "scenario")]
            if group:
                p.lines.append(f"### {sc['sid']}")
                for item in group:
                    p.add(item)
                p.lines.append("")
        pairs = {}
        for item in own:
            if item["unit"] in ("pair", "provider"):
                pairs.setdefault(tuple(sorted((item["sid"], item["sid_b"]))), []).append(item)
        if pairs:
            p.lines += ["### Pairs (scenario A is the earlier one in the file)", ""]
            for (a, b), group in pairs.items():
                p.lines.append(f"#### {a} ~ {b}   (A = {a}, B = {b})")
                for item in group:
                    p.add(item)
                p.lines.append("")
        packets.append(p)

    files = {f["fid"]: f for f in state["files"]}
    calls_by_id = {c["call_id"]: c for c in calls}
    for key, name in state["suite_keys"].items():
        cross = [i for i in items if i.get("scope") == "suite" and i.get("suite") == key]
        term_items = [i for i in items if i["unit"] == "term_pair" and i.get("suite") == key]
        if not cross and not term_items:
            continue
        members = [f["fid"] for f in state["files"] if f["suite"] == name]
        p = Packet(key, [f"# Judge packet {key} (suite '{name}': files {', '.join(members)})", "", task(key)])
        p.lines += question_section(cross + term_items)
        if cross:
            involved = sorted({(i["fid"], i["sid"]) for i in cross} | {(i["fid_b"], i["sid_b"]) for i in cross})
            p.lines += ["## SCENARIOS (each once; pairs below refer to them)", ""]
            for fid, sid in involved:
                scenario = next(s for s in files[fid]["doc"]["scenarios"] if s["sid"] == sid)
                p.lines += [f"### {fid} {sid}  (feature: {files[fid]['doc']['title'] or ''})",
                            *scenario_lines(plan.render_scenario(scenario)), ""]
            p.lines += ["## CROSS-FILE PAIRS (Uniqueness across files of the suite)", ""]
            for item in cross:
                p.add(item, f"A = {item['fid']} {item['sid']}, B = {item['fid_b']} {item['sid_b']}")
            p.lines.append("")
        if term_items:
            examples = {}
            for item in term_items:
                examples.update(calls_by_id[item["call_id"]]["state"]["steps_using_each_term"])
            p.lines += ["## TERMS (steps of this suite that use each term)", ""]
            for term in sorted(examples):
                p.lines.append(f"- {term}: " + " | ".join(examples[term]))
            p.lines += ["", "## TERM PAIRS (Ubiquity)", ""]
            for item in term_items:
                p.add(item)
            p.lines.append("")
        packets.append(p)

    for p in packets:
        (work / PACKET_DIR / f"{p.id}.md").write_text("\n".join(p.lines), encoding="utf-8")
        indexes[p.id] = p.index
    (work / INDEX).write_text(json.dumps(indexes, indent=1), encoding="utf-8")
    return indexes


# ---------------------------------------------------------------------------
def load_indexes(work):
    path = Path(work) / INDEX
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def normalize_answer(value):
    """{"label", "reason"}; a bare string is a label without a reason."""
    if isinstance(value, str):
        return {"label": value, "reason": ""}
    if isinstance(value, dict):
        return {"label": value.get("label"), "reason": " ".join(str(value.get("reason", "")).split())}
    return {"label": None, "reason": ""}


def validate(work, items_by_id):
    problems, reasons = [], {}
    for packet_id, index in load_indexes(work).items():
        path = Path(work) / answer_path(packet_id)
        if not path.exists():
            problems.append(f"{answer_path(packet_id)} missing")
            continue
        try:
            answers = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as error:
            problems.append(f"{packet_id}: cannot read JSON: {error}")
            continue
        if not isinstance(answers, dict):
            problems.append(f"{packet_id}: top level must be a JSON object")
            continue
        problems += [f"{packet_id}: unknown id {k}" for k in answers if k not in index]
        for qid, item_id in index.items():
            if qid not in answers:
                problems.append(f"{packet_id} {qid}: not answered")
                continue
            item, answer = items_by_id[item_id], normalize_answer(answers[qid])
            if answer["label"] not in allowed_labels(item):
                problems.append(f"{packet_id} {qid}: label {answer['label']!r} not in {allowed_labels(item)}")
            elif needs_reason(item, answer["label"]):
                if len(answer["reason"].split()) < config.MIN_REASON_WORDS:
                    problems.append(f'{packet_id} {qid}: label {answer["label"]!r} needs {{"label", "reason"}} with a '
                                    f"specific sentence of at least {config.MIN_REASON_WORDS} words about this text")
                else:
                    reasons.setdefault(answer["reason"].lower().rstrip("."), []).append(f"{packet_id} {qid}")
    for where in reasons.values():
        if len(where) > config.MAX_SAME_REASON:
            problems.append(f"the same reason is used for {len(where)} items ({', '.join(where[:6])}, ...): write a "
                            f"reason specific to each text; at most {config.MAX_SAME_REASON} may share a sentence")
    return problems


def apply(work, items_by_id):
    """Write the LLM's labels into the items: decided_by 'llm', no probability, no confidence."""
    for packet_id, index in load_indexes(work).items():
        answers = json.loads((Path(work) / answer_path(packet_id)).read_text(encoding="utf-8"))
        for qid, item_id in index.items():
            item, answer = items_by_id[item_id], normalize_answer(answers[qid])
            item.update(label=answer["label"], flagged=is_defect(item, answer["label"]), confidence=None,
                        low_confidence=False, decided_by="llm")
            if item["question"] == "role":
                item["expected_role"] = KEYWORD_ROLE[item["keyword_stage"]]
            if answer["reason"]:
                item["reason"] = answer["reason"]
