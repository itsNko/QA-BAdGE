#!/usr/bin/env python3
"""
qabage_compare_runs.py — deterministic comparison of QABAGE skill runs.

    python3 qabage_compare_runs.py manifest.json --data-dir .. --out-dir .

Reads only the files listed in manifest.json (each checked against its SHA-256) and Data.xlsx, and
writes metrics.json and tables.md. No randomness, no model calls: the same inputs always give the
same bytes. T0–T12 compare all eighteen runs; T13–T16 retain focused QWen detail.

Definitions
  verdict      one (scenario, attribute) decision: violated / satisfied / n.a. (50 scenarios x 8 = 400)
  pooled %     satisfied / assessed scenarios (the skill's own "ALL" row)
  judged item  an item answered by a model (Jev or LLM), i.e. not decided by a rule; the diagnostic
               role question is excluded from every item-level count
  majority     the label given by at least 2 of the 3 runs of a setup
  Jev zone     mean Jev probability of the defect over the nine Jev+LLM runs: >= 0.65 violated,
               <= 0.35 correct, otherwise undecided (the band the runs used: margin 0.15)
  SD           sample standard deviation (n - 1); with n = 3 runs no inferential test is reported
Reviewer labels (Data.xlsx) are used only to measure agreement; rows are matched to scenarios by
title + step text similarity (difflib, deterministic); the mapping is printed in tables.md.
"""
import argparse
import difflib
import hashlib
import json
import re
import statistics
from collections import Counter
from pathlib import Path

import openpyxl

ATTRIBUTES = ["Integrity", "Essentiality", "Singularity", "Uniqueness",
              "Completeness", "Clarity", "Focus", "Ubiquity"]
SETUPS = ["DS-LLM", "GPT-LLM", "QWen-LLM", "DS+Jev", "GPT+Jev", "QWen+Jev"]
SUBS = ["Completeness (A) references", "Completeness (B) starting states",
        "Essentiality (b) single event: When", "Singularity: separate results in Then",
        "Uniqueness (title)", "Uniqueness across files (suite)",
        "Steps not vague", "Steps without jargon", "Steps declarative (not imperative)"]
RULE_ONLY = {"integrity", "reference_grounded", "comment_in_body", "second_when_then_block", "undefined_placeholder"}


# ---------------------------------------------------------------------------
def load(manifest_path, data_dir):
    manifest = json.loads(Path(manifest_path).read_text())
    runs = {}
    for entry in manifest["runs"]:
        path = Path(data_dir) / entry["file"]
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != entry["sha256"]:
            raise SystemExit(f"{entry['file']}: SHA-256 differs from the manifest")
        key = f"{entry['setup']} r{entry['run']}"
        run = {**entry, "data": json.loads(path.read_text())}
        if "chat_export" in entry:
            chat = Path(data_dir) / entry["chat_export"]
            raw = chat.read_bytes()
            if hashlib.sha256(raw).hexdigest() != entry["chat_export_sha256"]:
                raise SystemExit(f"{entry['chat_export']}: SHA-256 differs from the manifest")
            content = raw.decode("utf-8")
            costs = re.findall(r"Total cost:\s*\$([0-9]+(?:\.[0-9]+)?)", content)
            if len(costs) != 1:
                raise SystemExit(f"{entry['chat_export']}: expected exactly one Total cost")
            run["agent_cost_usd"] = float(costs[0])
            run["agent_cost_note"] = "costs may be inaccurate due to usage of unknown models" in content
            for label, duration_key in (("API", "agent_api_seconds"), ("wall", "agent_wall_seconds")):
                match = re.search(rf"Total duration \({label}\):\s*((?:\d+h\s*)?\d+m\s*\d+s)", content)
                if not match:
                    raise SystemExit(f"{entry['chat_export']}: missing Total duration ({label})")
                run[duration_key] = duration_seconds(match.group(1))
        runs[key] = run
    xlsx = Path(data_dir) / manifest["data_xlsx"]
    if hashlib.sha256(xlsx.read_bytes()).hexdigest() != manifest["data_xlsx_sha256"]:
        raise SystemExit("Data.xlsx: SHA-256 differs from the manifest")
    return manifest, runs, xlsx


def duration_seconds(value):
    parts = {unit: int(number) for number, unit in re.findall(r"(\d+)\s*([hms])", value)}
    return parts.get("h", 0) * 3600 + parts.get("m", 0) * 60 + parts.get("s", 0)


def duration_text(seconds):
    seconds = int(seconds)
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02}:{s:02}" if h else f"{m}:{s:02}"


def verdicts(result):
    out = {}
    for f in result["features"]:
        for sc in f["scenarios"]:
            for name, v in list(sc["verdicts"].items()) + list(sc["sub"].items()):
                out[(f["path"], sc["sid"], name)] = None if v is None else v["violated"]
    return out


def items(result):
    out = {}
    for f in result["features"]:
        for i in f["items"] + f.get("cross_file_items", []):
            out[i["id"]] = i
    for s in result["suites"]:
        for i in s.get("pairs", []):
            out[i["id"]] = i
    return out


def judged(item):
    return item["decided_by"] != "rule" and item["question"] != "role"


def majority(values):
    return Counter(values).most_common(1)[0][0]


def fmt(x, d=1):
    return "–" if x is None else f"{x:.{d}f}"


