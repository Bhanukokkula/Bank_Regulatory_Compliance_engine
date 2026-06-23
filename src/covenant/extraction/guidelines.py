"""Shared definition of "what counts as one obligation".

This text is the single source of truth for both the extraction prompt (Phase 2)
and eval/ANNOTATION_GUIDELINES.md (Phase 3), so the LLM and the human annotator
are working from the same rules.
"""

OBLIGATION_DEFINITION = """
An OBLIGATION is a single discrete duty, prohibition, condition, or permission
placed on an actor (usually "the bank") by the regulatory text. Extract one
obligation per distinct duty, following these rules:

1. SPLIT compound obligations. If a sentence imposes multiple independent
   duties (e.g. "the bank must obtain the customer's name, date of birth, and
   address"), and each duty could be checked/satisfied independently, extract
   each as its own obligation ONLY if they are substantively distinct
   requirements (e.g. "obtain identifying information" vs. "verify identity"
   are distinct; "obtain name" and "obtain date of birth" are NOT distinct
   enough to split - keep enumerated items of one list as ONE obligation
   unless the list items have different actors, triggers, or deadlines).

2. DO NOT split a single duty across multiple obligations just because it
   spans a long sentence or references a list. A single CIP requirement to
   "implement procedures for X" is one obligation even if X has many parts.

3. CITATIONS/cross-references ("refer to <section> for ...") that themselves
   impose no independent duty are NOT obligations - skip them.

4. Headings, definitions, and purely explanatory text ("Note to paragraph...")
   are NOT obligations unless they themselves impose a duty.

5. Each obligation's `verbatim_text` MUST be an exact, contiguous substring of
   the source section text - copy the characters exactly, do not paraphrase,
   do not fix typos, do not add or remove punctuation. This is what lets the
   obligation be traced back to an exact citation.

6. `modality` must be one of:
   - "mandatory": the actor MUST/SHALL/IS REQUIRED TO do something
   - "prohibited": the actor MUST NOT/SHALL NOT/MAY NOT do something
   - "conditional": the duty only applies under a stated condition/trigger
     (use this when the trigger is the dominant feature of the obligation,
     otherwise capture the condition in `trigger` and use mandatory/prohibited)
   - "permitted": the actor MAY (is allowed, not required) to do something

7. `obligation_type` must be one of: "program", "reporting", "recordkeeping",
   "verification", "training", "other".

8. `actor` is normally "the bank" unless the text specifies someone else
   (e.g. "the BSA officer", "the Secretary").
"""
