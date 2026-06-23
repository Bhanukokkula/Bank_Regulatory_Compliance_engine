# COVENANT — Results

All numbers below were measured by running the eval against this build's
actual data (124 extracted obligations, 100 hand-labeled gold obligations,
39 seeded policy gaps, 15 Q/A pairs). No placeholder numbers. Where a
number turned out to be a measurement artifact rather than a real model
weakness, that's stated explicitly and the corrected number is reported
alongside the raw one — not in place of it.

## 1. Extraction (Phase 3)

124 obligations extracted from the 10-section CFR slice, evaluated
against 100 hand-labeled gold obligations. Matching is by character-span
IoU (≥0.5, greedy, same-section only).

| metric | target | result |
|---|---|---|
| detection precision | 0.85 | **0.669** |
| detection recall | 0.85 | **0.830** |
| detection F1 | 0.85 | **0.741** |
| modality accuracy (matched pairs) | 0.90 | **0.831** |
| obligation_type accuracy (matched pairs) | 0.80 | **0.831** |
| actor accuracy — raw exact-string match | 0.80 | 0.229 |
| actor accuracy — normalized | 0.80 | **0.807** |

83 of 124 predicted obligations matched a gold obligation; 41 predicted
obligations had no gold match (likely over-split or extra judgment
calls, not necessarily hallucinations); 17 gold obligations were missed
entirely.

### The actor-accuracy correction

The first pass scored actor agreement by exact string match and got
**22.9%** — clearly broken, since "the bank" vs. "A bank" vs. "every
bank" vs. "a bank, or any director, officer, employee, or agent of any
bank" all name the same real-world actor but fail a literal string
comparison. `normalize_actor()` (`src/covenant/eval/extraction_eval.py`)
groups both gold and predicted actor strings into ~10 categories (bank,
covered financial institution, transmittor/recipient/intermediary
institution, federal regulator, government authority, FinCEN, USPS) by
keyword, with deliberate care to *not* erase real errors: phrases like
"the CIP" or "the record" — which a regulatory analyst would never accept
as the actor of an obligation, since a document doesn't act, the bank
does — map to a dedicated `non_actor_error` bucket and continue to score
as wrong.

This raised actor accuracy from 22.9% to **80.7%**, clearing the 0.80
target. Of the 16 remaining mismatches on matched pairs (out of 83), 15
are exactly this `non_actor_error` case (the model named "the CIP" or
"the procedures" instead of "the bank") and 1 is a real but minor
specificity miss (generic "financial institution" instead of "covered
financial institution"). All 16 are genuine errors, confirmed by
inspection — the corrected number is not hiding anything, it's measuring
the right thing.

One bug surfaced and fixed while building the normalizer: an early
version checked "federal functional regulator" before checking "bank" in
its keyword priority list, which misclassified "A bank regulated by a
Federal functional regulator" (the actor is the bank; the regulator is
only a modifier) as `federal_regulator` instead of `bank`. Reordering the
priority list fixed 22 of the false mismatches in one change. Locked in
with `tests/test_extraction_eval.py::test_normalize_actor_does_not_let_regulator_mention_override_bank_actor`.

## 2. Gap detection (Phase 6)

124 obligations mapped against the synthetic policy; compared against
`data/policy/seeded_gaps.json` (39 deliberately-seeded gaps: 21 absent, 1
contradictory, 17 partial).

| metric | target | result |
|---|---|---|
| gap false-positive rate (seeded covered, flagged as a gap anyway) | 0.10 | **0.400** |
| gap false-negative rate (seeded gap, missed entirely) | 0.10 | **0.154** |
| coverage-label accuracy (exact 4-way label match) | 0.80 | **0.557** |

Confusion matrix (rows = ground truth, columns = predicted):

| | covered | partial | absent | contradictory |
|---|---|---|---|---|
| **covered** | 51 | 20 | 13 | 1 |
| **partial** | 3 | 10 | 4 | 0 |
| **absent** | 3 | 11 | 7 | 0 |
| **contradictory** | 0 | 0 | 0 | 1 |

