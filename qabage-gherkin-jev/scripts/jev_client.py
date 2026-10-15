#!/usr/bin/env python3
"""
jev_client.py — a small, dependency-light HTTP client for TypeSafe's Jev
("System One") API, plus a `selftest` CLI to check the connection and the
exact response shape before trusting it inside a real analysis run.

Jev is a brand-new (September 2026) API. This client is written from
TypeSafe's and OpenRouter's public documentation as of the time this skill
was built — it has NOT been verified against a live response by whoever
wrote it. Run `selftest` first. If the raw JSON it prints doesn't match
what `_extract_answer()` below expects, that function is the one place to
fix — nothing else in this skill needs to change.

Copied from the gherkin-quality-metrics-jev skill. Changes: the typesafe route is
pinned to jev-1.13.0 (thresholds are tuned per version); `ask` also returns token
usage, latency and the model id that answered; a `mock` route exists for dry runs.

Routes (pick with JEV_ROUTE, default "openrouter"):
  openrouter  No waitlist. Needs OPENROUTER_API_KEY. Model default: typesafe/jev-1.13.
  typesafe    TypeSafe's own API. Early-access / waitlisted. Needs TYPESAFE_API_KEY.
              Model default: jev-1.13.0 (pinned).
  mock        No network. Deterministic fake answers, ONLY to dry-run the pipeline.
              Every output of a mock run is stamped "MOCK RUN" and must not be reported.

Env overrides:
  JEV_ROUTE            "openrouter" (default), "typesafe" or "mock"
  JEV_MODEL            override the model string for either route
  OPENROUTER_API_KEY   required for the openrouter route
  TYPESAFE_API_KEY     required for the typesafe route
  JEV_MAX_RETRIES       default 5
  JEV_TIMEOUT_SECONDS   default 30
"""
import argparse
import json
import os
import ssl
import sys
import time
import urllib.error
import urllib.request

OPENROUTER_URL = "https://openrouter.ai/api/v1/systemone"
TYPESAFE_URL = "https://api.typesafe.ai/v1/systemone"


def _ssl_context():
    """Verify TLS against certifi's bundle when it's installed, rather than the
    interpreter's own (on some macOS Python installs, notably python.org's, the
    interpreter has no usable CA bundle by default, and urllib.request then fails
    every HTTPS call with CERTIFICATE_VERIFY_FAILED, which looks like a bare
    connection error). Falls back to the interpreter's default context otherwise."""
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


class JevError(RuntimeError):
    """Raised with the raw response body attached, so a schema mismatch is debuggable
    from the exception message alone rather than needing a debugger session."""


def route_config():
    route = os.environ.get("JEV_ROUTE", "openrouter").strip().lower()
    if route == "openrouter":
        key = os.environ.get("OPENROUTER_API_KEY")
        if not key:
            raise JevError("JEV_ROUTE=openrouter but OPENROUTER_API_KEY is not set. "
                            "export OPENROUTER_API_KEY=sk-or-... (see README.md).")
        return {"url": OPENROUTER_URL, "key": key, "model": os.environ.get("JEV_MODEL", "typesafe/jev-1.13")}
    if route == "typesafe":
        key = os.environ.get("TYPESAFE_API_KEY")
        if not key:
            raise JevError("JEV_ROUTE=typesafe but TYPESAFE_API_KEY is not set.")
        return {"url": TYPESAFE_URL, "key": key, "model": os.environ.get("JEV_MODEL", "jev-1.13.0")}
    if route == "mock":
        return {"url": None, "key": None, "model": "mock", "mock": True}
    raise JevError(f"Unknown JEV_ROUTE={route!r}; use 'openrouter', 'typesafe' or 'mock'.")


# ---------------------------------------------------------------------------
# Question builders — thin dicts matching the documented wire format
# {"type": "noul"|"choice"|"score", "instructions": "...", "criteria": ...}
# ---------------------------------------------------------------------------
def Noul(instructions, criteria=None):
    q = {"type": "noul", "instructions": instructions}
    if criteria:
        q["criteria"] = criteria  # optional {"true": "...", "false": "..."} description pair
    return q