def counts(d):
    """{'vague': 3, 'jargon': 1} -> 'vague 3, jargon 1' (sorted by name)."""
    return ", ".join(f"{k} {v}" for k, v in sorted(d.items())) or "none"


# ---------------------------------------------------------------------------
def analyse(runs, xlsx):
    m = {"runs": {}, "setups": {}}
    by_setup = {s: [k for k in runs if runs[k]["setup"] == s] for s in SETUPS}
    V = {k: verdicts(r["data"]) for k, r in runs.items()}
    I = {k: items(r["data"]) for k, r in runs.items()}

    # T0 provenance -------------------------------------------------------------
    for k, r in runs.items():
        d, run = r["data"], r["data"]["run"]
        its = list(I[k].values())
        info = {"file": r["file"], "sha256": r["sha256"], "skill": r["skill"], "model": r["model"],
                "finished": run.get("finished"), "scope": run["scope"], "literals": run["literals"],
                "files": len(d["features"]), "suites": len(d["suites"]),
                "scenarios": sum(len(f["scenarios"]) for f in d["features"]),
                "rule_items": sum(i["decided_by"] == "rule" for i in its),
                "model_items": sum(i["decided_by"] != "rule" for i in its),
                "nlp": run.get("nlp")}
        if "jev" in run:
            j = run["jev"]
            info.update(jev_model=j["models"], jev_calls=j["calls"], jev_failed=j["failed_calls"],
                        jev_tokens=j["input_tokens"], jev_cost=j["cost_usd"], jev_wall_s=j["wall_seconds"],
                        samples=run["settings"]["samples"], margin=sorted(set(run["settings"]["band_margin"].values())),
                        jev_violated=j["violated"], jev_correct=j["correct"], jev_undecided=j["undecided"],
                        llm_items=run["llm_items"])
        else:
            info.update(packets=run["packets"], reasons=run["reasons"], llm_items=run["llm_items"])
        m["runs"][k] = info
    plan_ids = {tuple(sorted(I[k])) for k in runs}
    m["same_planned_items_in_all_runs"] = len(plan_ids) == 1

    # T1 attributes, T2 sub-measures -------------------------------------------------
    def pooled(k, name):
        return runs[k]["data"]["summary"]["pooled"][name]["pct"]
    for s, ks in by_setup.items():
        att = {}
        for a in ATTRIBUTES + SUBS:
            vals = [pooled(k, a) for k in ks]
            clean = [v for v in vals if v is not None]
            att[a] = {"runs": vals, "mean": statistics.fmean(clean) if clean else None,
                      "sd": statistics.stdev(clean) if len(clean) > 1 else None,
                      "range": (max(clean) - min(clean)) if clean else None}
        nodef = [pooled(k, "Scenarios with no QABAGE defect") for k in ks]
        m["setups"][s] = {"runs": ks, "attributes": att, "no_defect": nodef}

    # T3 stability within a setup -------------------------------------------------------
    keys = [key for key in V[next(iter(V))] if key[2] in ATTRIBUTES]
    def differ(ks, attr=None):
        return sum(len({V[k][key] for k in ks}) > 1 for key in keys if attr is None or key[2] == attr)
    for s, ks in by_setup.items():
        m["setups"][s]["verdicts_differ"] = {a: differ(ks, a) for a in ATTRIBUTES}
        m["setups"][s]["verdicts_differ_total"] = differ(ks)
        common = [i for i in I[ks[0]] if all(i in I[k] for k in ks) and judged(I[ks[0]][i])]
        unstable = [i for i in common if len({bool(I[k][i]["flagged"]) for k in ks}) > 1]
        m["setups"][s]["judged_items"] = len(common)
        m["setups"][s]["items_differ"] = len(unstable)
        m["setups"][s]["items_differ_by_question"] = dict(sorted(Counter(I[ks[0]][i]["question"] for i in unstable).items()))
    skills = {"qabage-gherkin-llm": by_setup["DS-LLM"] + by_setup["GPT-LLM"] + by_setup["QWen-LLM"],
              "qabage-gherkin-jev": by_setup["DS+Jev"] + by_setup["GPT+Jev"] + by_setup["QWen+Jev"]}
    m["nine_run_unanimity"] = {name: {"differ": differ(ks), "unanimous": len(keys) - differ(ks), "of": len(keys)}
                              for name, ks in skills.items()}

    # T4 between LLMs (same skill), T5 between skills (same LLM) --------------------------
    def compare(a_ks, b_ks):
        verdict_diff = {a: sum(majority([V[k][key] for k in a_ks]) != majority([V[k][key] for k in b_ks])
                               for key in keys if key[2] == a) for a in ATTRIBUTES}
        common = [i for i in I[a_ks[0]] if all(i in I[k] for k in a_ks + b_ks) and judged(I[a_ks[0]][i])]
        diff, stricter = Counter(), Counter()
        for i in common:
            fa = majority([bool(I[k][i]["flagged"]) for k in a_ks])
            fb = majority([bool(I[k][i]["flagged"]) for k in b_ks])
            if fa != fb:
                q = I[a_ks[0]][i]["question"]
                diff[q] += 1
                stricter["first" if fa else "second"] += 1
        return {"verdicts": verdict_diff, "verdicts_total": sum(verdict_diff.values()),
                "items": sum(diff.values()), "items_of": len(common),
                "items_by_question": dict(sorted(diff.items())),
                "first_stricter": stricter["first"], "second_stricter": stricter["second"]}
    m["between_llms"] = {}
    for skill, suffix in (("qabage-gherkin-llm", "LLM"), ("qabage-gherkin-jev", "+Jev")):
        for left, right in (("DS", "GPT"), ("DS", "QWen"), ("GPT", "QWen")):
            m["between_llms"][f"{skill} ({left} vs {right})"] = compare(by_setup[f"{left}-{suffix}" if suffix == "LLM" else f"{left}{suffix}"],
                                                                            by_setup[f"{right}-{suffix}" if suffix == "LLM" else f"{right}{suffix}"])
    m["between_skills"] = {"DeepSeek (LLM-only vs Jev+LLM)": compare(by_setup["DS-LLM"], by_setup["DS+Jev"]),
                           "GPT (LLM-only vs Jev+LLM)": compare(by_setup["GPT-LLM"], by_setup["GPT+Jev"]),
                           "QWen (LLM-only vs Jev+LLM)": compare(by_setup["QWen-LLM"], by_setup["QWen+Jev"])}

    # T6 labels by Jev zone; T7 defect rate per question ----------------------------------
    jev_runs = skills["qabage-gherkin-jev"]
    ref = {}
    for i, item in I[jev_runs[0]].items():
        if judged(item) and item.get("p") is not None:
            ps = [I[k][i]["p"] for k in jev_runs if i in I[k] and I[k][i].get("p") is not None]
            ref[i] = statistics.fmean(ps)
    def zone(p):
        return "violated" if p >= 0.65 else ("correct" if p <= 0.35 else "undecided")
    zones = {z: [i for i, p in ref.items() if zone(p) == z] for z in ("violated", "undecided", "correct")}
    m["jev_zones"] = {z: len(v) for z, v in zones.items()}
    m["defect_share_by_zone"] = {s: {z: statistics.fmean(sum(bool(I[k][i]["flagged"]) for i in zs) / len(zs) for k in ks)
                                     for z, zs in zones.items()} for s, ks in by_setup.items()}
    m["contradictions"] = {}
    for s in ("DS-LLM", "GPT-LLM", "QWen-LLM"):
        ks = by_setup[s]
        m["contradictions"][s] = {
            "no_defect_where_jev_violated": statistics.fmean(sum(not I[k][i]["flagged"] for i in zones["violated"]) for k in ks),
            "defect_where_jev_correct": statistics.fmean(sum(bool(I[k][i]["flagged"]) for i in zones["correct"]) for k in ks)}
    questions = sorted({I[jev_runs[0]][i]["question"] for i in ref})
    m["defect_rate_by_question"] = {}
    for q in questions:
        qi = [i for i in ref if I[jev_runs[0]][i]["question"] == q]
        m["defect_rate_by_question"][q] = {"n": len(qi), **{s: statistics.fmean(sum(bool(I[k][i]["flagged"]) for i in qi) / len(qi)
                                                                                 for k in ks) for s, ks in by_setup.items()}}
    m["references_jev_confident"] = []
    for i, p in sorted(ref.items(), key=lambda x: (-x[1], x[0])):
        item = I[jev_runs[0]][i]
        if item["question"] == "ungrounded_reference" and p >= 0.65:
            m["references_jev_confident"].append({"item": i, "reference": item["reference"], "jev_p": p,
                                                  **{s: sum(bool(I[k][i]["flagged"]) for k in ks) for s, ks in by_setup.items()}})

    # T8 the LLM on items Jev left undecided (Jev skill) ------------------------------------
    m["llm_on_undecided"] = {}
    for s in ("DS+Jev", "GPT+Jev", "QWen+Jev"):
        rows = []
        for k in by_setup[s]:
            llm = [i for i in I[k].values() if i["decided_by"] == "jev+llm"]
            rows.append({"run": k, "items": len(llm), "no_defect_share": sum(not i["flagged"] for i in llm) / len(llm),
                         "agrees_with_jev_leaning": sum(i["jev_label"] == i["label"] for i in llm) / len(llm),
                         "distinct_reasons": len({i["reason"] for i in llm}),
                         "words_per_reason": statistics.fmean(len(i["reason"].split()) for i in llm)})
        ks = by_setup[s]
        common = [i for i in I[ks[0]] if all(i in I[k] and I[k][i]["decided_by"] == "jev+llm" for k in ks)]
        unanimous = sum(len({bool(I[k][i]["flagged"]) for k in ks}) == 1 for i in common)
        m["llm_on_undecided"][s] = {"runs": rows, "decided_in_all_runs": len(common), "unanimous": unanimous}

    # T8b verdicts that depend on an LLM decision (the hybrid's ⚠ count) -------------------
    m["warning_verdicts"] = {k: {a: runs[k]["data"]["summary"]["pooled"][a]["low_confidence"] for a in ATTRIBUTES}
                             for k in skills["qabage-gherkin-jev"]}

    # T9 Jev's own noise across the nine Jev+LLM runs ------------------------------------------
    spreads = sorted(max(I[k][i]["p"] for k in jev_runs) - min(I[k][i]["p"] for k in jev_runs) for i in ref
                     if all(I[k][i].get("p") is not None for k in jev_runs))
    diff = [i for i in ref if len({bool(I[k][i]["flagged"]) for k in jev_runs}) > 1]
    m["jev_noise"] = {"items": len(spreads), "median_spread": spreads[len(spreads) // 2],
                      "p99_spread": spreads[int(0.99 * len(spreads))], "max_spread": spreads[-1],
                      "label_differs": len(diff),
                      "label_differs_jev_only": sum(all(I[k][i]["decided_by"] == "jev" for k in jev_runs) for i in diff),
                      "label_differs_band_edge": sum(any(I[k][i]["decided_by"] == "jev" for k in jev_runs) and
                                                     any(I[k][i]["decided_by"] == "jev+llm" for k in jev_runs) for i in diff),
                      "mean_p_min": min(ref[i] for i in diff) if diff else None,
                      "mean_p_max": max(ref[i] for i in diff) if diff else None}
    def direct_flip_margin(ks):
        thresholds = []
        for i in ref:
            ps = [I[k][i]["p"] for k in ks]
            if min(ps) < 0.5 < max(ps):
                thresholds.append(min(max(ps) - 0.5, 0.5 - min(ps)))
        return max(thresholds, default=0.0)
    m["jev_noise"]["direct_flip_margin"] = {
        "all_nine": direct_flip_margin(jev_runs),
        **{s: direct_flip_margin(by_setup[s]) for s in ("DS+Jev", "GPT+Jev", "QWen+Jev")}}

    # T11 reasons in the LLM-only skill -------------------------------------------------
    m["llm_only_reasons"] = {}
    for s in ("DS-LLM", "GPT-LLM", "QWen-LLM"):
        rows = []
        for k in by_setup[s]:
            llm = [i for i in I[k].values() if i["decided_by"] == "llm" and i["question"] != "role"]
            defects = [i for i in llm if i["flagged"]]
            with_reason = [i for i in defects if i.get("reason")]
            reuse = Counter(i["reason"] for i in with_reason)
            rows.append({"run": k, "defect_labels": len(defects), "with_reason": len(with_reason),
                         "without_reason_questions": dict(Counter(i["question"] for i in defects if not i.get("reason"))),
                         "distinct": len(reuse), "max_reuse": max(reuse.values()) if reuse else 0,
                         "words": statistics.fmean(len(i["reason"].split()) for i in with_reason) if with_reason else None})
        m["llm_only_reasons"][s] = rows

    # Uniqueness pairs flagged (majority) -----------------------------------------------
    m["duplicate_pairs_majority"] = {}
    for s, ks in by_setup.items():
        pairs = [i for i in I[ks[0]] if I[ks[0]][i]["question"] == "duplicate" and all(i in I[k] for k in ks)
                 and majority([bool(I[k][i]["flagged"]) for k in ks])]
        m["duplicate_pairs_majority"][s] = sorted(pairs)

    # T10 reviewers -------------------------------------------------------------------
    m["reviewers"] = reviewers(runs, V, xlsx, by_setup)
    return m


def reviewers(runs, V, xlsx, by_setup):
    norm = lambda t: re.sub(r"\s+", " ", str(t or "")).strip().lower()
    strip = lambda t: re.sub(r"(?im)^\s*(given|when|then|and|but)\s+", "", str(t or ""))
    ws = openpyxl.load_workbook(xlsx, data_only=True).worksheets[0]
    rows = list(ws.iter_rows(min_row=2, values_only=True))
    first = next(iter(runs.values()))["data"]
    scen = [(f["path"], sc["sid"], sc["title"], " ".join(s["text"] for s in sc["steps"]))
            for f in first["features"] for sc in f["scenarios"]]
    used, mapping = set(), {}
    for n, row in enumerate(rows, 2):
        body = norm(strip(" ".join(str(x or "") for x in row[2:5])))
        def score(s):
            return (difflib.SequenceMatcher(None, norm(row[1]), norm(s[2])).ratio() * 0.5
                    + difflib.SequenceMatcher(None, body, norm(strip(s[3]))).ratio() * 0.5)
        best = max((s for s in scen if s[:2] not in used), key=score)
        used.add(best[:2])
        mapping[n] = {"file": best[0], "sid": best[1], "similarity": round(score(best), 3),
                      "excel_scenario": str(row[1] or "").strip()}
    cols = {"Integrity": 9, "Essentiality": 8, "Singularity": 10, "Uniqueness": 7}
    labels = {a: {(mapping[n]["file"], mapping[n]["sid"]): str(row[c] or "").strip().lower() == "no"
                  for n, row in enumerate(rows, 2)} for a, c in cols.items()}
    out = {"mapping": mapping, "reviewer_violations": {}, "runs": {}}
    for a in cols:
        out["reviewer_violations"][a] = sum(labels[a].values())
    for k in runs:
        out["runs"][k] = {}
        for a in cols:
            keys = [key for key in labels[a] if V[k][(key[0], key[1], a)] is not None]
            tool = {key: V[k][(key[0], key[1], a)] for key in keys}
            out["runs"][k][a] = {"assessed": len(keys),
                                 "agree": sum(tool[key] == labels[a][key] for key in keys),
                                 "fp": sum(tool[key] and not labels[a][key] for key in keys),
                                 "fn": sum((not tool[key]) and labels[a][key] for key in keys),
                                 "reviewer_violations_assessed": sum(labels[a][key] for key in keys)}
    return out


def qwen_analysis(runs, xlsx):
    """Supplement to the frozen twelve-run analysis, using the same scenario/item keys."""
    setups = SETUPS
    groups = {s: [k for k, r in runs.items() if r["setup"] == s] for s in setups}
    if any(len(v) != 3 for v in groups.values()):
        raise SystemExit("Expected three runs in each of the six setups")
    v = {k: verdicts(r["data"]) for k, r in runs.items()}
    items_by_run = {k: items(r["data"]) for k, r in runs.items()}
    first = next(iter(v))
    verdict_keys = [key for key in v[first] if key[2] in ATTRIBUTES]
    item_keys = set(items_by_run[first])
    if any(set(items_by_run[k]) != item_keys or
           {key for key in v[k] if key[2] in ATTRIBUTES} != set(verdict_keys) for k in runs):
        raise SystemExit("Run plans or scenario verdict keys differ")
    judged_keys = sorted(i for i in item_keys if judged(items_by_run[first][i]))
    out = {"planned_items": len(item_keys), "judged_items": len(judged_keys), "setups": {},
           "comparisons": {}, "reviewers": {}, "costs": {}}
    for setup in ("QWen-LLM", "QWen+Jev"):
        ks = groups[setup]
        pooled = {a: [runs[k]["data"]["summary"]["pooled"][a]["pct"] for k in ks]
                  for a in ATTRIBUTES + ["Scenarios with no QABAGE defect"]}
        out["setups"][setup] = {
            "runs": ks,
            "pooled": {a: {"runs": vals, "mean": statistics.fmean(vals),
                            "sd": statistics.stdev(vals)} for a, vals in pooled.items()},
            "verdicts_differ": {a: sum(len({v[k][key] for k in ks}) > 1 for key in verdict_keys if key[2] == a)
                                for a in ATTRIBUTES},
            "items_differ": sum(len({bool(items_by_run[k][i]["flagged"]) for k in ks}) > 1 for i in judged_keys),
            "no_defect_unanimous": sum(len({v[k][key] for k in ks}) == 1 for key in verdict_keys),
        }
        out["setups"][setup]["verdicts_differ_total"] = sum(out["setups"][setup]["verdicts_differ"].values())
        out["costs"][setup] = []
        for k in ks:
            r = runs[k]
            out["costs"][setup].append({"run": k, "chat_export": r["chat_export"],
                                         "chat_export_sha256": r["chat_export_sha256"],
                                         "agent_cost_usd": r["agent_cost_usd"],
                                         "agent_cost_note": r["agent_cost_note"],
                                         "agent_api_seconds": r["agent_api_seconds"],
                                         "agent_wall_seconds": r["agent_wall_seconds"],
                                         "jev_cost_usd": r["data"]["run"].get("jev", {}).get("cost_usd", 0)})

    def compare(left, right):
        a, b = groups[left], groups[right]
        vd = {attr: sum(majority([v[k][key] for k in a]) != majority([v[k][key] for k in b])
                        for key in verdict_keys if key[2] == attr) for attr in ATTRIBUTES}
        item_diff = [i for i in judged_keys if majority([bool(items_by_run[k][i]["flagged"]) for k in a])
                     != majority([bool(items_by_run[k][i]["flagged"]) for k in b])]
        return {"verdicts": vd, "verdicts_total": sum(vd.values()), "items": len(item_diff),
                "left_stricter": sum(majority([bool(items_by_run[k][i]["flagged"]) for k in a]) for i in item_diff),
                "right_stricter": sum(majority([bool(items_by_run[k][i]["flagged"]) for k in b]) for i in item_diff),
                "items_by_question": dict(sorted(Counter(items_by_run[a[0]][i]["question"] for i in item_diff).items()))}

    for left, right in (("QWen-LLM", "QWen+Jev"), ("DS-LLM", "QWen-LLM"),
                        ("GPT-LLM", "QWen-LLM"), ("DS+Jev", "QWen+Jev"),
                        ("GPT+Jev", "QWen+Jev")):
        out["comparisons"][f"{left} vs {right}"] = compare(left, right)
    review = reviewers(runs, v, xlsx, groups)
    out["reviewers"] = {k: review["runs"][k] for setup in ("QWen-LLM", "QWen+Jev") for k in groups[setup]}
    return out


# ---------------------------------------------------------------------------
def tables(m):
    L = ["# QABAGE skill runs — generated tables", "",
         "Generated by `qabage_compare_runs.py` from the files in `manifest.json` (SHA-256 checked). "
         "Do not edit by hand: re-run the script.", ""]
    L += ["## T0. Runs and provenance", "",
          "| Run | File | Skill | Model | Finished | Files | Suites | Scenarios | Rule items | Model-judged items | Jev calls | Jev input tokens | Jev cost (USD) | Jev wall (s) | Jev undecided | LLM items |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, r in m["runs"].items():
        L.append(f"| {k} | `{r['file']}` | {r['skill']} | {r['model']} | {r['finished']} | {r['files']} | {r['suites']} | "
                 f"{r['scenarios']} | {r['rule_items']} | {r['model_items']} | {r.get('jev_calls', '–')} | "
                 f"{r.get('jev_tokens', '–')} | {r.get('jev_cost', '–')} | {r.get('jev_wall_s', '–')} | "
                 f"{r.get('jev_undecided', '–')} | {r['llm_items']} |")
    some = next(iter(m["runs"].values()))
    L += ["", f"Same planned items in all eighteen runs: **{m['same_planned_items_in_all_runs']}**. "
          f"Scope `{some['scope']}`, literals `{some['literals']}`, spaCy {some['nlp']['spacy']} / "
          f"{some['nlp']['model']} {some['nlp']['model_version']}. Jev runs: model "
          f"{', '.join(next(r for r in m['runs'].values() if 'jev_model' in r)['jev_model'])}, "
          f"{next(r for r in m['runs'].values() if 'samples' in r)['samples']} samples, margin "
          f"{next(r for r in m['runs'].values() if 'margin' in r)['margin']}. LLM-only runs: reasons required for "
          f"`{next(r for r in m['runs'].values() if 'reasons' in r)['reasons']}`.", ""]

    L += ["## T1. Attributes: % of scenarios satisfied (pooled), per run, mean, SD, range", "",
          "| Attribute | " + " | ".join(f"{s} (r1 / r2 / r3)" for s in SETUPS) + " | " + " | ".join(f"{s} mean ± SD" for s in SETUPS) + " |",
          "|---|" + "---|" * (2 * len(SETUPS))]
    for a in ATTRIBUTES + ["Scenarios with no QABAGE defect"]:
        cells, means = [], []
        for s in SETUPS:
            if a == "Scenarios with no QABAGE defect":
                vals = m["setups"][s]["no_defect"]
                mean, sd = statistics.fmean(vals), statistics.stdev(vals)
            else:
                d = m["setups"][s]["attributes"][a]
                vals, mean, sd = d["runs"], d["mean"], d["sd"]
            cells.append(" / ".join(fmt(v) for v in vals))
            means.append(f"{fmt(mean)} ± {fmt(sd, 2)}")
        L.append(f"| {a} | " + " | ".join(cells) + " | " + " | ".join(means) + " |")
    L += ["", "## T2. Sub-measures: mean % over 3 runs", "",
          "| Sub-measure | " + " | ".join(SETUPS) + " |", "|---|" + "---|" * len(SETUPS)]
    for a in SUBS:
        L.append(f"| {a} | " + " | ".join(fmt(m["setups"][s]["attributes"][a]["mean"]) for s in SETUPS) + " |")

    L += ["", "## T3. Run-to-run stability within a setup", "",
          "Verdicts (of 400 = 50 scenarios × 8 attributes) whose value differs between the 3 runs, and judged items "
          "whose defect / no-defect answer differs.", "",
          "| Setup | " + " | ".join(ATTRIBUTES) + " | Total verdicts | Judged items that differ |",
          "|---|" + "---|" * (len(ATTRIBUTES) + 2)]
    for s in SETUPS:
        d = m["setups"][s]
        L.append(f"| {s} | " + " | ".join(str(d["verdicts_differ"][a]) for a in ATTRIBUTES)
                 + f" | {d['verdicts_differ_total']} | {d['items_differ']} of {d['judged_items']} |")
    L += ["", "| Skill (all nine runs: three LLMs × 3) | Verdicts that differ | Unanimous |", "|---|---|---|"]
    for name, d in m["nine_run_unanimity"].items():
        L.append(f"| {name} | {d['differ']} | {d['unanimous']} of {d['of']} |")
    L += ["", "Judged items that differ, by question:", ""]
    for s in SETUPS:
        L.append(f"- {s}: {counts(m['setups'][s]['items_differ_by_question'])}")

    for title, block, first, second in (("T4. Between LLMs within one skill (majority of 3 runs each)", m["between_llms"], "First", "Second"),
                                        ("T5. Between the two skills for one LLM (majority of 3 runs each)", m["between_skills"], "LLM-only", "Jev+LLM")):
        L += ["", f"## {title}", "",
              "| Comparison | " + " | ".join(ATTRIBUTES) + " | Verdicts | Judged items | " + f"{first} stricter | {second} stricter |",
              "|---|" + "---|" * (len(ATTRIBUTES) + 4)]
        for name, d in block.items():
            L.append(f"| {name} | " + " | ".join(str(d["verdicts"][a]) for a in ATTRIBUTES)
                     + f" | {d['verdicts_total']} | {d['items']} of {d['items_of']} | {d['first_stricter']} | {d['second_stricter']} |")
        L += [""] + [f"- {name}, items by question: {counts(d['items_by_question'])}" for name, d in block.items()]

    L += ["", "## T6. Share of judged items labelled as a defect, by Jev zone (mean of 3 runs)", "",
          f"Jev zone = mean Jev probability over the nine Jev+LLM runs. Items per zone: {counts(m['jev_zones'])}.", "",
          "| Jev zone | " + " | ".join(SETUPS) + " |", "|---|" + "---|" * len(SETUPS)]
    for z in ("violated", "undecided", "correct"):
        L.append(f"| {z} (n = {m['jev_zones'][z]}) | " + " | ".join(f"{100 * m['defect_share_by_zone'][s][z]:.1f}%" for s in SETUPS) + " |")
    L += ["", "| LLM-only setup | 'No defect' where Jev is confident of a defect | 'Defect' where Jev is confident of none |", "|---|---|---|"]
    for s, d in m["contradictions"].items():
        L.append(f"| {s} | {d['no_defect_where_jev_violated']:.1f} of {m['jev_zones']['violated']} "
                 f"({100 * d['no_defect_where_jev_violated'] / m['jev_zones']['violated']:.1f}%) | "
                 f"{d['defect_where_jev_correct']:.1f} of {m['jev_zones']['correct']} "
                 f"({100 * d['defect_where_jev_correct'] / m['jev_zones']['correct']:.1f}%) |")

    L += ["", "## T7. Defect rate per question over all judged items (mean of 3 runs)", "",
          "| Question | Items | " + " | ".join(SETUPS) + " |", "|---|---|" + "---|" * len(SETUPS)]
    for q, d in m["defect_rate_by_question"].items():
        L.append(f"| {q} | {d['n']} | " + " | ".join(f"{100 * d[s]:.1f}%" for s in SETUPS) + " |")
    L += ["", "References Jev flags with confidence (mean p ≥ 0.65): runs (of 3) in which each setup labels them ungrounded", "",
          "| Item | Reference | Jev mean p | " + " | ".join(SETUPS) + " |", "|---|---|---|" + "---|" * len(SETUPS)]
    for r in m["references_jev_confident"]:
        L.append(f"| `{r['item']}` | {r['reference']} | {r['jev_p']:.2f} | " + " | ".join(str(r[s]) for s in SETUPS) + " |")

    L += ["", "## T8. The LLM on the items Jev left undecided (qabage-gherkin-jev)", "",
          "| Run | Items | 'No defect' | Same label as Jev's leaning | Distinct reasons | Words per reason |", "|---|---|---|---|---|---|"]
    for s, d in m["llm_on_undecided"].items():
        for r in d["runs"]:
            L.append(f"| {r['run']} | {r['items']} | {100 * r['no_defect_share']:.1f}% | {100 * r['agrees_with_jev_leaning']:.1f}% | "
                     f"{r['distinct_reasons']} | {r['words_per_reason']:.1f} |")
    L += [""] + [f"- {s}: items the LLM decided in all 3 runs: {d['decided_in_all_runs']}; same defect / no-defect answer in all 3: {d['unanimous']}"
                 for s, d in m["llm_on_undecided"].items()]

    L += ["", "## T8b. Hybrid verdicts that depend on an LLM decision (⚠), per run", "",
          "| Run | " + " | ".join(ATTRIBUTES) + " | Total |", "|---|" + "---|" * (len(ATTRIBUTES) + 1)]
    for k, d in m["warning_verdicts"].items():
        L.append(f"| {k} | " + " | ".join(str(d[a]) for a in ATTRIBUTES) + f" | {sum(d.values())} |")

    n = m["jev_noise"]
    L += ["", "## T9. Jev's own variation across the nine Jev+LLM runs", "",
          f"- Judged items with a Jev probability in every run: {n['items']}. Spread (max − min of the per-run mean p): "
          f"median {n['median_spread']:.3f}, p99 {n['p99_spread']:.3f}, max {n['max_spread']:.3f}.",
          f"- Items whose final defect / no-defect label differs across the nine runs: {n['label_differs']}; decided by Jev alone in all nine: "
          f"{n['label_differs_jev_only']}; decided by Jev in some runs and by the LLM in others (band edge): {n['label_differs_band_edge']}; "
          f"their mean p ranges from {fmt(n['mean_p_min'], 2)} to {fmt(n['mean_p_max'], 2)}.",
          "- Largest direct violated/correct flip threshold: "
          + ", ".join(f"{name} {value:.3f}" for name, value in n["direct_flip_margin"].items())
          + "; a margin strictly above the threshold prevents such flips in these runs."]

    L += ["", "## T10. Agreement with the reviewers (Data.xlsx), labels used only to measure", "",
          f"Reviewer violations over all 50 rows: {counts(m['reviewers']['reviewer_violations'])}. Uniqueness is assessed only on scenarios that share "
          "a file with another scenario.", "",
          "| Run | " + " | ".join(f"{a} agree (FP/FN)" for a in ("Integrity", "Essentiality", "Singularity", "Uniqueness")) + " |", "|---|---|---|---|---|"]
    for k, d in m["reviewers"]["runs"].items():
        L.append(f"| {k} | " + " | ".join(f"{d[a]['agree']}/{d[a]['assessed']} ({d[a]['fp']}/{d[a]['fn']})"
                                           for a in ("Integrity", "Essentiality", "Singularity", "Uniqueness")) + " |")

    L += ["", "## T11. Reasons in the LLM-only skill (defect labels)", "",
          "| Run | Defect labels | With a reason | Without (by question) | Distinct reasons | Max reuse | Words per reason |", "|---|---|---|---|---|---|---|"]
    for s, rows in m["llm_only_reasons"].items():
        for r in rows:
            L.append(f"| {r['run']} | {r['defect_labels']} | {r['with_reason']} | {counts(r['without_reason_questions'])} | {r['distinct']} | "
                     f"{r['max_reuse']} | {fmt(r['words'])} |")

    L += ["", "## T12. Duplicate pairs flagged (majority of 3 runs)", ""]
    for s, pairs in m["duplicate_pairs_majority"].items():
        L.append(f"- {s}: " + (", ".join(f"`{p}`" + (" (across files)" if "~F" in p else "") for p in pairs) or "none"))

    L += ["", "## A1. Data.xlsx row → scenario mapping used for T10", "",
          "| Row | Excel scenario | File | Scenario | Similarity |", "|---|---|---|---|---|"]
    for row, d in m["reviewers"]["mapping"].items():
        L.append(f"| {row} | {d['excel_scenario'][:60]} | `{d['file']}` | {d['sid']} | {d['similarity']} |")
    q = m["qwen"]
    L += ["", "## T13. Local QWen: attribute scores and run variation", "",
          f"All {q['planned_items']} planned item IDs match the original runs; {q['judged_items']} are judged items after excluding role diagnostics.", "",
          "| Attribute | QWen-LLM (r1 / r2 / r3) | Mean ± SD | QWen+Jev (r1 / r2 / r3) | Mean ± SD |",
          "|---|---|---|---|---|"]
    for a in ATTRIBUTES + ["Scenarios with no QABAGE defect"]:
        cells = []
        for s in ("QWen-LLM", "QWen+Jev"):
            d = q["setups"][s]["pooled"][a]
            cells.extend([" / ".join(fmt(x) for x in d["runs"]), f"{fmt(d['mean'])} ± {fmt(d['sd'], 2)}"])
        L.append(f"| {a} | " + " | ".join(cells) + " |")
    L += ["", "| Setup | " + " | ".join(ATTRIBUTES) + " | Verdicts changing (of 400) | Judged items changing |",
          "|---|" + "---|" * (len(ATTRIBUTES) + 2)]
    for s in ("QWen-LLM", "QWen+Jev"):
        d = q["setups"][s]
        L.append(f"| {s} | " + " | ".join(str(d["verdicts_differ"][a]) for a in ATTRIBUTES)
                 + f" | {d['verdicts_differ_total']} | {d['items_differ']} of {q['judged_items']} |")
    L += ["", "## T14. QWen majority comparisons (three runs per setup)", "",
          "| Comparison | " + " | ".join(ATTRIBUTES) + " | Verdicts | Judged items | First stricter | Second stricter |",
          "|---|" + "---|" * (len(ATTRIBUTES) + 4)]
    for name, d in q["comparisons"].items():
        L.append(f"| {name} | " + " | ".join(str(d["verdicts"][a]) for a in ATTRIBUTES)
                 + f" | {d['verdicts_total']} | {d['items']} of {q['judged_items']} | {d['left_stricter']} | {d['right_stricter']} |")
    L += [""] + [f"- {name}, items by question: {counts(d['items_by_question'])}" for name, d in q["comparisons"].items()]
    L += ["", "## T15. QWen agreement with the reviewers", "",
          "| Run | " + " | ".join(f"{a} agree (FP/FN)" for a in ("Integrity", "Essentiality", "Singularity", "Uniqueness")) + " |",
          "|---|---|---|---|---|"]
    for k, d in q["reviewers"].items():
        L.append(f"| {k} | " + " | ".join(f"{d[a]['agree']}/{d[a]['assessed']} ({d[a]['fp']}/{d[a]['fn']})"
                                           for a in ("Integrity", "Essentiality", "Singularity", "Uniqueness")) + " |")
    L += ["", "## T16. QWen agent cost from chat exports", "",
          "The local QWen inference charge was €0. The export's `/usage` Total cost is a token-based estimate for an unknown model, not an amount paid. Jev is a separate metered service cost. Per-run API/wall durations come from the same exports; the three runs in each setup were conducted in parallel, so these are session durations and must not be summed as elapsed experiment time.", "",
          "| Run | Chat export | Reported estimate (USD) | QWen local charge (EUR) | Jev metered cost (USD) | API duration | Wall duration |",
          "|---|---|---:|---:|---:|---:|---:|"]
    for s, rows in q["costs"].items():
        for r in rows:
            L.append(f"| {r['run']} | `{r['chat_export']}` | {r['agent_cost_usd']:.2f} | 0.00 | "
                     f"{r['jev_cost_usd']:.6f} | {duration_text(r['agent_api_seconds'])} | "
                     f"{duration_text(r['agent_wall_seconds'])} |")
    for s, rows in q["costs"].items():
        L.append(f"- {s}: local QWen inference charge €0; mean separate Jev charge "
                 f"${statistics.fmean(r['jev_cost_usd'] for r in rows):.6f}; mean export estimate "
                 f"${statistics.fmean(r['agent_cost_usd'] for r in rows):.2f}; mean per-run wall duration "
                 f"{duration_text(statistics.fmean(r['agent_wall_seconds'] for r in rows))}.")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("manifest")
    ap.add_argument("--data-dir", default=".")
    ap.add_argument("--out-dir", default=".")
    args = ap.parse_args()
    manifest, runs, xlsx = load(args.manifest, args.data_dir)
    metrics = analyse(runs, xlsx)
    metrics["qwen"] = qwen_analysis(runs, xlsx)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "metrics.json").write_text(json.dumps(metrics, indent=1, default=str, sort_keys=True))
    (out / "tables.md").write_text(tables(metrics))
    print(f"Wrote {out / 'metrics.json'} and {out / 'tables.md'}.")


if __name__ == "__main__":
    main()
