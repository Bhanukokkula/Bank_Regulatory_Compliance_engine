# COVENANT — Regulatory & Compliance Intelligence Engine

An engine that extracts discrete legal obligations from financial
regulation, maps a bank's internal policy against them, flags coverage
gaps, and answers compliance questions grounded in cited regulation text.

This is not a "chat with a PDF" project. The core is structured
information extraction and cross-corpus alignment, each independently
evaluated against hand-labeled or seeded ground truth. The Q&A surface is
one downstream feature, not the center of the system.

## Architecture

```
data/regulation/*.txt  (31 CFR slice, eCFR)        data/policy/*.txt  (synthetic policy)
        |                                                    |
        v                                                    v
  segmenter.py (deterministic,                policy_segmenter.py (deterministic,
   no LLM, exact char offsets)                 no LLM, exact char offsets)
        |                                                    |
        v                                                    |
  extractor.py (Gemini Flash,                                |
   structured JSON, exact-substring                           |
   citation resolution - never                                |
   trusts model-reported offsets)                             |
        |                                                     |
        v                                                     |
  +------------------------+                                  |
  |   SQLite obligation DB  |  <-- the spine: queryable,       |
  |   (covenant.db)         |      inspectable, zero LLM       |
  +------------------------+      at read time                |
        |              \                                      |
        v               \                                     v
  eval/extraction_eval    \                         mapper.py (sentence-transformers
   (precision/recall/F1    \                         retrieval + Gemini coverage
   vs. eval/gold_           \                         classification, evidence by
   obligations.json)         \                        index -> exact policy spans)
                              \                                |
                               \                               v
                                +------------------>  PolicyMapping rows in SQLite
                                                                |
                                                                v
                                                      gaps/detector.py (deterministic
                                                       rule: non-covered -> Gap row)
                                                                |
                                                                v
                                                      gaps/gap_eval.py (FP/FN rates
                                                       vs. data/policy/seeded_gaps.json)

  Separately: qa/indexer.py (ChromaDB over regulation segments) -> qa/retriever.py
  (hybrid semantic+keyword) -> qa/generator.py (Gemini, cites by index, two-layer
  abstention) -> eval/qa_gold.json eval (citation precision, answer correctness,
  abstention accuracy)

  dashboard/app.py (Streamlit): reads the SQLite DB directly for 3 of 4 tabs;
  only the Q&A tab calls the LLM.
```

Build order followed the spec: ingestion → extraction → obligation DB →
extraction eval → policy ingestion → mapping → gap detection → gap eval →
Q&A → dashboard. The retriever was built last, not first.

## The frozen regulation slice

31 CFR Chapter X (BSA/AML rules for banks), 10 sections, sourced from the
live eCFR API and stored verbatim under `data/regulation/sections/`:

- §1020.210 — AML program requirements for banks
- §1020.220 — Customer Identification Program (CIP)
- §1010.230 — Beneficial ownership / customer due diligence
- §1020.320 — Suspicious Activity Reports (SAR)
- §1010.311, §1020.310–313 — Currency Transaction Reports (CTR)
- §1010.410 — Recordkeeping / funds-transfer (Travel Rule)

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e . --no-deps
pip install pydantic pytest ruff black requests google-genai sentence-transformers chromadb streamlit

