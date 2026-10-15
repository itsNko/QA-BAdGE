"""
rules.py — everything code can decide exactly, so no model is asked about it.

Each function takes parsed scenarios (see parse.py; steps carry their noun phrases from nlp.py)
and returns plain values. Anything decided here is recorded with decided_by = "rule".
"""
import re

import parse

# Unambiguous interface ACTIONS: imperative by rule (Focus). Kept deliberately narrow.
IMPERATIVE_RE = re.compile(
    r"\b(click(s|ed|ing)?( on)?|double[- ]click(s|ed)?|press(es|ed)?|tap(s|ped)?|hover(s|ed)?( over)?|"
    r"drag(s|ged)?|scroll(s|ed)?|types? (in|into)|typed (in|into)|fills? in|filled in|"
    r"enters? .{1,40}? into the .{1,40}? field|navigates? to|navigated to)\b", re.I)

# Values that state nothing (Clarity): the paper's Sect. 4.5 example leaves its value as "...".
UNSTATED_VALUE_RE = re.compile(r'"\s*(\.\.\.|…)\s*"|\'\s*(\.\.\.|…)\s*\'|\bTBD\b|\bTODO\b|\bxxx+\b|lorem ipsum', re.I)

PLACEHOLDER_RE = re.compile(r"<([^>]+)>")


def step_ids(steps, prefix="S"):
    return [f"{prefix}{i}" for i in range(1, len(steps) + 1)]


def judged_text(step, literals):
    """The text a rule or a question about wording sees: masked when literals are excluded."""
    return parse.mask_display(step["text"]) if literals == "exclude" else step["text"]


# --- Integrity -------------------------------------------------------------
def integrity(scenario):
    """Context may come from the Background (it is part of every scenario's context)."""
    own = {s["stage"] for s in scenario["steps"]}
    parts = {"context": "Given" in own or bool(scenario["background"]),
             "event": "When" in own,
             "outcome": "Then" in own}
    return {"parts": parts, "ok": all(parts.values()),
            "missing": [name for name, present in parts.items() if not present]}


# --- Essentiality ------------------------------------------------------------
def comments_in_body(scenario):
    """A '#' comment inside a scenario violates Essentiality (the paper: move comments elsewhere)."""
    return [c for c in scenario["comments"] if not c["text"].lower().startswith("# language:")]


def steps_by_dimension(scenario):
    """{stage: [step ids]} over the scenario's own steps (the Background is not counted)."""
    dims = {"Given": [], "When": [], "Then": []}
    for sid, step in zip(step_ids(scenario["steps"]), scenario["steps"]):
        dims[step["stage"]].append(sid)
    return dims


# --- Singularity -------------------------------------------------------------
def second_when_then_block(scenario):
    """True if a When appears after a Then: the scenario holds two When-Then blocks."""
    seen_then = False
    for step in scenario["steps"]:
        if step["stage"] == "Then":
            seen_then = True
        elif step["stage"] == "When" and seen_then:
            return True
    return False


# --- Uniqueness ----------------------------------------------------------------
def _inputs(scenario):
    return {v for s in scenario["steps"] if s["stage"] != "Then" for v in parse.literal_values(s["text"])}


def outcome_values_echo_inputs(a, b):
    """True if every literal that differs between the Then steps of a and b repeats a value of the
    scenario's own Given/When steps (mu1/mu2: the language set is the language expected).
    A Then value that does not come from the inputs ('published' vs 'not your blog') means the
    outcomes may differ, so the pair is left to the judge."""
    inputs_a, inputs_b = _inputs(a), _inputs(b)
    for step_a, step_b in zip(a["steps"], b["steps"]):
        if step_a["stage"] != "Then":
            continue
        for value_a, value_b in zip(parse.literal_values(step_a["text"]), parse.literal_values(step_b["text"])):
            if value_a != value_b and not (value_a in inputs_a and value_b in inputs_b):
                return False
    return True


def duplicate_by_rule(a, b):
    """'same' for identical steps; 'same_data_varies' when only literal values differ AND every
    differing outcome value echoes an input value; else None (the judge decides the pair)."""
    if not a["steps"] or not b["steps"]:
        return None
    if [s["norm_lit"] for s in a["steps"]] == [s["norm_lit"] for s in b["steps"]]:
        return "same"
    if [s["norm_abs"] for s in a["steps"]] == [s["norm_abs"] for s in b["steps"]] and outcome_values_echo_inputs(a, b):
        return "same_data_varies"
    return None


def same_title_by_rule(a, b):
    title_a, title_b = a["title"].strip().lower(), b["title"].strip().lower()
    return bool(title_a) and title_a == title_b


def lexical_similarity(a, b):
    """Jaccard over words of the abstracted steps; only used to pick pairs when a file is huge."""
    words_a = set(" ".join(s["norm_abs"] for s in a["steps"]).split())
    words_b = set(" ".join(s["norm_abs"] for s in b["steps"]).split())
    return len(words_a & words_b) / len(words_a | words_b) if words_a | words_b else 0.0


# --- Completeness ------------------------------------------------------------
def undefined_placeholders(scenario):
    """Outline placeholders with no Examples column: information a reader cannot find."""
    if scenario["kind"] != "Scenario Outline":
        return []
    headers = {h for ex in scenario["examples"] for h in ex["headers"]}
    used = {m for s in scenario["steps"] for m in PLACEHOLDER_RE.findall(s["text"])}
    return sorted(used - headers)


def _heads(phrases):
    return {p["head"] for p in phrases}


