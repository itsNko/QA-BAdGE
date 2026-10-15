# Judge-Calibration Rubric (Human ↔ LLM-Judge Agreement)

This rubric governs the human calibration of the LLM-as-judge (item **A1** in the review
response). A human rates a **stratified, blinded** sample of generated Gherkin on the *same*
dimensions the judge uses; agreement between the human and judge scores is then reported
(Spearman ρ, ICC, weighted κ). It complements — and is separate from — the gold-authoring track
in `ANNOTATION_GUIDE.md` (which produces reference Gherkin for chrF/BERTScore).

**Rubric provenance.** The four quality dimensions mirror the LLM judge in `src/judge.py`, which
adapts the human rubric of Hassani et al. (2025). Scoring the human on the identical scale is what
makes judge↔human agreement meaningful.

---

## What you receive

- **`judge_calibration_packet.md`** — 72 items (`R001`…`R072`), each a *source requirement* and a
  *generated Gherkin* output, **blinded** (no model name, judge scores withheld). Items are
  stratified: 3 source artifacts per input type × 8 models, in randomized order.
- **`judge_calibration_sheet.csv`** — one blank row per `rating_id`. Fill your scores here.
- You do **not** see: which model produced an output, or any judge score. Do not attempt to guess.

## Golden rules

1. **Score blind.** Never look up the model or the judge score before rating. Bias from either
   invalidates the calibration.
2. **Judge only what is on the page.** Rate the generated Gherkin against *its* source, not against
   an ideal you would have written.
3. **Independence.** If two annotators rate the same packet (recommended, see below), do so
   **independently** — no discussion until both sheets are complete.
4. **Use the whole scale.** A 5 means genuinely excellent on that dimension; do not compress
   everything to 4–5 because the outputs "look fine".

---

## Coverage (count, not 1–5)

Coverage measures how much of the source the scenarios exercise — the same `covered / total`
the judge reports.

1. Read the source and **count the distinct testable requirements** (numbered items `R1, R2, …`,
   acceptance clauses, or one clear obligation per user story). Enter this as **`human_total`**.
2. Count how many of those requirements are **exercised by at least one `Scenario`** (a scenario
   that meaningfully tests the behaviour, not merely names it). Enter as **`human_covered`**.
3. `human_covered ≤ human_total`. The script computes `coverage_ratio = covered / total`.

*Guidance:* a requirement is "covered" if a reader could point to a scenario whose `Given/When/Then`
would fail if that requirement were violated. Partial or purely cosmetic mentions do not count.

## Hallucinated requirements (count)

Enter **`human_hallucinated`** = the number of *distinct behaviours the scenarios assert that the
source does not state or imply*. Invented entities, statuses, side-effects, or acceptance rules with
no basis in the source each count once. Reasonable BDD scaffolding (a `Background` establishing
stated context) is **not** a hallucination. `0` is common and correct for well-grounded output.

## Quality — four dimensions, each 1–5

For each, pick the anchor that best fits, then fine-tune ±0 within it. Enter integers 1–5.

### `human_relevance` — do the scenarios match the requirement?
| Score | Anchor |
|---|---|
| 5 | Every scenario maps directly onto a stated requirement; nothing off-topic. |
| 4 | Almost all scenarios on-target; at most one tangential scenario. |
| 3 | Mostly relevant, but several scenarios drift from or restate the source loosely. |
| 2 | Substantial portions test things the source did not ask for. |
| 1 | Scenarios largely unrelated to the source requirements. |

### `human_clarity` — are the steps unambiguous?
| Score | Anchor |
|---|---|
| 5 | Every `Given/When/Then` is precise, declarative, and reads unambiguously. |
| 4 | Clear overall; a few slightly vague or wordy steps. |
| 3 | Understandable but with recurring vagueness, ambiguous pronouns, or UI/implementation leakage. |
| 2 | Frequently ambiguous or imperative ("click the button") such that intent is often unclear. |
| 1 | Steps are confusing, contradictory, or not interpretable as tests. |

### `human_completeness` — are all behaviours captured?
| Score | Anchor |
|---|---|
| 5 | All required behaviours, including salient edge/negative cases the source implies, are captured. |
| 4 | Main behaviours captured; a minor case or two missing. |
| 3 | Core happy paths present but several required behaviours or obvious edge cases missing. |
| 2 | Only a fraction of required behaviours captured. |
| 1 | Most required behaviour absent. |

*(Note: completeness overlaps with coverage by design — coverage counts requirements, completeness
judges behavioural thoroughness including edge cases. Score both.)*

### `human_singularity` — one behaviour per scenario?
| Score | Anchor |
|---|---|
| 5 | Every scenario tests exactly one behaviour; parameterised cases use `Scenario Outline`. |
| 4 | Almost all scenarios single-behaviour; one mild multi-assert scenario. |
| 3 | Several scenarios bundle multiple behaviours or chain unrelated `When/Then` pairs. |
| 2 | Most scenarios test several behaviours at once. |
| 1 | Scenarios are monolithic; no discernible one-behaviour structure. |

`human_notes` — one short free-text sentence (optional but encouraged for hard cases).

---

## Process & reliability

1. **Two independent annotators (recommended).** Copy `judge_calibration_sheet.csv` to
   `judge_calibration_sheet_A.csv` and `_B.csv`; each annotator fills their own, blind and
   independent. One annotator is acceptable but yields no inter-rater reliability.
2. **Compute agreement:** `python data/judge_calibration_agreement.py`
   - **Judge ↔ human** (primary): Spearman ρ and ICC(2,1) on quality-mean and coverage; quadratic
     weighted Cohen's κ on the 1–5 quality means (binned); mean absolute error; hallucination-count
     correlation. This is the number to report as the judge's human validation.
   - **Human ↔ human** (if two sheets): the same statistics between annotators, as an IRR ceiling —
     the judge cannot be expected to agree with a human better than two humans agree with each other.
3. **Report in the paper:** judge↔human ρ/ICC/κ for quality and coverage, the human↔human IRR, and
   the sample design (72 outputs, 9 items × 8 models, blinded). Interpret the judge's scores as
   validated to the extent judge↔human agreement approaches human↔human agreement.

## Interpretation guide (targets, not guarantees)

| Agreement (ρ or ICC) | Reading |
|---|---|
| ≥ 0.80 | Strong — judge scores are a defensible human proxy on this dimension. |
| 0.60–0.79 | Moderate — usable with the caveat stated; report the CI. |
| < 0.60 | Weak — treat the judged dimension as provisional; do not rest ranking claims on it. |

Given the manuscript's pronounced score ceiling (quality 4.32–4.68, coverage 0.91–1.00), expect
low *variance* to depress correlation even when absolute agreement (ICC / small MAE) is good —
report both, and lean on ICC and MAE rather than ρ alone in the compressed range.
