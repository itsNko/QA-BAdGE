"""
aggregate.py — roll decisions up: step / reference / pair / term -> scenario verdict -> feature -> suite.

The QABAGE unit is the scenario: each attribute is satisfied or violated per scenario.

Combining decisions into one scenario verdict:
  any       violated if ANY decision is a defect                         (most attributes)
  count     violated if AT LEAST k decisions are yes                     (Essentiality (b): 2+ actions)
  provider  a Then step's unstated starting state is a defect unless another scenario's outcome
            establishes it                                               (Completeness (B))

⚠ (low_confidence on a verdict) means the verdict depends on a decision the LLM made for an item
Jev left undecided: for a violation, every defect behind it was decided that way; for a pass, at
least one of its decisions was. Confidence: Jev's confidence (max(p, 1 - p) of the mean p) of the
strongest defect for a violation, of the weakest decision for a pass; rules count as 1.0 and LLM
decisions carry none.
"""
import statistics
from collections import Counter, defaultdict

import config
import terms

ATTRIBUTES = ["Integrity", "Essentiality", "Singularity", "Uniqueness",
              "Completeness", "Clarity", "Focus", "Ubiquity"]
SUB_MEASURES = ["Integrity (semantic, Jev roles)", "Essentiality (a) extra material",
                "Essentiality (b) single event: When", "Essentiality (b) no actions in Given",
                "Singularity: separate results in Then", "Uniqueness (title)", "Uniqueness across files (suite)",
                "Completeness (A) references", "Completeness (B) starting states"]


# ---------------------------------------------------------------------------
# Combining decisions
# ---------------------------------------------------------------------------
def _llm(item):
    return bool(item.get("review_flag"))


def _conf(items):
    values = [i["confidence"] for i in items if i.get("confidence") is not None]
    return values


def verdict(violated, confidence, low, decided_by, evidence=()):
    return {"violated": violated, "confidence": None if confidence is None else round(confidence, 4),
            "low_confidence": low, "decided_by": sorted(set(decided_by)), "evidence": [e["id"] for e in evidence]}


def combine_any(items):
    if not items:
        return None
    defects = [i for i in items if i["flagged"]]
    if defects:
        confs = _conf(defects)
        return verdict(True, max(confs) if confs else None, all(_llm(i) for i in defects),
                       [i["decided_by"] for i in items], defects)
    confs = _conf(items)
    return verdict(False, min(confs) if confs else None, any(_llm(i) for i in items), [i["decided_by"] for i in items])


def combine_count(items, k, name):
    """Violated when at least k items are yes. Returns a synthetic decision for combine_any."""
    if not items:
        return None
    yes = [i for i in items if i["flagged"]]
    violated = len(yes) >= k
    if violated:
        low = len([i for i in yes if not _llm(i)]) < k
        confs = _conf(yes)
        confidence = min(confs) if confs else None
    else:
        low = any(_llm(i) for i in items)
        confs = _conf(items)
        confidence = min(confs) if confs else None
    return {"id": name, "flagged": violated, "confidence": confidence, "review_flag": low,
            "decided_by": "+".join(sorted({i["decided_by"] for i in items})), "count": len(yes),
            "evidence": [i["id"] for i in yes]}


def as_item(name, v):
    """A verdict as a decision, so it can be combined again."""
    if v is None:
        return None
    return {"id": name, "flagged": v["violated"], "confidence": v["confidence"], "review_flag": v["low_confidence"],
            "decided_by": "+".join(v["decided_by"])}


def semantic_integrity(role_items):
    """P(part present) = 1 - prod over steps of (1 - P(step has that role))."""
    presence = {}
    for part in ("context", "event", "outcome"):
        p_absent = 1.0
        for item in role_items:
            if item.get("label") is None:
                continue
            p_part = (item.get("probabilities") or {}).get(part, 1.0 if item["label"] == part else 0.0)
            p_absent *= 1 - p_part
        presence[part] = 1 - p_absent
    absent = [p for p, v in presence.items() if v < 0.5]
    confidence = max(1 - presence[p] for p in absent) if absent else min(presence.values())
    low = confidence < 0.5 + config.BAND_MARGIN["Integrity"]
    result = verdict(bool(absent), confidence, low, [i["decided_by"] for i in role_items])
    result["presence"] = {k: round(v, 4) for k, v in presence.items()}
    result["missing"] = absent
    return result


def clusters(pairs):
    """Union-find over pairs of keys; returns a list of sets with 2+ members, in a fixed order."""
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in sorted(pairs):
        parent[find(a)] = find(b)
    groups = defaultdict(set)
    for x in parent:
        groups[find(x)].add(x)
    return sorted((g for g in groups.values() if len(g) > 1), key=lambda g: sorted(g))


