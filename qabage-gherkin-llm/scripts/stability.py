"""
stability.py — how reproducible are repeated runs of the same configuration? No labels needed.

`python3 scripts/qabage.py stability run1.json run2.json run3.json [--out stability.md]`

Reports, from two or more qabage.json files of the same files and settings:
  1. per attribute (and sub-measure): pooled % per run, mean, SD, max - min, and how many scenario
     verdicts differ between runs;
  2. per question: how many of the LLM's labels differ between runs (rules excluded), and which
     defect labels are given in only some of the runs.
The same report exists in qabage-gherkin-jev, so the two skills can be compared directly.
"""
import statistics
from collections import defaultdict

from aggregate import ATTRIBUTES, SUB_MEASURES


def _items(result):
    seen = {}
    for f in result["features"]:
        for item in f["items"] + f.get("cross_file_items", []):
            seen[item["id"]] = item
    for suite in result["suites"]:
        for item in suite.get("pairs", []):
            seen[item["id"]] = item
    return seen


def _verdicts(result):
    out = {}
    for f in result["features"]:
        for sc in f["scenarios"]:
            for name, v in list(sc["verdicts"].items()) + list(sc["sub"].items()):
                out[(f["path"], sc["sid"], name)] = None if v is None else v["violated"]
    return out


def _fmt(x, digits=2):
    return "-" if x is None else f"{x:.{digits}f}"


def compare(runs, names):
    k = len(runs)
    if k < 2:
        return "Give at least two qabage.json files."
    lines = [f"# Stability across {k} runs", "", "Runs: " + ", ".join(names), ""]
    settings = [(r["run"].get("literals"), r["run"].get("scope"), r["run"].get("reasons")) for r in runs]
    if len(set(settings)) > 1:
        lines += [f"**Warning:** the runs differ in settings (literals, scope, reasons): {settings}", ""]

    verdicts = [_verdicts(r) for r in runs]
    lines += ["## 1. Attributes (% of scenarios satisfied)", "",
              "| Attribute | " + " | ".join(f"Run {i + 1}" for i in range(k)) + " | Mean | SD | Max-min | Scenarios that differ |",
              "|---|" + "---|" * (k + 4)]
    for name in ATTRIBUTES + SUB_MEASURES:
        pcts = [r["summary"]["pooled"].get(name, {}).get("pct") for r in runs]
        keys = {key for v in verdicts for key in v if key[2] == name}
        differ = sum(len({v.get(key) for v in verdicts}) > 1 for key in keys)
        values = [p for p in pcts if p is not None]
        mean = statistics.fmean(values) if values else None
        sd = statistics.stdev(values) if len(values) > 1 else None
        spread = max(values) - min(values) if values else None
        lines.append(f"| {name} | " + " | ".join(_fmt(p, 1) for p in pcts)
                     + f" | {_fmt(mean, 2)} | {_fmt(sd, 2)} | {_fmt(spread, 1)} | {differ} of {len(keys)} |")
    lines.append("")

    items = [_items(r) for r in runs]
    common = sorted(set.intersection(*(set(i) for i in items)))
    per_q = defaultdict(lambda: {"n": 0, "label": 0, "defect": 0})
    judged = 0
    for item_id in common:
        versions = [i[item_id] for i in items]
        stats = per_q[versions[0]["question"]]
        stats["n"] += 1
        if versions[0].get("decided_by") == "rule":
            continue
        judged += 1
        if len({v.get("label") for v in versions}) > 1:
            stats["label"] += 1
        if len({bool(v.get("flagged")) for v in versions}) > 1:
            stats["defect"] += 1
    lines += ["## 2. Questions (items present in every run; rule decisions never differ)", "",
              "| Question | Items | Label differs | Defect / no defect differs |", "|---|---|---|---|"]
    for q in sorted(per_q):
        s = per_q[q]
        lines.append(f"| {q} | {s['n']} | {s['label']} | {s['defect']} |")
    total = sum(s["defect"] for s in per_q.values())
    lines += ["", f"Items whose defect / no-defect answer differs between runs: {total} of {judged} judged items.", ""]
    return "\n".join(lines)