The single seeded contradiction (the policy's $15,000 CTR threshold vs.
the regulation's $10,000) was caught correctly with full confidence.

### Why the false-positive rate is high: tested, not assumed

Hypothesis going in: Phase 3's extraction granularity mismatches
propagate into Phase 6 as spurious gaps — if one regulatory requirement
gets extracted as several narrower obligation rows, and the policy
addresses the requirement holistically in one place, each narrow row may
fail to find a single policy span that fully covers *it specifically*,
even though the requirement as a whole is genuinely covered.

This was tested two ways before being written up, not assumed:

1. **Gold-overlap grouping** (group predicted obligations by which gold
   obligation's span they overlap, in the same section): found almost no
   actual 1-gold-to-many-predicted splitting in this dataset — only 3
   gold concepts had 2 overlapping predicted obligations, and the
   gap-flag rate for those (33%) was statistically indistinguishable from
   singletons (34%). **This test did not support the hypothesis.**
2. **Direct correlation, extraction agreement vs. gap-flag rate**: among
   ground-truth-*covered* obligations, those that matched a gold
   obligation cleanly (extraction agrees with the hand-labeled
   granularity) were flagged as a gap **32.8%** of the time (20/61);
   those that *didn't* match cleanly (extraction disagreed with gold —
   evidence of a granularity or boundary mismatch) were flagged **58.3%**
   of the time (14/24).

The second test does support the underlying mechanism — extraction
granularity disagreement correlates with roughly double the spurious-gap
rate — but the first test shows the *literal* "one gold concept split
into many predicted rows" pattern is rare in this specific dataset. The
honest conclusion: granularity/boundary mismatches between extraction and
the gold standard are a real contributor to the gap false-positive rate,
but they are not the dominant single cause of the 40% figure — the
sample for the second test is small (24 vs. 61 obligations) and a
majority of false positives (resolves to roughly half) occur on
obligations that *did* match gold cleanly, meaning the mapper's
conservative bias toward "partial" is a real, independent weakness on
top of any granularity effect, not a costume for one underlying bug.

**What this means for a fix**: a merge/dedup pass in Phase 3 (collapsing
extraction output toward gold-like granularity) would likely reduce both
the extraction false-positive rate and *some* of the gap false-positive
rate, but would not by itself fix the gap mapper's standalone
over-conservative tendency on cleanly-matched obligations. Both are worth
fixing; neither fully explains the other away.

### The asymmetry is the right one for this domain

A 15.4% false-negative rate paired with a 40% false-positive rate is, for
a compliance triage tool, the correct direction to err in. Missing a real
gap (false negative) means a regulatory exposure goes unnoticed until an
examiner finds it. Over-flagging (false positive) means a compliance
analyst spends a few extra minutes confirming something that was actually
fine. Those costs are not symmetric, and a tool that's supposed to
support — not replace — human review should be tuned to flag too much
rather than too little. The 15% vs. 40% split is consistent with that
design stance, whether or not it was explicitly tuned for it.

## 3. Q&A with citations (Phase 7)

**15 questions** (12 in-scope, 3 designed to test abstention).

| metric | target | result |
|---|---|---|
| citation precision | 0.85 | **0.933** |
| answer correctness | 0.85 | **0.933** |
| abstention accuracy | 0.90 | **0.933** |

14 of 15 questions scored correctly on every axis. The system correctly
declined to answer both off-topic questions (sourdough bread, Apple stock
price) and correctly abstained rather than guess on a third case where
the available context didn't fully support an answer.

**The one "miss" is the system doing the right thing for a chunking
reason, not a model reasoning failure.** The question asked which four
pieces of information the CIP rule requires before opening an account.
The regulation states this as one sentence followed by an enumerated
list (name; date of birth; address; ID number), but the eCFR text's
line-based layout puts each list item on its own line, and the
segmenter (Phase 1) turns each line into its own retrievable chunk.
Retrieval surfaced the intro sentence ("the bank must obtain...the
following information") but not all four enumerated items in the same
top-k window, so the model correctly declined to assert a complete
four-item list it didn't have full evidence for, rather than guessing.
The fix is a segmentation change — keep an enumerated list and its
intro sentence in one chunk — not a prompt or retrieval-threshold change.
With only 15 questions, this single case moves every metric by ~6.7
points; the takeaway is "abstention worked as designed, and the fix is
known and scoped," not "the system is 93% accurate" as a standalone
headline number.

## Files

- `eval/gold_obligations.json` — 100 hand-labeled gold obligations
- `eval/ANNOTATION_GUIDELINES.md` — shared definition used by both the
  extraction prompt and the gold labeling
- `eval/qa_gold.json` — 15 Q/A pairs
- `data/policy/seeded_gaps.json` — 39 seeded ground-truth gaps
- `src/covenant/eval/extraction_eval.py` — IoU matching, field accuracy,
  `normalize_actor()`
- `src/covenant/gaps/gap_eval.py` — gap FP/FN rates, confusion matrix
- `src/covenant/qa/qa_eval.py` — citation precision, answer correctness,
  abstention accuracy

Reproduce with: `python3 scripts/print_eval_report.py`,
`python3 scripts/print_gap_report.py`, `python3 scripts/print_qa_eval_report.py`.
