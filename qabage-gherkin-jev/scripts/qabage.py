#!/usr/bin/env python3
"""
qabage.py — QABAGE quality of Gherkin scenarios (code + Jev + minimal LLM).

  prepare    parse, lint, linguistic preprocessing, decide rules, plan every Jev call
  jev        send every call to Jev (JEV_SAMPLES times), write the review packet if needed
  validate   check the LLM's review answers
  finalize   apply reviews, aggregate, write qabage.json and qabage.xlsx, delete the work folder
  render     rebuild the workbook from an existing qabage.json (formatting only)
  stability  compare repeated runs (qabage.json files) of the same configuration
  margins    preview how many items each band margin would send to the LLM (one qabage.json)

Run with the venv python printed by `python3 scripts/env.py check`.
"""
import argparse
import json
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import aggregate  # noqa: E402
import config  # noqa: E402
import env  # noqa: E402
import excel  # noqa: E402
import jev_run  # noqa: E402
import packets  # noqa: E402
import parse  # noqa: E402
import nlp  # noqa: E402
import plan  # noqa: E402
import rules  # noqa: E402
import stability  # noqa: E402
from jev_client import JevError, route_config  # noqa: E402

LINT_CONFIG = HERE / "env" / "gherkin-lint.json"


def load(work, name):
    return json.loads((Path(work) / name).read_text(encoding="utf-8"))


def save(work, name, data):
    (Path(work) / name).write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")


# ---------------------------------------------------------------------------
# Grouping: suites are used by Ubiquity and by Uniqueness across files; every QABAGE verdict
# other than Ubiquity is computed within one feature file
# ---------------------------------------------------------------------------
def collect_features(paths):
    files = []
    for p in map(Path, paths):
        files += sorted(p.rglob("*.feature")) if p.is_dir() else [p]
    return sorted({f.resolve() for f in files})


def assign_suites(files, root, scope, suite_map_path):
    def rel(f):
        try:
            return str(f.relative_to(root))
        except ValueError:
            return str(f)
    if scope == "per-file":
        return {f: rel(f) for f in files}
    if scope == "set":
        return {f: "set" for f in files}
    if suite_map_path:
        mapping = json.loads(Path(suite_map_path).read_text())
        suites = {}
        for f in files:
            owners = [name for name, patterns in mapping.items()
                      if any(rel(f) == p or (p.endswith("/") and rel(f).startswith(p)) for p in patterns)]
            if len(owners) != 1:
                raise SystemExit(f"{rel(f)} matches {len(owners)} suites in the map; each file needs exactly one.")
            suites[f] = owners[0]
        return suites
    return {f: rel(f).split("/")[0] if "/" in rel(f) else "(root)" for f in files}


# ---------------------------------------------------------------------------
def annotate(state, literals):
    """Attach the noun phrases of every step and title (nlp.py), parsed once, in sorted order."""
    texts = []
    for f in state["files"]:
        doc = f["doc"]
        texts += [doc["title"] or "", doc["description"]] + [s["text"] for s in doc["background"]]
        for sc in doc["scenarios"]:
            texts += [sc["title"]] + [s["text"] for s in sc["steps"]]
    phrases = nlp.analyze([parse.parse_text(t, literals) for t in texts])

    def of(text):
        return phrases.get(parse.parse_text(text or "", literals), [])

    for f in state["files"]:
        doc = f["doc"]
        doc["title_np"], doc["description_np"] = of(doc["title"]), of(doc["description"])
        for step in doc["background"]:
            step["np"] = of(step["text"])
        for sc in doc["scenarios"]:
            sc["title_np"] = of(sc["title"])
            for step in sc["steps"]:
                step["np"] = of(step["text"])
            sc["background"] = doc["background"]