def references(scenario):
    """(step index, step id, phrase) for every definite reference or proper name in the scenario's
    context and event (Given and When steps). Outcomes are not searched: a Then step may name what
    the event produces (a page, a message); whether an outcome depends on an unstated prior state
    is check B (unstated_starting_state)."""
    refs = []
    for index, (step_id, step) in enumerate(zip(step_ids(scenario["steps"]), scenario["steps"])):
        if step["stage"] == "Then":
            continue
        for phrase in step.get("np", []):
            if phrase["definite"] or phrase["proper"]:
                refs.append((index, step_id, phrase))
    return refs


def ground_reference(phrase, index, scenario, doc):
    """Where a reader can learn what the phrase refers to, or None. Searched in order:
    an earlier step of the scenario, the Background, the feature title or description, the
    scenario title, and an introduction in another scenario of the feature (an indefinite
    mention, or a name in one of its Given steps). Last, a proper name is introduced by its own
    first mention: "Sally is a support user" tells the reader who Sally is, so a name needs no
    earlier step (a definite description such as "the post" does)."""
    head = phrase["head"]
    for n, step in enumerate(scenario["steps"][:index], 1):
        if head in _heads(step.get("np", [])):
            return f"earlier step S{n}"
    for n, step in enumerate(doc["background"], 1):
        if head in _heads(step.get("np", [])):
            return f"Background B{n}"
    if head in _heads(doc.get("title_np", [])):
        return "feature title"
    if head in _heads(doc.get("description_np", [])):
        return "feature description"
    if head in _heads(scenario.get("title_np", [])):
        return "scenario title"
    for other in doc["scenarios"]:
        if other is scenario:
            continue
        for step in other["steps"]:
            for p in step.get("np", []):
                if p["head"] != head:
                    continue
                if not p["definite"] and not p["proper"]:
                    return f"introduced in {other['sid']}"
                if p["proper"] and step["stage"] == "Given":
                    return f"introduced in {other['sid']} (Given)"
    if phrase["proper"]:
        return "a name is introduced by its first mention"
    return None


def outcome_providers(scenario, step, doc):
    """Other scenarios of the feature whose outcome mentions something this Then step mentions:
    the only candidates that could establish the starting state the step depends on."""
    heads = _heads(step.get("np", []))
    providers = []
    for other in doc["scenarios"]:
        if other is scenario:
            continue
        other_heads = {h for s in other["steps"] if s["stage"] == "Then" for h in _heads(s.get("np", []))}
        if heads & other_heads:
            providers.append(other)
    return providers


# --- Clarity / Focus ---------------------------------------------------------
def unstated_value(step):
    return bool(UNSTATED_VALUE_RE.search(step["text"]))


def unbound_placeholder(step, scenario):
    """A <n> placeholder with no Examples column to fill it: the step states no value (Clarity).
    Placeholders bound by an Examples table are defined values, and are left to the judge."""
    names = PLACEHOLDER_RE.findall(step["text"])
    if not names:
        return False
    headers = {h for ex in scenario.get("examples", []) for h in ex["headers"]}
    return any(n not in headers for n in names)


# Words a sentence cannot end on: the step was cut off (often split across two lines).
# Particles of phrasal verbs (on, in, at, by: 'turns on') are deliberately excluded.
DANGLING_END_RE = re.compile(
    r"\b(the|a|an|as|to|of|for|from|with|and|or|than|equal|into|is|are|be)\s*$", re.I)


def fragment(step):
    """A step that is not a whole statement (Clarity): an unmatched double quote (a string split
    across steps), a trailing word no sentence ends on, or a single bare word."""
    text = step["text"].strip()
    if text.count('"') % 2 == 1:
        return True
    if DANGLING_END_RE.search(text):
        return True
    return len(re.findall(r"\w+", text)) <= 1


# Technical tokens a business stakeholder would not use (Clarity, jargon). Deliberately narrow:
# HTTP verbs and protocol vocabulary, CONSTANT_CASE / snake_case / camelCase identifiers,
# source/script file names and shell commands. Domain words are never matched here.
JARGON_RES = [
    re.compile(r"\b(GET|POST|PUT|PATCH|DELETE)\b"),                        # case-sensitive verbs
    re.compile(r"\b(HTTPS?|API|URL|JSON|XML|SQL|CSS|XPath|DOM)\b"),
    re.compile(r"\b(endpoints?|status ?codes?|request (header|body)s?|response codes?|payload)\b", re.I),
    re.compile(r"\b[A-Z][A-Z0-9]*_[A-Z0-9_]+\b"),                           # AWAITING_CONNECTION
    re.compile(r"\b[A-Za-z][a-z0-9]*_[A-Za-z0-9_]+\b"),                     # Failure_Core_x, snake_case
    re.compile(r"\b[a-z]+[A-Z][A-Za-z0-9]*\b"),                             # statusCode
    re.compile(r"\b[\w-]+\.(rb|py|js|ts|java|feature|json|xml|ya?ml|sh|sql|html|css|jar|exe)\b"),
    re.compile(r"\b(ruby|python3?|node|npm|bash|java|curl|git)\s+\S+"),
]


def jargon_by_rule(step, literals):
    """On the judged text: with literals excluded, a value such as "AWAITING_CONNECTION" is data,
    not wording, and is not matched."""
    text = PLACEHOLDER_RE.sub(" ", judged_text(step, literals))
    return any(r.search(text) for r in JARGON_RES)


def imperative_by_rule(step, literals):
    return bool(IMPERATIVE_RE.search(judged_text(step, literals)))