# ---------------------------------------------------------------------------
# Completeness (B): one finding per Then step that has a starting-state question
# ---------------------------------------------------------------------------
def starting_state_findings(items):
    base = {(i["sid"], i["step"]): i for i in items if i["question"] == "unstated_starting_state"}
    providers = defaultdict(list)
    for i in items:
        if i["question"] == "establishes":
            providers[(i["sid"], i["step"])].append(i)
    findings = []
    for (sid, step), item in sorted(base.items()):
        provs = providers[(sid, step)]
        established_by = [p for p in provs if p.get("flagged") is False and not p.get("moot")]
        violated = bool(item["flagged"]) and not established_by
        involved = [item] + (provs if item["flagged"] else [])
        findings.append({
            "id": f"{item['fid']}:{sid}:{step}:starting_state", "fid": item["fid"], "sid": sid, "step": step,
            "question": "starting_state", "attribute": "Completeness", "flagged": violated,
            "confidence": item.get("confidence"),
            "review_flag": any(_llm(i) for i in involved) if not violated else _llm(item) or any(_llm(p) for p in provs),
            "decided_by": "+".join(sorted({i["decided_by"] for i in involved})),
            "unstated": item, "providers": provs,
            "established_by": [p["sid_b"] for p in established_by],
            "label": ("unstated starting state" if violated else
                      f"established by {', '.join(p['sid_b'] for p in established_by)}" if established_by else
                      "no unstated starting state")})
    return findings


# ---------------------------------------------------------------------------
# Ubiquity (per suite): the glossary is built by code from Jev's confirmed synonym pairs
# ---------------------------------------------------------------------------
def _preferred(a, b, counts):
    """Of two synonyms, the one the suite uses more often (ties: alphabetical)."""
    return sorted((a, b), key=lambda t: (-counts.get(t, 0), t))[0]


def ubiquity_suite(suite_key, suite_name, term_info, items, files):
    """Verdicts use DIRECTLY confirmed pairs only: a term is non-preferred when Jev confirmed it as a
    synonym of a term the suite uses more often. Groups (connected pairs) are shown for reading,
    never used for a verdict, so one wrong pair cannot chain unrelated terms into one concept."""
    confirmed = [i for i in items if i["question"] == "same_concept" and i["flagged"]]
    counts = {t: info["count"] for t, info in term_info.get("terms", {}).items()}
    non_preferred = defaultdict(list)   # term -> [(preferred synonym, item)]
    for i in confirmed:
        a, b = i["terms"]
        keep = _preferred(a, b, counts)
        non_preferred[b if keep == a else a].append((keep, i))
    groups = []
    for group in clusters([tuple(i["terms"]) for i in confirmed]):
        links = [i for i in confirmed if set(i["terms"]) <= group]
        groups.append({"terms": sorted(group, key=lambda t: (-counts.get(t, 0), t)),
                       "uses": {t: counts.get(t, 0) for t in sorted(group)},
                       "replace": {t: sorted({k for k, _ in non_preferred[t]}) for t in sorted(group) if t in non_preferred},
                       "evidence": [i["id"] for i in links], "items": links})
    return {"key": suite_key, "name": suite_name, "files": [f["fid"] for f in files],
            "terms": term_info.get("terms", {}), "candidate_mode": term_info.get("mode"),
            "non_preferred": {t: [{"preferred": k, "item": i["id"]} for k, i in v] for t, v in sorted(non_preferred.items())},
            "_non_preferred": non_preferred, "groups": groups,
            "pairs": [i for i in items if i["question"] == "same_concept"]}


def ubiquity_scenario(scenario, suite):
    """Violated when the scenario uses a term that has a confirmed synonym used more often in the suite."""
    used = terms.scenario_terms(scenario)
    evidence = []
    for term in sorted(used):
        for preferred, item in suite["_non_preferred"].get(term, []):
            evidence.append({"id": f"uses '{term}' for '{preferred}'", "flagged": True,
                             "confidence": item.get("confidence"), "review_flag": _llm(item),
                             "decided_by": item["decided_by"]})
    if evidence:
        return combine_any(evidence)
    # The glossary can contain Jev, LLM fallback and rule decisions. Do not
    # attribute a passing scenario to Jev independently of that evidence.
    decided_by = [item["decided_by"] for item in suite["pairs"]] or ["rule"]
    return verdict(False, None, False, decided_by)