def Choice(instructions, criteria):
    """criteria: dict of option_id -> description. Jev accepts up to 255 options —
    callers of this module are responsible for shortlisting before that limit."""
    if len(criteria) > 255:
        raise JevError(f"Choice has {len(criteria)} options; Jev's documented limit is 255. Shortlist first.")
    return {"type": "choice", "instructions": instructions, "criteria": criteria}


def Score(instructions, criteria):
    return {"type": "score", "instructions": instructions, "criteria": list(criteria)}


# ---------------------------------------------------------------------------
def _post(url, headers, payload, timeout, max_retries):
    body = json.dumps(payload).encode("utf-8")
    last_err = None
    for attempt in range(max_retries):
        req = urllib.request.Request(url, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=_ssl_context()) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", errors="replace")
            if e.code == 429:
                wait = float(e.headers.get("retry-after", 2 ** attempt))
                time.sleep(min(wait, 30))
                last_err = JevError(f"HTTP 429 (rate limited): {raw[:500]}")
                continue
            if 500 <= e.code < 600:
                time.sleep(min(2 ** attempt, 30))
                last_err = JevError(f"HTTP {e.code}: {raw[:500]}")
                continue
            raise JevError(f"HTTP {e.code} calling {url}: {raw[:1000]}") from e
        except (urllib.error.URLError, TimeoutError) as e:
            time.sleep(min(2 ** attempt, 30))
            last_err = JevError(f"Network error calling {url}: {e}")
            continue
    raise last_err or JevError("Exhausted retries with no captured error (unexpected).")


def _extract_answer(qid, qtype, raw_answers):
    """Pull one question's typed result out of the response's answers dict.
    Deliberately permissive about exact key names (a few plausible variants are
    tried) since this is written against docs, not a verified live response —
    see the module docstring. If nothing matches, the raw blob is included in
    the error so the mismatch is fixable without re-deriving it from scratch."""
    a = raw_answers.get(qid)
    if a is None:
        raise JevError(f"No answer for question id {qid!r} in response answers: {json.dumps(raw_answers)[:2000]}")
    if not isinstance(a, dict):
        raise JevError(f"Answer for {qid!r} is not an object: {a!r}")
    out = {"raw": a}
    if qtype == "noul":
        v = a.get("noul", a.get("value"))
        if v is None:
            raise JevError(f"{qid!r}: no 'noul' field in {a!r}")
        out["noul"] = float(v)
    elif qtype == "choice":
        v = a.get("choice", a.get("value"))
        if v is None:
            raise JevError(f"{qid!r}: no 'choice' field in {a!r}")
        out["choice"] = str(v)
        out["confidence"] = a.get("confidence")
        out["probabilities"] = a.get("probabilities")
    elif qtype == "score":
        v = a.get("score", a.get("value"))
        if v is None:
            raise JevError(f"{qid!r}: no 'score' field in {a!r}")
        out["score"] = float(v)
        out["confidence"] = a.get("confidence")
    else:
        raise JevError(f"Unknown question type {qtype!r}")
    return out


def ask(state, questions, route=None, sample=0):
    """questions: {qid: Noul(...)|Choice(...)|Score(...)}. One HTTP call for the whole batch
    (speculative fan-out). Returns (results {qid: typed result}, meta {model, input_tokens,
    latency_s, raw}). `sample` numbers repeated calls of the same request; the real API ignores
    it (every request is independent), the mock route uses it to imitate sample-to-sample jitter."""
    cfg = route or route_config()
    if cfg.get("mock"):
        return _mock_answers(state, questions, sample)
    timeout = float(os.environ.get("JEV_TIMEOUT_SECONDS", "30"))
    max_retries = int(os.environ.get("JEV_MAX_RETRIES", "5"))
    payload = {"model": cfg["model"], "state": state, "questions": questions}
    headers = {"Authorization": f"Bearer {cfg['key']}", "Content-Type": "application/json"}
    started = time.monotonic()
    data = _post(cfg["url"], headers, payload, timeout, max_retries)
    latency = time.monotonic() - started
    answers = data.get("answers", data if isinstance(data, dict) else {})
    results = {qid: _extract_answer(qid, q["type"], answers) for qid, q in questions.items()}
    usage = data.get("usage") or {}
    tokens = usage.get("input_tokens") or usage.get("prompt_tokens") or estimate_tokens(payload)
    meta = {"model": data.get("model", cfg["model"]), "input_tokens": int(tokens),
            "tokens_estimated": not (usage.get("input_tokens") or usage.get("prompt_tokens")),
            "latency_s": round(latency, 3), "raw": data}
    return results, meta