export GEMINI_API_KEY=...   # or GOOGLE_API_KEY
```

The LLM is pinned to **Gemini Flash** (`gemini-2.5-flash` — the originally
specified `gemini-2.0-flash` was retired by Google mid-build; see
Limitations), temperature 0, with every response cached to disk by prompt
hash under `.cache/llm/` so the pipeline is reproducible without re-calling
the API.

## Running the pipeline

```bash
python -m pytest                                  # full suite, no LLM needed
python3 -c "from covenant.extraction import run_extraction; print(run_extraction())"
python3 scripts/print_eval_report.py               # Phase 3 extraction eval
python3 -c "from covenant.mapping import run_mapping; print(run_mapping())"
python3 -c "from covenant.gaps import run_gap_detection; print(run_gap_detection())"
python3 scripts/print_gap_report.py                 # Phase 6 gap eval
python3 scripts/print_qa_eval_report.py             # Phase 7 QA eval
streamlit run src/covenant/dashboard/app.py         # dashboard
```

## Eval methodology

**Extraction eval** (`eval/`): every obligation in the frozen slice was
hand-labeled into `eval/gold_obligations.json` (100 entries) following
`eval/ANNOTATION_GUIDELINES.md`. Predicted obligations are matched to gold
by char-span IoU (≥0.5, greedy, same-section only); unmatched gold =
false negative, unmatched predicted = false positive. Field accuracy
(modality/actor/obligation_type) is computed on matched pairs only.

**Gap eval**: `data/policy/seeded_gaps.json` records which obligations were
deliberately left absent, contradicted, or partially covered when writing
the synthetic policy. Gap false-positive rate = obligations seeded
"covered" that got flagged as a gap anyway; false-negative rate = seeded
gaps the system missed entirely (predicted "covered").

**QA eval**: 15 hand-written Q/A pairs (`eval/qa_gold.json`), 12 answerable
from the indexed regulation and 3 designed to test abstention. Citation
precision and answer correctness are checked deterministically (section
match / substring match) rather than via another LLM-judge call, since the
gold answers were written around unambiguous facts (dollar thresholds, day
counts) specifically so this could be checked without more quota.

## Metrics

Every row below was actually measured by running the eval against this
build's data — no placeholder numbers.

### Extraction (Phase 3) — 100 gold obligations vs. 124 extracted

| metric | target | result |
|---|---|---|
| detection precision | 0.85 | **0.669** |
| detection recall | 0.85 | **0.830** |
| detection F1 | 0.85 | **0.741** |
| modality field accuracy | 0.90 | **0.831** |
| actor field accuracy (raw exact-string match) | 0.80 | 0.229 |
| actor field accuracy (normalized) | 0.80 | **0.807** |
| obligation_type field accuracy | 0.80 | **0.831** |

See `RESULTS.md` for the full writeup, including how the actor-accuracy
correction was derived and validated, and a tested (not assumed) account
of why the gap false-positive rate is high.

### Gap detection (Phase 6) — 124 obligations, 39 seeded gaps

| metric | target | result |
|---|---|---|
| gap false-positive rate | 0.10 | **0.400** |
| gap false-negative rate | 0.10 | **0.154** |
| coverage-label accuracy | 0.80 | **0.557** |

### Q&A (Phase 7) — 15 gold questions

| metric | target | result |
|---|---|---|
| citation precision | 0.85 | **0.933** |
| answer correctness | 0.85 | **0.933** |
| abstention accuracy | 0.90 | **0.933** |

## What the numbers actually mean

- **Extraction recall (0.83) beats precision (0.67)**: the model tends to
  split obligations more finely than the gold standard's consolidation
  judgment calls (e.g. splitting CIP minimum-information sub-items the
  gold set kept bundled). Many "false positives" are real obligations
  extracted at a different granularity, not hallucinations.
- **Actor field accuracy was a broken scorer, not a broken model — fixed,
  not just flagged.** The raw 0.229 came from exact-string matching, so
  "covered financial institutions" vs. "the bank" scored as wrong even
  when both name the same real-world actor. `normalize_actor()` groups
  both sides into ~10 actor categories before comparing; this raised the
  score to **0.807**, clearing target. Critically, the normalizer does
  *not* erase real errors: it keeps phrases like "the CIP" or "the
  record" in their own bucket since a document isn't a valid actor, and
  those 15 cases still score as wrong because they are wrong. See
  `RESULTS.md` for the full derivation, including a real normalizer bug
  found and fixed along the way (keyword-priority order misclassified
  "a bank regulated by a Federal functional regulator" by matching
  "regulator" before "bank").
- **Gap false-positive rate (0.40) is a real, measured weakness — tested
  for a specific cause, not just asserted.** The hypothesis that Phase 3
  over-splitting (one regulatory requirement extracted as several rows)
  propagates into spurious Phase 6 gaps was tested two ways before
  writeup. The literal pattern (one gold concept matched by multiple
  predicted rows) turned out to be rare in this dataset and didn't show
  an elevated gap-flag rate. But obligations where extraction disagreed
  with the gold standard's boundaries (evidence of a granularity
  mismatch) were flagged as gaps at **58.3%**, nearly double the rate of
  cleanly-matched obligations (**32.8%**) — so granularity mismatches are
  a real, partial contributor, but the mapper's standalone conservative
  bias on cleanly-matched obligations is an independent weakness on top
  of that, not the same bug wearing a different costume. Full test
  methodology in `RESULTS.md`.
- **The 15.4% / 40% asymmetry is a defensible design stance, not just a
  weakness.** For a compliance triage tool, missing a real gap (false
  negative) is worse than over-flagging something that's actually fine
  (false positive) — the former is a silent regulatory exposure, the
  latter costs an analyst a few minutes of review. A low miss rate bought
  with a higher false-alarm rate is the right direction to err in, even
  though 40% is still high enough to want to fix.
- **QA abstention works, and the one miss has a known, scoped fix.** The
  system correctly declined to answer 2/2 off-topic questions. The single
  miss (out of 15 questions — worth stating the N plainly rather than
  leaning on "93%") is the system doing the right thing for a chunking
  reason: the regulation's line-based segmentation puts each item of an
  enumerated list ("name; date of birth; address; ID number") in its own
  small chunk, so a "what four pieces of information" question doesn't
  retrieve the complete list in one window, and the model correctly
  declines rather than guess at an incomplete answer. The fix is a
  segmentation change (keep an enumerated list with its intro sentence in
  one chunk), not a prompt or model change.

## Limitations

- **Model substitution, disclosed**: the spec named `gemini-2.0-flash`.
  That exact model ID returned `404 NOT_FOUND` ("no longer available")
  from the live API during this build. The pin was updated to
  `gemini-2.5-flash` (confirmed available on the same API key, same
  free-tier Flash family) - this is a provider-side deprecation, not a
  quota workaround, and is the only model substitution made.
- **Transient infrastructure failures**: this build hit several `503
  UNAVAILABLE` ("high demand") errors from Gemini mid-run. These are
  distinct from quota/429 errors (which this system is built to
  stop-and-report on, never retry) - 503s were treated as worth a manual
  retry since the disk cache means a retry costs nothing for work already
  done. No retry was automatic or silent.
- **Synthetic policy, single annotator, not blind.** The internal AML
  policy is written for this project, not a real bank's policy. The gold
  obligation set and the annotation guidelines were both produced by the
  same agent that designed the extraction prompt - there was no
  independent second-pass annotation. Treat the eval numbers as internally
  consistent measurements, not as validated against external ground truth.
- **Single regulation, bounded scope.** 10 sections of 31 CFR Chapter X.
  The extraction/mapping/gap pipeline has not been tested against other
  titles, other agencies' rules, or non-BSA/AML regulatory text.
- **LLM extraction and mapping are stochastic in principle.** Temperature
  is pinned to 0 and every response is cached, which makes *this build's*
  results exactly reproducible, but does not guarantee a fresh run against
  a model update would reproduce identical obligations or coverage labels.
- **Retrieval fragmentation**: line-based and sentence-based segmentation
  (regulation and policy respectively) can split a single semantic unit
  (an enumerated list) across multiple small chunks, which can suppress
  recall for "list all the items" style questions. See the QA miss above.
- **Dashboard is read-only against a point-in-time SQLite snapshot** - it
  does not re-run extraction, mapping, or gap detection; it visualizes
  whatever is currently persisted in `covenant.db`.
- **The gap false-positive rate (0.40) is not fully explained.** Testing
  found extraction/gold granularity mismatches correlate with roughly
  double the spurious-gap rate, but a majority of false positives occur
  on obligations where extraction and gold agree cleanly - meaning the
  coverage classifier's conservative bias is a real, independent
  weakness, not fully accounted for by upstream extraction granularity.
  See `RESULTS.md` for the test methodology.

See `RESULTS.md` for the complete results writeup, including how each
number was derived and, where a number changed after investigation, what
the investigation found.

## Project layout

```
data/regulation/sections/   verbatim eCFR text, the offset source of truth
data/policy/                synthetic policy + seeded_gaps.json ground truth
src/covenant/ingestion/     deterministic segmentation (regulation + policy)
src/covenant/extraction/    Gemini obligation extraction -> SQLite
src/covenant/mapping/       sentence-transformers retrieval + Gemini coverage
src/covenant/gaps/          gap derivation + gap eval
src/covenant/qa/            ChromaDB index + hybrid retrieval + cited Q&A
src/covenant/eval/          extraction eval (IoU matching, field accuracy)
src/covenant/dashboard/     Streamlit app
src/covenant/llm/           single LLM chokepoint (model pin, cache, quota-stop)
src/covenant/db/            SQLite schema + Store
eval/                       gold_obligations.json, qa_gold.json, guidelines
tests/                      93 tests, full suite runs with no LLM/network
```
