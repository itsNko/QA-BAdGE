"""
stability.py — how reproducible are repeated runs of the same configuration? No labels needed.

`python3 scripts/qabage.py stability run1.json run2.json run3.json [--out stability.md]`

Reports, from two or more qabage.json files of the same files and settings:
  1. per attribute: pooled % per run, mean, SD, max - min, and how many scenario verdicts differ
     between runs;
  2. per question: items whose Jev band (violated / undecided / correct) differs between runs,
     HARD flips (violated in one run, correct in another), final-label flips (after the LLM), and the
     spread of Jev's mean probability across runs;
  3. the smallest band margin that would have prevented every observed hard flip, which is how
     BAND_MARGIN in config.py is set without looking at labels;
  4. how many items the LLM decided per run, and how often those decisions agree across runs.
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
    settings = [(r["run"].get("literals"), r["run"].get("settings", {}).get("samples"), r["run"].get("scope")) for r in runs]
    if len(set(settings)) > 1:
        lines += [f"**Warning:** the runs differ in settings (literals, samples, scope): {settings}", ""]

    # 1. attributes ------------------------------------------------------------------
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

    # 2. questions ---------------------------------------------------------------------
    items = [_items(r) for r in runs]
    common = sorted(set.intersection(*(set(i) for i in items)))
    per_q = defaultdict(lambda: {"n": 0, "band": 0, "hard": 0, "final": 0, "spreads": [], "need": 0.0})
    for item_id in common:
        versions = [i[item_id] for i in items]
        q = versions[0]["question"]
        stats = per_q[q]
        stats["n"] += 1
        if versions[0].get("decided_by") == "rule":
            continue
        bands = [v.get("band") for v in versions]
        if len(set(bands)) > 1:
            stats["band"] += 1
        if "violated" in bands and "correct" in bands:
            stats["hard"] += 1
        if len({v.get("flagged") for v in versions}) > 1:
            stats["final"] += 1
        ps = [v["p"] for v in versions if v.get("p") is not None]
        if len(ps) == k:
            stats["spreads"].append(max(ps) - min(ps))
            lo, hi = min(ps), max(ps)
            if lo < 0.5 <= hi:   # a margin up to min(hi - .5, .5 - lo) still lets this item flip hard
                stats["need"] = max(stats["need"], min(hi - 0.5, 0.5 - lo))
    lines += ["## 2. Questions (items present in every run; rules excluded from the flip counts)", "",
              "| Question | Items | Band differs | Hard flips (violated vs correct) | Final label differs | "
              "Spread of p: median | p95 | max | Margin needed |", "|---|---|---|---|---|---|---|---|---|"]
    needed = 0.0
    for q in sorted(per_q):
        s = per_q[q]
        spreads = sorted(s["spreads"])
        p95 = spreads[min(len(spreads) - 1, int(round(0.95 * (len(spreads) - 1))))] if spreads else None
        needed = max(needed, s["need"])
        lines.append(f"| {q} | {s['n']} | {s['band']} | {s['hard']} | {s['final']} | "
                     f"{_fmt(statistics.median(spreads) if spreads else None)} | {_fmt(p95)} | "
                     f"{_fmt(spreads[-1] if spreads else None)} | {_fmt(s['need'], 3)} |")
    lines += ["", "## 3. Band margin", "",
              f"The smallest margin that would have prevented every hard flip observed here is **> {needed:.3f}** "
              "(per question in the last column). A margin above it turns those items into 'undecided' in at "
              "least one run instead of flipping between violated and correct. Set `BAND_MARGIN` in config.py "
              "from this figure over several runs, never from labelled data.", ""]

    # 4. LLM decisions -------------------------------------------------------------------
    llm_ids = [{i for i, v in run.items() if v.get("decided_by") in ("llm", "jev+llm")} for run in items]
    union = set.union(*llm_ids)
    in_all = [i for i in union if all(i in run for run in items)]
    agree = sum(len({run[i]["flagged"] for run in items}) == 1 for i in in_all)
    lines += ["## 4. LLM decisions (items Jev left undecided)", "",
              "| Run | Items decided by the LLM |", "|---|---|"]
    lines += [f"| Run {n + 1} | {len(ids)} |" for n, ids in enumerate(llm_ids)]
    lines += ["", f"Items decided by the LLM in at least one run: {len(union)}; "
              f"same final verdict in every run: {agree} of {len(in_all)}.", ""]
    return "\n".join(lines)


def margin_preview(result, values):
    """How many Jev items each margin would leave undecided, from the samples stored in one run.
    No labels, no new Jev calls. An item is undecided when its mean p is within the margin of 0.5
    or its samples fall on both sides of 0.5. Role (diagnostic) items are never sent to the LLM."""
    items = [i for i in _items(result).values()
             if i.get("p_samples") and i["decided_by"] in ("jev", "jev+llm") and i["question"] != "role"]
    spreads = sorted(i["spread"] for i in items)
    p95 = spreads[min(len(spreads) - 1, int(round(0.95 * (len(spreads) - 1))))] if spreads else 0.0
    used = result["run"]["settings"]["band_margin"]
    lines = ["# Band margin preview", "",
             f"{len(items)} Jev items with samples. Margin used in this run: "
             f"{', '.join(sorted({str(m) for m in used.values()}))}. Spread of one item's samples: "
             f"median {statistics.median(spreads) if spreads else 0:.3f}, p95 {p95:.3f}, "
             f"max {spreads[-1] if spreads else 0:.3f}.", "",
             "Items left undecided, and therefore decided by the LLM, per margin:", "",
             "| Attribute | Items | " + " | ".join(f"m = {v}" for v in values) + " |",
             "|---|---|" + "---|" * len(values)]
    for attribute in ATTRIBUTES:
        group = [i for i in items if i["attribute"] == attribute]
        if not group:
            continue
        counts = [sum(abs(i["p"] - 0.5) < v or min(i["p_samples"]) < 0.5 <= max(i["p_samples"]) for i in group)
                  for v in values]
        lines.append(f"| {attribute} | {len(group)} | " + " | ".join(str(c) for c in counts) + " |")
    totals = [sum(abs(i["p"] - 0.5) < v or min(i["p_samples"]) < 0.5 <= max(i["p_samples"]) for i in items)
              for v in values]
    lines.append(f"| **All** | {len(items)} | " + " | ".join(f"**{t}**" for t in totals) + " |")
    lines += ["", "A hard flip (violated in one run, correct in another) needs an item's probability to move by twice "
              "the margin, so the margin should stay above half the largest spread you see across repeated runs "
              "(`qabage.py stability`). Choose it from that, never from labelled data."]
    return "\n".join(lines)