def cmd_prepare(args):
    started = time.monotonic()
    work = Path(args.work)
    if work.exists():
        shutil.rmtree(work)
    (work / "packets").mkdir(parents=True)
    (work / "answers").mkdir()

    files = collect_features(args.paths)
    if not files:
        raise SystemExit("No .feature files found.")
    root = Path(args.paths[0]).resolve() if Path(args.paths[0]).is_dir() else files[0].parent
    suite_of = assign_suites(files, root, args.scope, args.suite_map)
    lint = parse.run_gherkin_lint(env.resolve_home(args.env_home), LINT_CONFIG, files)

    state = {"scope": args.scope, "literals": args.literals, "files": [], "suite_keys": {}}
    for name in dict.fromkeys(suite_of[f] for f in files):
        state["suite_keys"][f"U{len(state['suite_keys']) + 1}"] = name
    lint_by_fid = {}
    for n, path in enumerate(files, 1):
        parsed = parse.parse_file(path)
        file = {"fid": f"F{n:02d}", "path": str(path), "rel": str(path.relative_to(root)) if root in path.parents else str(path),
                "suite": suite_of[path], **parsed}
        lint_by_fid[file["fid"]] = lint.get(str(path), [])
        state["files"].append(file)
    annotate(state, args.literals)
    state["nlp"] = nlp.model_info()
    rule_items, jev_items, calls = plan.plan_all(state, args.literals)

    save(work, "state.json", state)
    save(work, "items.json", rule_items + jev_items)
    save(work, "calls.json", calls)
    save(work, "lint.json", lint_by_fid)

    questions = sum(len(c["questions"]) for c in calls)
    tokens = sum(len(json.dumps({"s": c["state"], "q": c["questions"]})) // 4 for c in calls)
    scenarios = sum(len(f["doc"]["scenarios"]) for f in state["files"])
    samples = config.JEV_SAMPLES
    print(f"Prepared {len(files)} file(s), {scenarios} scenario(s), {len(state['suite_keys'])} suite(s) "
          f"({args.scope}), literals {args.literals}, {state['nlp']['model']} {state['nlp']['model_version']} "
          f"[{round(time.monotonic() - started, 1)}s].")
    print(f"Rule decisions: {len(rule_items)}. Planned Jev: {len(calls)} call(s), {questions} question(s), "
          f"~{tokens:,} input tokens per sample; x{samples} samples ~${samples * tokens * config.PRICE_PER_MILLION_INPUT_TOKENS / 1e6:.4f}.")
    print("Next: run `jev`.")


def cmd_jev(args):
    work = Path(args.work)
    state, items, calls = load(work, "state.json"), load(work, "items.json"), load(work, "calls.json")
    try:
        route = route_config()
    except JevError as error:
        raise SystemExit(f"Jev is not configured: {error}")
    if args.samples < 1:
        raise SystemExit("--samples must be at least 1.")
    apply_margins(args.margin)

    rule_items = [i for i in items if i.get("decided_by") == "rule"]
    jev_items = [i for i in items if i.get("decided_by") != "rule"]
    for item in jev_items:  # a re-run starts from the plan, never from an old answer
        for key in list(item):
            if key not in PLAN_KEYS:
                item.pop(key)

    started = time.monotonic()
    records = jev_run.run_calls(calls, jev_items, args.samples)
    stats = jev_run.summarize(records, jev_items, time.monotonic() - started, args.samples)
    stats["mock"] = bool(route.get("mock"))

    save(work, "items.json", rule_items + jev_items)
    save(work, "jev.json", {"settings": {"samples": args.samples, "band_margin": config.BAND_MARGIN}, "stats": stats,
                            "calls": records})
    save(work, "call_states.json", {"states": {c["call_id"]: c["state"] for c in calls}})
    write_review_packets(work, state, jev_items)

    print(("MOCK RUN (pseudo-random answers, not a real analysis). " if stats["mock"] else "")
          + f"Jev: {stats['calls']} call(s) ({args.samples} samples each), {stats['failed_calls']} failed, "
          f"{stats['input_tokens']:,} input tokens (${stats['cost_usd']:.4f}), {stats['wall_seconds']}s wall time, "
          f"models {stats['models']}.")
    print(f"{stats['items']} item(s) decided by Jev: {stats['violated']} violated, {stats['correct']} correct, "
          f"{stats['undecided']} undecided; {stats['unanswered_items']} unanswered (failed calls); "
          f"{stats['items_for_llm']} go to the LLM.")
    if stats["failed_calls"]:
        print("Some Jev calls failed: items with no successful sample are in the review packet. If most calls "
              "failed, stop and check the key / route with `jev_client.py selftest` rather than sending "
              "everything to the LLM.")


def apply_margins(specs):
    """--margin 0.10 sets every attribute; --margin Clarity=0.10 sets one. Later flags win."""
    for spec in specs or []:
        name, _, value = spec.rpartition("=")
        try:
            margin = float(value)
        except ValueError:
            raise SystemExit(f"--margin {spec!r}: expected a number or Attribute=number.")
        if not 0 <= margin < 0.5:
            raise SystemExit(f"--margin {spec!r}: the margin must be at least 0 and below 0.5.")
        if name and name not in config.BAND_MARGIN:
            raise SystemExit(f"--margin {spec!r}: unknown attribute {name!r}; use one of {', '.join(config.BAND_MARGIN)}.")
        for attribute in ([name] if name else list(config.BAND_MARGIN)):
            config.BAND_MARGIN[attribute] = margin


# Keys an item has when planned; everything else is a decision and is cleared before a re-run.
PLAN_KEYS = {"id", "fid", "question", "attribute", "unit", "call_id", "sid", "sid_b", "fid_b", "step",
             "keyword_stage", "scope", "suite", "terms", "source", "reference"}


def step_texts(state):
    """(fid, sid, step id) -> step text, to merge identical steps in the review packet."""
    texts = {}
    for f in state["files"]:
        for sc in f["doc"]["scenarios"]:
            for step_id, step in zip(rules.step_ids(sc["steps"]), sc["steps"]):
                texts[(f["fid"], sc["sid"], step_id)] = step["text"]
    return texts


def write_review_packets(work, state, jev_items):
    for old in [Path(work, "packets", "review.md"), Path(work, packets.REVIEW_ANSWER), Path(work, packets.REVIEW_INDEX)]:
        old.unlink(missing_ok=True)
    routed = [item for item in jev_items if item.get("needs_llm")]
    if not routed:
        print("No review packet: Jev decided every item. Run `finalize`.")
        return
    path, index = packets.write_review_packet(work, routed, load(work, "call_states.json"), step_texts(state))
    save(work, packets.REVIEW_INDEX, index)
    print(f"Next: answer the review yourself (one read, one write), then `validate` and `finalize`.\n"
          f"  packets/review.md ({len(index)} review item(s) covering {len(routed)}, {path.stat().st_size // 1024 + 1} kB)  ->  {packets.REVIEW_ANSWER}")


def check_answers(work):
    if not (Path(work) / "jev.json").exists():
        return ["`jev` has not been run"]
    index_path = Path(work) / packets.REVIEW_INDEX
    if not index_path.exists():
        return []  # nothing was routed to the LLM
    index = json.loads(index_path.read_text(encoding="utf-8"))
    items = {item["id"]: item for item in load(work, "items.json")}
    path = Path(work) / packets.REVIEW_ANSWER
    if not path.exists():
        return [f"{packets.REVIEW_ANSWER} missing"]
    return [f"review: {p}" for p in packets.validate_review(path, items, index)]


def cmd_validate(args):
    problems = check_answers(args.work)
    print("OK" if not problems else "REDO:\n  " + "\n  ".join(problems))
    sys.exit(1 if problems else 0)


def cmd_finalize(args):
    work = Path(args.work)
    problems = check_answers(work)
    if problems:
        raise SystemExit("Not ready to finalize:\n  " + "\n  ".join(problems))
    state, items, jev = load(work, "state.json"), load(work, "items.json"), load(work, "jev.json")
    config.BAND_MARGIN.update(jev["settings"]["band_margin"])   # the margins the Jev run actually used
    if (work / packets.REVIEW_INDEX).exists():
        index = load(work, packets.REVIEW_INDEX)
        answers = json.loads((work / packets.REVIEW_ANSWER).read_text(encoding="utf-8"))
        by_id = {item["id"]: item for item in items}
        for rid, item_ids in index.items():
            for item_id in packets.members(item_ids):
                packets.apply_review(by_id[item_id], packets.normalize_answer(answers[rid]))
    run_info = {"scope": state["scope"], "literals": state["literals"], "nlp": state["nlp"],
                "mock": jev["stats"]["mock"], "jev": jev["stats"], "settings": jev["settings"],
                "rule_items": sum(i["decided_by"] == "rule" for i in items),
                "llm_items": sum(i["decided_by"] in ("llm", "jev+llm") for i in items),
                "undecided_by_jev": sum(i.get("band") == "undecided" and i["decided_by"] != "rule" for i in items),
                "finished": time.strftime("%Y-%m-%d %H:%M")}
    results = aggregate.build(state, items, load(work, "lint.json"), run_info)
    Path(args.out_json).write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    excel.write(results, args.out_xlsx)
    if not args.keep_work:
        shutil.rmtree(work)
    print(("MOCK RUN — do not report these numbers. " if run_info["mock"] else "")
          + f"Wrote {args.out_json} and {args.out_xlsx}.")
    print_summary(results)


def print_summary(results):
    """Everything the final report needs, so the agent never opens the output files."""
    pooled = results["summary"]["pooled"]
    print("\nPooled results (satisfied / assessed; ⚠ = verdicts that depend on an LLM decision):")
    for name, m in pooled.items():
        if isinstance(m, dict) and "assessed" in m:
            warn = f"  ⚠ {m['low_confidence']}" if m.get("low_confidence") else ""
            pct = f"{100 * m['satisfied'] / m['assessed']:.1f}%" if m["assessed"] else "n/a"
            print(f"  {name:<52} {pct:>7}  ({m['satisfied']}/{m['assessed']}){warn}")
    run = results["run"]
    print(f"Rule decisions: {run['rule_items']}; Jev undecided items: {run['undecided_by_jev']}; "
          f"decided by the LLM: {run['llm_items']} (flagged ⚠ for optional human review).")


def cmd_render(args):
    excel.write(json.loads(Path(args.json).read_text(encoding="utf-8")), args.out_xlsx)
    print(f"Wrote {args.out_xlsx}.")


def cmd_margins(args):
    print(stability.margin_preview(json.loads(Path(args.run).read_text(encoding="utf-8")), args.values))


def cmd_stability(args):
    runs = [json.loads(Path(p).read_text(encoding="utf-8")) for p in args.runs]
    report = stability.compare(runs, [Path(p).name for p in args.runs])
    print(report)
    if args.out:
        Path(args.out).write_text(report, encoding="utf-8")
        print(f"Wrote {args.out}.")


# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)

    p = sub.add_parser("prepare")
    p.add_argument("paths", nargs="+")
    p.add_argument("--scope", required=True, choices=["per-file", "set", "suites"],
                   help="which files form one suite (Ubiquity, and Uniqueness across files): each file alone, "
                        "all together, or suites")
    p.add_argument("--suite-map", help='suites mode: {"Suite": ["rel/file.feature", "rel/dir/"]}')
    p.add_argument("--literals", choices=["exclude", "include"], default=config.LITERALS_DEFAULT,
                   help="exclude (default): quoted values, <placeholders> and numbers are masked for wording "
                        "questions and term extraction; include: keep them (sensitivity run)")
    p.add_argument("--env-home")
    p.add_argument("--work", default=".qabage-work")
    p.set_defaults(func=cmd_prepare)

    p = sub.add_parser("jev")
    p.add_argument("--work", default=".qabage-work")
    p.add_argument("--samples", type=int, default=config.JEV_SAMPLES,
                   help=f"calls per item, averaged (default {config.JEV_SAMPLES}, from config.py)")
    p.add_argument("--margin", action="append", metavar="[ATTRIBUTE=]M",
                   help=f"band margin (default {config.BAND_MARGIN_DEFAULT}; env QABAGE_BAND_MARGIN): p within "
                        "0.5 +/- M is undecided and goes to the LLM. A number sets every attribute, "
                        "Attribute=number one of them; repeat the flag for several")
    p.set_defaults(func=cmd_jev)

    p = sub.add_parser("validate")
    p.add_argument("--work", default=".qabage-work")
    p.set_defaults(func=cmd_validate)

    p = sub.add_parser("finalize")
    p.add_argument("--work", default=".qabage-work")
    p.add_argument("--out-json", default="qabage.json")
    p.add_argument("--out-xlsx", default="qabage.xlsx")
    p.add_argument("--keep-work", action="store_true")
    p.set_defaults(func=cmd_finalize)

    p = sub.add_parser("render")
    p.add_argument("json")
    p.add_argument("--out-xlsx", default="qabage.xlsx")
    p.set_defaults(func=cmd_render)

    p = sub.add_parser("margins")
    p.add_argument("run", help="qabage.json of one run")
    p.add_argument("--values", type=float, nargs="+", default=[0.05, 0.10, 0.15, 0.20],
                   help="margins to preview (default 0.05 0.10 0.15 0.20)")
    p.set_defaults(func=cmd_margins)

    p = sub.add_parser("stability")
    p.add_argument("runs", nargs="+", help="qabage.json of two or more runs of the same configuration")
    p.add_argument("--out", help="also write the report (Markdown) to this file")
    p.set_defaults(func=cmd_stability)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
