"""
config.py — every limit and tunable of the skill, in one place.

Nothing else in the code holds a number you might want to change. `prepare --literals` only
overrides LITERALS_DEFAULT for one run.

How the judge's answers become decisions (references/method.md, section 3)
  * The LLM (the agent running the skill) answers every question that code cannot decide, from
    one packet per feature file plus one packet per suite (Uniqueness across files, Ubiquity).
  * Its labels are final. There are no probabilities, so there is no band and no ⚠.
  * A label that marks a defect (or counts toward one) needs a specific one-sentence reason; with
    REASONS = "all", every label does. The diagnostic role question never needs one.
"""

# --- Reasons -----------------------------------------------------------------------
REASONS = "defects"            # "defects": reason for every defect label; "all": for every label
MIN_REASON_WORDS = 5           # a reason shorter than this cannot say what in the text decides the label
MAX_SAME_REASON = 3            # the same sentence for more items than this, in one run, is a stock phrase

# --- Literal values ----------------------------------------------------------------
LITERALS_DEFAULT = "exclude"   # `prepare --literals include` keeps them everywhere (sensitivity run)

# --- Linguistic preprocessing (pinned in scripts/env/requirements.txt) --------------
SPACY_MODEL = "en_core_web_md"

# --- How much is judged --------------------------------------------------------------
MAX_TOKENS_PER_CALL = 24000    # one question state and its questions (estimated); larger batches are split
MAX_PAIRS_PER_FEATURE = 1500   # above this, only the most lexically similar scenario pairs are judged
MAX_CROSS_FILE_PAIRS_PER_SUITE = 1500   # same cap for Uniqueness across files of one suite

# --- Ubiquity --------------------------------------------------------------------------
TERM_PAIRS_EXHAUSTIVE_MAX = 300   # up to this many candidate pairs per suite, all are judged
TERM_NEIGHBOURS = 5               # above it, each term keeps its k nearest terms (word vectors)
TERM_PAIRS_PER_CALL = 12          # term-pair questions sharing one state (steps per term)
TERM_EXAMPLE_STEPS = 4            # example steps per term shown with each term pair