# ---------------------------------------------------------------------------
# Feature level
# ---------------------------------------------------------------------------
def overall_measures(file, lint):
    doc = file["doc"]
    own = [len(sc["steps"]) for sc in doc["scenarios"]]
    background = len(doc["background"])
    written = sum(own) + background
    return {
        "parse_valid": file["valid"], "parse_errors": file["errors"],
        "scenarios": len(doc["scenarios"]),
        "scenario_outlines": sum(sc["kind"] == "Scenario Outline" for sc in doc["scenarios"]),
        "background_steps": background, "scenario_steps": sum(own), "written_steps": written,
        "steps_per_scenario_mean": round(statistics.mean(own), 2) if own else None,
        "steps_per_scenario_median": statistics.median(own) if own else None,
        "steps_per_scenario_max": max(own) if own else None,
        "effective_steps_per_scenario_mean": round(statistics.mean(own) + background, 2) if own else None,
        "lint_violations": len(lint) if file["valid"] else None,
        "lint_violations_per_100_steps": (round(100 * len(lint) / written, 2) if file["valid"] and written else None),
        "lint_by_rule": dict(Counter(v["rule"] for v in lint).most_common()) if file["valid"] else {},
        "lint": lint,
    }


def ratio(ok, total):
    return {"satisfied": ok, "assessed": total, "pct": round(100 * ok / total, 1) if total else None}


def feature_result(file, items, cross_items, suite, lint):
    fid, doc = file["fid"], file["doc"]
    by_sid = defaultdict(list)
    for item in items:
        by_sid[item.get("sid")].append(item)
    findings = starting_state_findings(items)
    background_roles = [i for i in by_sid["BG"] if i["question"] == "role"]

    def pick(sid, *names):
        return [i for i in by_sid[sid] if i["question"] in names]

    mine = [i for i in cross_items if i["fid"] == fid or i.get("fid_b") == fid]
    scenarios = []
    for sc in doc["scenarios"]:
        sid = sc["sid"]
        pair_items = [i for i in items if i.get("unit") == "pair" and i.get("scope") == "feature"
                      and sid in (i["sid"], i.get("sid_b"))]
        cross = [i for i in mine if (i["fid"], i["sid"]) == (fid, sid) or (i.get("fid_b"), i["sid_b"]) == (fid, sid)]
        roles = pick(sid, "role")
        event_count = combine_count(pick(sid, "new_action"), 2, f"{fid}:{sid}:actions in When")
        given_count = combine_count(pick(sid, "given_action"), 2, f"{fid}:{sid}:actions in Given")
        extra = combine_any(pick(sid, "comment_in_body", "extraneous"))
        separate = combine_any(pick(sid, "separate_result"))
        references = combine_any(pick(sid, "reference_grounded", "ungrounded_reference"))
        states = combine_any([f for f in findings if f["sid"] == sid])
        verdicts = {
            "Integrity": combine_any(pick(sid, "integrity")),
            "Essentiality": combine_any([x for x in (as_item("extra material", extra), event_count, given_count) if x]),
            "Singularity": combine_any(pick(sid, "second_when_then_block", "multi_purpose_events", "separate_result")),
            "Uniqueness": combine_any([i for i in pair_items if i["question"] == "duplicate"]),
            "Completeness": combine_any(pick(sid, "undefined_placeholder")
                                        + [x for x in (as_item("references", references),
                                                       as_item("starting states", states)) if x]),
            "Clarity": combine_any(pick(sid, "vague", "jargon")),
            "Focus": combine_any(pick(sid, "imperative", "purpose_unidentifiable")),
            "Ubiquity": ubiquity_scenario(sc, suite),
        }
        dims = {stage: 0 for stage in ("Given", "When", "Then")}
        for step in sc["steps"]:
            dims[step["stage"]] += 1
        sub = {
            "Integrity (semantic, Jev roles)": semantic_integrity(roles + background_roles) if roles else None,
            "Essentiality (a) extra material": extra,
            "Essentiality (b) single event: When": combine_any([event_count]) if event_count else None,
            "Essentiality (b) no actions in Given": combine_any([given_count]) if given_count else None,
            "Singularity: separate results in Then": separate,
            "Uniqueness (title)": combine_any([i for i in pair_items if i["question"] == "titles_same"]),
            "Uniqueness across files (suite)": combine_any([i for i in cross if i["question"] == "duplicate"]),
            "Completeness (A) references": references,
            "Completeness (B) starting states": states,
        }
        scenarios.append({"sid": sid, "title": sc["title"], "line": sc["line"], "kind": sc["kind"],
                          "steps": [plain_step(s) for s in sc["steps"]], "verdicts": verdicts, "sub": sub,
                          "dimension_steps": dims, "event_actions": event_count["count"] if event_count else None,
                          "given_actions": given_count["count"] if given_count else None,
                          "role_mismatches": sum(bool(i["flagged"]) for i in roles),
                          "defects": [a for a, v in verdicts.items() if v and v["violated"]]})
    return {"fid": fid, "path": file["rel"], "suite": suite["key"], "title": doc["title"],
            "overall": overall_measures(file, lint),
            "background": [plain_step(s) for s in doc["background"]], "scenarios": scenarios,
            "measures": feature_measures(scenarios, items),
            "items": items, "cross_file_items": mine, "starting_state_findings": findings,
            "uniqueness_groups": [sorted(g) for g in clusters(
                [(i["sid"], i["sid_b"]) for i in items if i["question"] == "duplicate" and i["flagged"]
                 and i.get("scope") == "feature"])],
            "pairs_total": file.get("pairs_total", 0), "pairs_judged": file.get("pairs_judged", 0)}