def estimate_tokens(payload):
    """Rough count (4 characters per token), used only when the response reports no usage."""
    return len(json.dumps(payload)) // 4


def _mock_answers(state, questions, sample=0):
    """Deterministic pseudo-answers for dry runs, with a small per-sample jitter (+/- 0.05) so the
    sampling and band logic is exercised. NOT a model: never report these."""
    import hashlib
    results = {}
    for qid, q in questions.items():
        h = int(hashlib.sha256((qid + json.dumps(state, sort_keys=True)).encode()).hexdigest(), 16)
        jitter = (int(hashlib.sha256(f"{qid}#{sample}".encode()).hexdigest(), 16) % 101 - 50) / 1000
        p = min(1.0, max(0.0, (h % 1000) / 1000 + jitter))
        if q["type"] == "noul":
            results[qid] = {"noul": p, "raw": {}}
        elif q["type"] == "choice":
            options = list(q["criteria"])
            weights = [((h >> (8 * i)) % 97) + 1 + (sample * (i + 1)) % 3 for i in range(len(options))]
            total = sum(weights)
            probs = {o: w / total for o, w in zip(options, weights)}
            best = max(probs, key=probs.get)
            results[qid] = {"choice": best, "probabilities": probs, "confidence": probs[best], "raw": {}}
        else:
            results[qid] = {"score": p, "confidence": 0.5, "raw": {}}
    meta = {"model": "mock", "input_tokens": estimate_tokens({"state": state, "questions": questions}),
            "tokens_estimated": True, "latency_s": 0.0, "raw": {}}
    return results, meta


# ---------------------------------------------------------------------------
def selftest():
    """Sends one trivial request and prints the raw response verbatim, so you can eyeball it
    against what _extract_answer() above expects before pointing this at a real analysis.
    Run this after setting your API key and before the first real `judge_jev.py` run."""
    try:
        cfg = route_config()
    except JevError as e:
        print(f"CONFIG ERROR: {e}")
        return 1
    print(f"Route: {os.environ.get('JEV_ROUTE', 'openrouter')}  Model: {cfg['model']}  URL: {cfg['url']}")
    if cfg.get("mock"):
        print("Mock route: answers are pseudo-random, so this selftest cannot pass. Use a real route.")
        return 1
    questions = {
        "is_greeting": Noul(instructions="This message is a greeting."),
        "topic": Choice(instructions="What is this message mainly about?",
                        criteria={"greeting": "A hello or introduction", "weather": "The weather",
                                  "other": "Something else"}),
    }
    try:
        results, meta = ask("Hello there! Lovely weather we're having.", questions, cfg)
        raw = meta["raw"]
    except JevError as e:
        print(f"CALL FAILED: {e}")
        return 1
    print("\nRaw response (compare its shape to _extract_answer() in this file):")
    print(json.dumps(raw, indent=2)[:4000])
    print(f"\nModel that answered: {meta['model']}  input tokens: {meta['input_tokens']}  latency: {meta['latency_s']}s")
    print("\nParsed:")
    for qid, r in results.items():
        print(f"  {qid}: {r}")
    ok = results["is_greeting"]["noul"] > 0.5 and results["topic"]["choice"] == "greeting"
    print("\n" + ("LOOKS SANE — both answers match the obvious expectation." if ok else
                  "UNEXPECTED — the parsed answers don't match the obvious expectation for this "
                  "trivial prompt. Don't trust this route yet; inspect the raw response above."))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("selftest", help="send one trivial request and print the raw + parsed response")
    args = ap.parse_args()
    if args.cmd == "selftest":
        sys.exit(selftest())


if __name__ == "__main__":
    main()
