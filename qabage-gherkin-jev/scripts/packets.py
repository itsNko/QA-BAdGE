"""
packets.py — the only place the LLM is involved, and how its answers are checked.

  review packet (one per run, only if needed): the items Jev left UNDECIDED (its averaged
      probability within the band around 0.5, or samples on both sides of 0.5) and the items whose
      Jev calls all failed. Each question's definition and each text appear once; items are one
      line each. The LLM's decision is final and flagged ⚠ for optional human review.
The LLM is the agent running the skill, in its own session: one read and one write.
validate() checks every answer before finalize uses it.
"""
import json
from pathlib import Path

import questions as Q
from decide import KEYWORD_ROLE

REVIEW_TASK = """\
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

Write ONE JSON object to {answer_path}, in one write, with every item id as a key:
  "r1": {{"label": "<label>", "reason": "<one sentence>"}}
The reason is ONE specific sentence of at least five words about THIS text: say what in the text
decides the label (quote a word or phrase from it). Generic phrases are rejected, and the same
sentence may be used for at most {max_same} items. Use only the item's allowed labels. Then run
`validate`; fix only what it lists.
"""

MIN_REASON_WORDS = 5       # a reason shorter than this cannot say what in the text decides the label
MAX_SAME_REASON = 3        # the same sentence for more items than this is a stock phrase

REVIEW_ANSWER = "answers/review.json"
REVIEW_INDEX = "review_index.json"   # short id (r1, ...) -> item ids


# ---------------------------------------------------------------------------
def allowed_labels(item):
    if item["question"] == "role":
        return list(Q.role("S1")["criteria"])
    if item["question"] == "duplicate":
        return list(Q.duplicate()["criteria"])
    if item["question"] == "establishes":
        return list(Q.establishes("A", "S1", "B")["criteria"])
    return list(Q.LABELS[item["question"]])


def why_llm(item):
    return "no answer" if item["decided_by"] == "unanswered" else "undecided"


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
    """Compact plain-text rendering of a Jev state (no JSON punctuation to re-read)."""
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


def target_of(item):
    unit = item["unit"]
    if unit == "step":
        return f"step {item['step']}"
    if unit == "reference":
        return f"'{item['reference']}' in step {item['step']}"
    if unit == "pair":
        return "scenarios A and B"
    if unit == "provider":   # the pair text holds scenario_A (earlier in the file) and scenario_B
        dependent_is_a = item["sid"] < item["sid_b"]
        return (f"dependent = scenario {'A' if dependent_is_a else 'B'} step {item['step']}, "
                f"provider = scenario {'B' if dependent_is_a else 'A'}")
    if unit == "term_pair":
        return f"'{item['terms'][0]}' vs '{item['terms'][1]}'"
    return "the scenario"


def jev_answer(item):
    if item["decided_by"] == "unanswered":
        return "none"
    return f"leans {item['label']} (p={item['p']}, samples {item['p_samples']})"


