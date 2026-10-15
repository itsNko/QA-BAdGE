"""
terms.py — Ubiquity: the suite's terms and the candidate synonym pairs, computed in code.

Terms. A term is a noun phrase as extracted by the pinned linguistic parser (nlp.py): compound
modifiers + head noun, lemmatised ("the test servers" -> "test server"). Terms designate concepts;
proper names (Bob, XEM) designate individuals and are not terms. With literals excluded, words
inside quoted values are not terms either.

Candidate pairs. Every pair of terms of one suite is a candidate unless
  * the two terms share their head noun: then one is the other or a kind of it ("server" /
    "test server"), never two names for one concept; or
  * they occur in the same step: synonyms substitute for each other (a paradigmatic relation),
    they do not name two things side by side.
When a suite has more than TERM_PAIRS_EXHAUSTIVE_MAX candidates, each term keeps only its
TERM_NEIGHBOURS most similar terms by word-vector cosine (pinned model), as in near-synonym detection
for requirements (Dalpiaz et al., IST 2019). The LLM judges every candidate; code builds the glossary.
"""
from itertools import combinations

import numpy as np

import config
import nlp


def _units(files):
    """(text, phrases) for every written step (Background once) and every scenario title."""
    for f in files:
        for step in f["doc"]["background"]:
            yield step["text"], step.get("np", [])
        for sc in f["doc"]["scenarios"]:
            if sc["title"].strip():
                yield sc["title"], sc.get("title_np", [])
            for step in sc["steps"]:
                yield step["text"], step.get("np", [])


def suite_terms(files):
    """{"terms": {term: {head, count, examples}}, "cooccur": set of (a, b)} for one suite."""
    found, cooccur = {}, set()
    for text, phrases in _units(files):
        here = sorted({p["term"] for p in phrases if not p["proper"]})
        heads = {p["term"]: p["head"] for p in phrases if not p["proper"]}
        for term in here:
            entry = found.setdefault(term, {"head": heads[term], "count": 0, "examples": []})
            entry["count"] += 1
            if text not in entry["examples"] and len(entry["examples"]) < config.TERM_EXAMPLE_STEPS:
                entry["examples"].append(text)
        cooccur.update(combinations(here, 2))
    return {"terms": dict(sorted(found.items())), "cooccur": cooccur}


def candidate_pairs(index):
    """([(term_a, term_b)], mode) with term_a < term_b, in a fixed order."""
    terms = index["terms"]
    allowed = [(a, b) for a, b in combinations(sorted(terms), 2)
               if terms[a]["head"] != terms[b]["head"] and (a, b) not in index["cooccur"]]
    if len(allowed) <= config.TERM_PAIRS_EXHAUSTIVE_MAX:
        return allowed, "all pairs"
    vec = nlp.vectors(terms)
    norm = {t: v / (np.linalg.norm(v) or 1.0) for t, v in vec.items()}
    partners = {}
    for a, b in allowed:
        sim = float(np.dot(norm[a], norm[b]))
        partners.setdefault(a, []).append((-sim, b))
        partners.setdefault(b, []).append((-sim, a))
    keep = set()
    for term, ranked in partners.items():
        for _, other in sorted(ranked)[:config.TERM_NEIGHBOURS]:
            keep.add(tuple(sorted((term, other))))
    return sorted(keep), f"{config.TERM_NEIGHBOURS} nearest terms by word vectors"


def scenario_terms(scenario):
    """Terms a scenario uses (title and steps), for its Ubiquity verdict."""
    phrases = scenario.get("title_np", []) + [p for s in scenario["steps"] for p in s.get("np", [])]
    return {p["term"] for p in phrases if not p["proper"]}
