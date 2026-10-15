"""
decide.py — turn Jev's samples for an item into a decision, and decide whether the LLM sees it.

Every Jev call is sent config.JEV_SAMPLES times; each sample's answer is recorded on the item
(record_sample), then finalize() decides:

  p          mean probability of the defect over the samples (Choice: summed defect options
             of the mean probability vector)
  p_samples  the per-sample probabilities; spread = max - min
  band       violated  p >= 0.5 + m
             correct   p <= 0.5 - m
             undecided otherwise, or when the samples fall on both sides of 0.5
             (m = config.BAND_MARGIN[attribute])
  label, flagged   the answer and whether it is a defect. For an undecided item these are Jev's
             leaning, replaced by the LLM's decision in finalize (packets.apply_review).
  needs_llm  True for undecided items and failed calls, except diagnostic questions (role).
"""
import statistics

import config
import questions as Q

KEYWORD_ROLE = {"Given": "context", "When": "event", "Then": "outcome"}


def record_sample(item, answer):
    item.setdefault("_samples", []).append(answer)


def record_failure(item, error):
    item.setdefault("_errors", []).append(str(error)[:300])


def band_of(ps, margin):
    p = statistics.fmean(ps)
    if min(ps) < 0.5 <= max(ps) or abs(p - 0.5) < margin:
        return "undecided"
    return "violated" if p >= 0.5 else "correct"


def _common(item, ps):
    p = statistics.fmean(ps)
    band = band_of(ps, config.BAND_MARGIN[item["attribute"]])
    item.update(p=round(p, 4), p_samples=[round(x, 4) for x in ps], spread=round(max(ps) - min(ps), 4),
                band=band, confidence=round(max(p, 1 - p), 4), low_confidence=band == "undecided")
    return p, band


def decide_noul(item, samples):
    p, band = _common(item, [s["noul"] for s in samples])
    flagged = band == "violated" if band != "undecided" else p >= 0.5   # undecided: Jev's leaning
    yes_label, no_label = Q.LABELS[item["question"]]
    item.update(label=yes_label if flagged else no_label, flagged=flagged)


def _probabilities(answer):
    return answer.get("probabilities") or {answer["choice"]: 1.0}


def _mean_vector(samples):
    vectors = [_probabilities(s) for s in samples]
    options = sorted({o for v in vectors for o in v})
    return {o: statistics.fmean(v.get(o, 0.0) for v in vectors) for o in options}


def decide_choice(item, samples):
    """Duplicate / establishes: gate on P(defect) = sum of the defect options."""
    defects = Q.CHOICE_VIOLATIONS[item["question"]]
    ps = [sum(_probabilities(s).get(o, 0.0) for o in defects) for s in samples]
    p, band = _common(item, ps)
    mean = _mean_vector(samples)
    flagged = band == "violated" if band != "undecided" else p >= 0.5
    side = [o for o in mean if (o in defects) == flagged] or list(defects if flagged else mean)
    item.update(probabilities={o: round(v, 4) for o, v in mean.items()},
                label=max(side, key=lambda o: mean.get(o, 0.0)), flagged=flagged)


def decide_role(item, samples):
    """Integrity role (diagnostic): mean probability vector; a role that contradicts the keyword's
    stage is a mismatch. Unsure answers are marked ⚠ and never sent to the LLM."""
    mean = _mean_vector(samples)
    label = max(sorted(mean), key=mean.get)
    ranked = sorted(mean.values(), reverse=True)
    unsure = ranked[0] < config.CHOICE_MIN_CONFIDENCE or (len(ranked) > 1 and ranked[0] - ranked[1] < config.CHOICE_MIN_MARGIN)
    expected = KEYWORD_ROLE[item["keyword_stage"]]
    item.update(label=label, probabilities={o: round(v, 4) for o, v in mean.items()},
                confidence=round(ranked[0], 4), flagged=label != expected, expected_role=expected,
                low_confidence=unsure, band="undecided" if unsure else ("violated" if label != expected else "correct"))


def finalize(item):
    """Decide an item from its recorded samples (called once all samples have returned)."""
    samples, errors = item.pop("_samples", []), item.pop("_errors", [])
    item.update(samples_ok=len(samples), samples_failed=len(errors))
    if not samples:
        mark_unanswered(item, errors[0] if errors else "no answer")
        return
    if item["question"] == "role":
        decide_role(item, samples)
    elif item["question"] in Q.CHOICE_VIOLATIONS:
        decide_choice(item, samples)
    else:
        decide_noul(item, samples)
    item["decided_by"] = "jev"
    item["needs_llm"] = item["band"] == "undecided" and item["question"] not in Q.DIAGNOSTIC


def mark_unanswered(item, error):
    """Every sample failed: nothing is guessed. A verdict-feeding item goes to the LLM; a diagnostic
    one stays unanswered."""
    diagnostic = item["question"] in Q.DIAGNOSTIC
    item.update(decided_by="unanswered", label=None, flagged=None if not diagnostic else False,
                confidence=None, low_confidence=True, band="undecided", needs_llm=not diagnostic,
                error=str(error)[:300])


def prune_dependent(items):
    """An 'establishes' item only matters when its step's starting state is unstated. If Jev is
    confident it is not, the provider question is moot and is not sent to the LLM."""
    by_id = {i["id"]: i for i in items}
    for item in items:
        if item["question"] != "establishes":
            continue
        parent = by_id.get(f"{item['fid']}:{item['sid']}:{item['step']}:unstated_starting_state")
        if parent and parent.get("band") == "correct" and item.get("needs_llm"):
            item.update(needs_llm=False, moot=True)
