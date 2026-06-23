# Annotation Guidelines

These are the rules used to hand-label `eval/gold_obligations.json` against
the frozen CFR slice (`src/covenant/ingestion/loader.py:FROZEN_SLICE`). They
are the same rules embedded in the Phase 2 extraction prompt
(`src/covenant/extraction/guidelines.py:OBLIGATION_DEFINITION`), so the LLM
and the gold set are working from one shared definition of "what counts as
one obligation."

## What counts as one obligation

1. **Split compound obligations** only when the sub-parts are substantively
   distinct requirements that could be checked independently (e.g. "obtain
   identifying information" vs. "verify identity" are distinct duties).
   **Do not split** a single duty just because it lists multiple data points
   or sub-clauses that all serve the same requirement (e.g. "obtain the
   customer's name, date of birth, and address" stays one obligation).

2. **Do not split a single duty across paragraphs** just because the
   sentence is long or references a sub-list, unless that sub-list expresses
   genuinely separate, independently-checkable duties (see the BSA/AML
   "five pillars" treatment in §1020.210/§1010.230, where each program
   element - internal controls, independent testing, designated officer,
   training, CDD - is split out because each is independently audited in
   practice).

3. **Cross-references that impose no independent duty are not obligations.**
   Sections that only say "refer to §X for Y" (e.g. §1020.310, §1020.311,
   §1020.312, §1020.313 in this slice) contribute zero obligations.

4. **Headings, definitions, and purely explanatory text are not
   obligations** unless they themselves impose a duty. "Notes to
   paragraph" and "for purposes of this section, X means..." are skipped.
   Permissive sample language ("a bank may use the following sample
   language") is skipped as non-substantive guidance.

5. **Repeated clauses for different actor categories are separate
   obligations**, even when the text is character-for-character identical.
   §1020.210 states the same five AML-program pillars twice - once for
   banks with a Federal functional regulator, once for banks without one.
   Each occurrence gets its own obligation and its own citation span.

6. **`verbatim_text` must be an exact, contiguous substring of the source
   section text.** Copy characters exactly - including any curly quotes,
   section-symbol characters, and punctuation present in the eCFR text.
   This is what lets every obligation resolve back to a citation with zero
   ambiguity.

## Field assignment

- **`modality`**: `mandatory` (must/shall/required to), `prohibited`
  (must not/shall not), `conditional` (the duty's applicability itself
  depends on a stated condition - exemptions, safe harbors, "if X then Y"
  rules), `permitted` (may, not required).
- **`actor`**: usually "the bank," but the slice includes obligations on
  other actors - FinCEN/examiners (§1020.320(g)), government authorities
  (§1020.320(e)(2)), nonbank financial institutions (§1010.410(e)), and
  Federal functional regulators (§1020.220(b)). Use the actor stated in the
  text, not a default.
- **`obligation_type`**: one of `program`, `reporting`, `recordkeeping`,
  `verification`, `training`, `other`. When a duty straddles two categories
  (e.g. a notice/disclosure requirement), pick the closer fit and accept
  that this is a judgment call the eval's field-accuracy metric will
  surface as disagreement, not as a bug.

## Known limitations of this gold set

- **Not a blind annotation.** The same agent that wrote the extraction
  prompt also wrote the gold set. This is a single-annotator gold set with
  no independent second pass - treat the eval numbers as internally
  consistent, not as ground truth validated by a disinterested third party.
- **Consolidation judgment calls are visible in the numbers.** The gold set
  has 100 obligations; the LLM extraction produced 124. The gap is mostly
  the LLM splitting some enumerated lists more finely than the gold set
  does (e.g. CIP minimum-information sub-items) - a legitimate annotation
  disagreement, not necessarily an LLM error.
- **§1010.410 deliberately includes 4 obligations the extraction pipeline
  dropped** (the model paraphrased deeply nested sub-lists instead of
  copying them verbatim, so the citation-integrity safeguard discarded
  them). These are real recall losses by design of the safeguard
  (precision over completeness) and the eval is expected to report them
  as misses, not be patched to hide them.
