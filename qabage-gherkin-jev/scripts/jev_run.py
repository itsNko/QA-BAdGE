"""
jev_run.py — send every planned call to Jev, JEV_SAMPLES times each, in parallel, and decide
every item from its samples (decide.py).

All calls are planned in `prepare` (plan.py), including the Ubiquity term calls: nothing written
by the LLM changes which questions Jev receives.
"""
from concurrent.futures import ThreadPoolExecutor

import config
import decide
from jev_client import JevError, ask, route_config


def run_calls(calls, items, samples):
    """Execute every call `samples` times; record each answer on its item, then decide each item.
    Returns one record per call and sample."""
    route = route_config()
    items_by_id = {item["id"]: item for item in items}
    jobs = [(call, n) for n in range(samples) for call in calls]

    def run(job):
        call, n = job
        record = {"call_id": call["call_id"], "sample": n + 1, "kind": call["kind"], "questions": len(call["questions"])}
        try:
            results, meta = ask(call["state"], call["questions"], route, sample=n)
        except JevError as error:
            return {**record, "error": str(error)[:300], "_failed": list(call["questions"])}
        return {**record, "model": meta["model"], "input_tokens": meta["input_tokens"],
                "tokens_estimated": meta["tokens_estimated"], "latency_s": meta["latency_s"], "_results": results}

    with ThreadPoolExecutor(max_workers=config.CONCURRENT_CALLS) as pool:
        records = list(pool.map(run, jobs))
    for record in records:   # recorded in plan order, never in completion order
        for qid, answer in record.pop("_results", {}).items():
            decide.record_sample(items_by_id[qid], answer)
        for qid in record.pop("_failed", []):
            decide.record_failure(items_by_id[qid], record["error"])
    for item in items:
        decide.finalize(item)
    decide.prune_dependent(items)
    return records


def summarize(call_records, items, wall_seconds, samples):
    ok = [c for c in call_records if "error" not in c]
    tokens = sum(c["input_tokens"] for c in ok)
    bands = [i.get("band") for i in items if i.get("decided_by") == "jev"]
    return {
        "samples": samples, "calls": len(call_records), "failed_calls": len(call_records) - len(ok),
        "models": sorted({c["model"] for c in ok}),
        "input_tokens": tokens, "tokens_estimated": any(c["tokens_estimated"] for c in ok),
        "cost_usd": round(tokens * config.PRICE_PER_MILLION_INPUT_TOKENS / 1e6, 6),
        "wall_seconds": round(wall_seconds, 2),
        "mean_call_latency_s": round(sum(c["latency_s"] for c in ok) / len(ok), 3) if ok else None,
        "items": sum(i.get("decided_by") == "jev" for i in items),
        "violated": bands.count("violated"), "correct": bands.count("correct"), "undecided": bands.count("undecided"),
        "unanswered_items": sum(i.get("decided_by") == "unanswered" for i in items),
        "items_for_llm": sum(bool(i.get("needs_llm")) for i in items),
    }