def write_review_packet(work, items, call_states, step_texts=None):
    """One packet for the whole run. Returns {short id: [item ids]}.

    Step and reference items with the same question, the same step text and the same Jev leaning
    inside one feature file are merged into one review item: the LLM judges the text once."""
    step_texts = step_texts or {}
    index, groups, texts, text_of_call = {}, {}, {}, {}
    for item in items:
        state = call_states["states"][item["call_id"]]
        fingerprint = json.dumps(state, sort_keys=True)
        if fingerprint not in texts:
            texts[fingerprint] = (f"T{len(texts) + 1}", state)
        text_of_call[item["id"]] = texts[fingerprint][0]
        key, question = canonical_question(item)
        groups.setdefault(key, (question, item, []))[2].append(item)

    lines = ["# Review packet (whole run)", "",
             REVIEW_TASK.format(answer_path=REVIEW_ANSWER, max_same=MAX_SAME_REASON),
             "", "## QUESTIONS", ""]
    for key, (question, first, _) in groups.items():
        lines += [f"### {key}  ({first['attribute']})  allowed labels: {' | '.join(allowed_labels(first))}", "",
                  question["instructions"]]
        if question.get("criteria") and question["type"] == "choice":
            lines += [f"- `{k}`: {v}" for k, v in question["criteria"].items()]
        lines.append("")
    lines += ["## ITEMS  (id | text | target | why | Jev)", ""]
    n = 0
    for key, (_, _, group) in groups.items():
        lines.append(f"### {key}")
        merged = {}
        for item in sorted(group, key=lambda i: int(text_of_call[i["id"]][1:])):
            text = (step_texts.get((item["fid"], item.get("sid"), item.get("step")))
                    if item["unit"] in ("step", "reference") else None)
            dedupe = ((item["fid"], text, item.get("reference"), why_llm(item), item.get("flagged"))
                      if text else ("single", item["id"]))
            merged.setdefault(dedupe, []).append(item)
        for members in merged.values():
            n += 1
            rid = f"r{n}"
            index[rid] = [m["id"] for m in members]
            first = members[0]
            if first["unit"] in ("step", "reference") and len(members) > 1:
                where = ", ".join(f"{text_of_call[m['id']]}/{m['step']}" for m in members)
                target = target_of(first).replace(f"step {first['step']}", "step")
            else:
                where, target = text_of_call[first["id"]], target_of(first)
            lines.append(f"{rid} | {where} | {target} | {why_llm(first)} | {jev_answer(first)}")
        lines.append("")
    lines += ["## TEXTS", ""]
    for tid, state in texts.values():
        lines += [f"### {tid}", *render_text(state), ""]
    path = Path(work) / "packets" / "review.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path, index


# ---------------------------------------------------------------------------
def normalize_answer(value):
    """{"label", "reason"}; a bare label string has no reason (and fails validation)."""
    if isinstance(value, str):
        return {"label": value, "reason": ""}
    if isinstance(value, dict):
        return {"label": value.get("label"), "reason": " ".join(str(value.get("reason", "")).split())}
    return {"label": None, "reason": ""}


def members(index_value):
    """Review index values are lists of item ids (older runs: one id)."""
    return index_value if isinstance(index_value, list) else [index_value]


def validate_review(path, items, index):
    """items: {item id: item}; index: {short id: [item ids]}."""
    try:
        answers = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        return [f"cannot read JSON: {error}"]
    if not isinstance(answers, dict):
        return ['top level must be a JSON object {"r1": ..., "r2": ...}']
    problems = [f"unknown id: {rid}" for rid in answers if rid not in index]
    reasons = {}
    for rid, item_ids in index.items():
        if rid not in answers:
            problems.append(f"{rid}: not answered")
            continue
        item, answer = items[members(item_ids)[0]], normalize_answer(answers[rid])
        if answer["label"] not in allowed_labels(item):
            problems.append(f"{rid}: label {answer['label']!r} not in {allowed_labels(item)}")
        elif len(answer["reason"].split()) < MIN_REASON_WORDS:
            problems.append(f'{rid}: needs {{"label", "reason"}} with a specific sentence of at least '
                            f"{MIN_REASON_WORDS} words about this text")
        else:
            reasons.setdefault(answer["reason"].lower().rstrip("."), []).append(rid)
    for reason, rids in reasons.items():
        if len(rids) > MAX_SAME_REASON:
            problems.append(f"the same reason is used for {len(rids)} items ({', '.join(rids[:6])}, ...): "
                            f"write a reason specific to each text, at most {MAX_SAME_REASON} may share a sentence")
    return problems


def apply_review(item, answer):
    """The LLM's label replaces Jev's leaning and is final; the item is flagged ⚠ for optional
    human review. Jev's leaning, p and samples stay visible."""
    item["jev_label"], item["jev_confidence"] = item.get("label"), item.get("confidence")
    label = answer["label"]
    if item["question"] == "role":
        flagged = label != KEYWORD_ROLE[item["keyword_stage"]]
    elif item["question"] in Q.CHOICE_VIOLATIONS:
        flagged = label in Q.CHOICE_VIOLATIONS[item["question"]]
    else:
        flagged = label == Q.LABELS[item["question"]][0]
    item.update(label=label, flagged=flagged, reason=answer["reason"], confidence=None, low_confidence=True,
                review_flag=True,
                decided_by="llm" if item["decided_by"] == "unanswered" else "jev+llm")
