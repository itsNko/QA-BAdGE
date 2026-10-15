#!/usr/bin/env python3
"""
qabage.py — QABAGE quality of Gherkin scenarios (code + LLM).

  prepare    parse, lint, linguistic preprocessing, decide rules, plan every question, write the packets
  validate   check the LLM's packet answers
  finalize   apply the answers, aggregate, write qabage.json and qabage.xlsx, delete the work folder
  render     rebuild the workbook from an existing qabage.json (formatting only)
  stability  compare repeated runs (qabage.json files) of the same configuration

Parsing, preprocessing, rules and planning are the same code as qabage-gherkin-jev; the difference
is that the LLM running the skill answers every planned question.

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
import nlp  # noqa: E402
import packets  # noqa: E402
import parse  # noqa: E402
import plan  # noqa: E402
import stability  # noqa: E402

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
    rule_items, judged_items, calls = plan.plan_all(state, args.literals)
    indexes = packets.write_packets(work, state, calls, judged_items)

    save(work, "state.json", state)
    save(work, "items.json", rule_items + judged_items)
    save(work, "lint.json", lint_by_fid)

    scenarios = sum(len(f["doc"]["scenarios"]) for f in state["files"])
    sizes = {pid: (work / packets.PACKET_DIR / f"{pid}.md").stat().st_size for pid in indexes}
    print(f"Prepared {len(files)} file(s), {scenarios} scenario(s), {len(state['suite_keys'])} suite(s) "
          f"({args.scope}), literals {args.literals}, {state['nlp']['model']} {state['nlp']['model_version']} "
          f"[{round(time.monotonic() - started, 1)}s].")
    print(f"Rule decisions: {len(rule_items)}. Questions for you: {len(judged_items)} in {len(indexes)} packet(s) "
          f"({sum(sizes.values()) // 1024 + 1} kB in total).")
    print("Next: answer each packet yourself, in order (one read, one write each), then `validate` and `finalize`.")
    for pid, index in indexes.items():
        print(f"  {packets.PACKET_DIR}/{pid}.md ({len(index)} items, {sizes[pid] // 1024 + 1} kB)  ->  {packets.answer_path(pid)}")


def check_answers(work):
    if not (Path(work) / packets.INDEX).exists():
        return ["`prepare` has not been run"]
    items = {item["id"]: item for item in load(work, "items.json")}
    return packets.validate(work, items)


def cmd_validate(args):
    problems = check_answers(args.work)
    print("OK" if not problems else "REDO:\n  " + "\n  ".join(problems))
    sys.exit(1 if problems else 0)


def cmd_finalize(args):
    work = Path(args.work)
    problems = check_answers(work)
    if problems:
        raise SystemExit("Not ready to finalize:\n  " + "\n  ".join(problems))
    state, items = load(work, "state.json"), load(work, "items.json")
    packets.apply(work, {item["id"]: item for item in items})
    run_info = {"scope": state["scope"], "literals": state["literals"], "nlp": state["nlp"],
                "reasons": config.REASONS, "packets": len(packets.load_indexes(work)),
                "rule_items": sum(i["decided_by"] == "rule" for i in items),
                "llm_items": sum(i["decided_by"] == "llm" for i in items),
                "finished": time.strftime("%Y-%m-%d %H:%M")}
    results = aggregate.build(state, items, load(work, "lint.json"), run_info)
    Path(args.out_json).write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    excel.write(results, args.out_xlsx)
    if not args.keep_work:
        shutil.rmtree(work)
    print(f"Wrote {args.out_json} and {args.out_xlsx}.")
    print_summary(results)


def print_summary(results):
    """Everything the final report needs, so the agent never opens the output files."""
    pooled = results["summary"]["pooled"]
    print("\nPooled results (satisfied / assessed):")
    for name, m in pooled.items():
        if isinstance(m, dict) and "assessed" in m:
            pct = f"{100 * m['satisfied'] / m['assessed']:.1f}%" if m["assessed"] else "n/a"
            print(f"  {name:<52} {pct:>7}  ({m['satisfied']}/{m['assessed']})")
    run = results["run"]
    print(f"Rule decisions: {run['rule_items']}; LLM decisions: {run['llm_items']} in {run['packets']} packet(s).")


def cmd_render(args):
    excel.write(json.loads(Path(args.json).read_text(encoding="utf-8")), args.out_xlsx)
    print(f"Wrote {args.out_xlsx}.")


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

    p = sub.add_parser("stability")
    p.add_argument("runs", nargs="+", help="qabage.json of two or more runs of the same configuration")
    p.add_argument("--out", help="also write the report (Markdown) to this file")
    p.set_defaults(func=cmd_stability)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
