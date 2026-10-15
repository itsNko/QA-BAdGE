"""
config.py — every threshold, limit and tunable of the skill, in one place.

Nothing else in the code holds a number you might want to change. Command-line flags
(`jev --samples`, `prepare --literals`) only override this file for one run.

How Jev's answers become decisions (references/method.md, section 3)
  * Every Jev call is sent JEV_SAMPLES times. An item's probability p is the mean of its
    samples (for a Choice question, the mean probability vector).
  * Three-way band, one margin m per attribute (BAND_MARGIN):
        violated   p >= 0.5 + m
        correct    p <= 0.5 - m
        undecided  otherwise, or when the samples fall on both sides of 0.5
  * Confident answers (violated / correct) are final. Undecided items and failed calls are
    decided by the LLM (the agent running the skill), with a reason, and flagged ⚠ for
    optional human review. Nothing is left undecided: the run is fully automated.
  * The Integrity role sub-measure is diagnostic: it is never sent to the LLM.

Set the margin from run-to-run jitter (`qabage.py stability`), never from labelled data. Three ways
to change it without editing this file: the environment variable QABAGE_BAND_MARGIN, `jev --margin 0.10`
(all attributes) or `jev --margin Clarity=0.10` (one attribute). `qabage.py margins qabage.json`
previews how many items each margin would send to the LLM.
"""

# --- Sampling and the three-way band -----------------------------------------
import os

JEV_SAMPLES = 3                # calls per item; `jev --samples N` overrides


def _margin_from_environment():
    """QABAGE_BAND_MARGIN changes the margin of every attribute without editing this file."""
    raw = os.environ.get("QABAGE_BAND_MARGIN", "0.15")
    try:
        value = float(raw)
    except ValueError:
        raise SystemExit(f"QABAGE_BAND_MARGIN={raw!r} is not a number.")
    if not 0 <= value < 0.5:
        raise SystemExit(f"QABAGE_BAND_MARGIN={value} must be at least 0 and below 0.5.")
    return value


BAND_MARGIN_DEFAULT = _margin_from_environment()   # 0.15; see qabage.py margins for the trade-off
BAND_MARGIN = {a: BAND_MARGIN_DEFAULT for a in    # p in (0.5 - m, 0.5 + m) is undecided
               ("Integrity", "Essentiality", "Singularity", "Uniqueness",
                "Completeness", "Clarity", "Focus", "Ubiquity")}
CHOICE_MIN_CONFIDENCE = 0.60   # role (diagnostic only): below this, or top two options closer
CHOICE_MIN_MARGIN = 0.15       # than this, the role answer is marked ⚠ (never sent to the LLM)

# --- Jev calls -------------------------------------------------------------------
MAX_TOKENS_PER_CALL = 24000    # state + all questions (estimated); OpenRouter accepts 32,000 per request
CONCURRENT_CALLS = 8           # Jev rate limit: 1,200 requests/minute
PRICE_PER_MILLION_INPUT_TOKENS = 0.042   # published price; output is free
# Retries and timeout are read by jev_client.py from JEV_MAX_RETRIES (5) and JEV_TIMEOUT_SECONDS (30).

# --- Literal values ----------------------------------------------------------------
LITERALS_DEFAULT = "exclude"   # `prepare --literals include` keeps them everywhere (sensitivity run)

# --- Linguistic preprocessing (pinned in scripts/env/requirements.txt) --------------
SPACY_MODEL = "en_core_web_md"

# --- How much is judged --------------------------------------------------------------
MAX_PAIRS_PER_FEATURE = 1500   # above this, only the most lexically similar scenario pairs are judged
MAX_CROSS_FILE_PAIRS_PER_SUITE = 1500   # same cap for Uniqueness across files of one suite

# --- Ubiquity --------------------------------------------------------------------------
TERM_PAIRS_EXHAUSTIVE_MAX = 300   # up to this many candidate pairs per suite, all are judged
TERM_NEIGHBOURS = 5               # above it, each term keeps its k nearest terms (word vectors)
TERM_PAIRS_PER_CALL = 12          # term-pair questions batched in one Jev call
TERM_EXAMPLE_STEPS = 4            # example steps per term shown to Jev