def plain_step(step):
    return {k: step[k] for k in ("kw", "stage", "text", "line")}


def feature_measures(scenarios, items):
    """Per attribute: satisfied / assessed scenarios, who decided, and how many verdicts are ⚠."""
    measures = {}
    for attribute in ATTRIBUTES:
        vs = [s["verdicts"][attribute] for s in scenarios if s["verdicts"][attribute]]
        measures[attribute] = {**ratio(sum(not v["violated"] for v in vs), len(vs)),
                               "low_confidence": sum(v["low_confidence"] for v in vs),
                               "decided_by": dict(Counter(d for v in vs for d in v["decided_by"]))}
    for name in SUB_MEASURES:
        vs = [s["sub"][name] for s in scenarios if s["sub"][name]]
        measures[name] = {**ratio(sum(not v["violated"] for v in vs), len(vs)),
                          "low_confidence": sum(v["low_confidence"] for v in vs)}
    for name, question in (("Steps whose role matches their keyword", "role"),
                           ("Steps not vague", "vague"), ("Steps without jargon", "jargon"),
                           ("Steps declarative (not imperative)", "imperative")):
        step_items = [i for i in items if i["question"] == question and i.get("label") is not None]
        measures[name] = ratio(sum(not i["flagged"] for i in step_items), len(step_items))
    measures["Scenarios with no QABAGE defect"] = ratio(sum(not s["defects"] for s in scenarios), len(scenarios))
    return measures


# ---------------------------------------------------------------------------
def build(state, items, lint_results, run_info):
    items_by_fid, items_by_suite, cross_by_suite = defaultdict(list), defaultdict(list), defaultdict(list)
    for item in items:
        if item.get("scope") == "suite":
            cross_by_suite[item["suite"]].append(item)
        elif item.get("fid"):
            items_by_fid[item["fid"]].append(item)
        else:
            items_by_suite[item["suite"]].append(item)
    suites = {}
    for key, name in state["suite_keys"].items():
        files = [f for f in state["files"] if f["suite"] == name]
        suites[key] = ubiquity_suite(key, name, state.get("terms", {}).get(key, {}), items_by_suite[key], files)
        suites[key]["cross_file_pairs"] = state.get("cross_file_pairs", {}).get(key, {"total": 0, "judged": 0})
        suites[key]["cross_file_items"] = cross_by_suite[key]
    key_of = {s["name"]: k for k, s in suites.items()}
    features = [feature_result(f, items_by_fid[f["fid"]], cross_by_suite[key_of[f["suite"]]],
                               suites[key_of[f["suite"]]], lint_results.get(f["fid"], []))
                for f in state["files"]]
    for suite in suites.values():
        suite.pop("_non_preferred")
    return {"run": run_info, "features": features, "suites": list(suites.values()),
            "summary": summary(features, suites)}


def summary(features, suites):
    all_scenarios = [s for f in features for s in f["scenarios"]]
    pooled = feature_measures(all_scenarios, [i for f in features for i in f["items"]])
    rows = [{"fid": f["fid"], "path": f["path"], "suite": f["suite"],
             "scenarios": f["overall"]["scenarios"], "written_steps": f["overall"]["written_steps"],
             "lint_violations": f["overall"]["lint_violations"],
             "attributes": {a: f["measures"][a] for a in ATTRIBUTES},
             "no_defect": f["measures"]["Scenarios with no QABAGE defect"]} for f in features]
    return {"features": rows, "pooled": pooled,
            "inconsistent_concepts": {s["key"]: len(s["groups"]) for s in suites.values()}}
