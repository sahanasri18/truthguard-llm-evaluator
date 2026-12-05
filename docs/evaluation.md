# Evaluation notes

TruthGuard includes a small, hand-written regression set for the rule-based fallback. It covers:

- Direct textual support
- Simple negation conflict
- Numeric mismatch
- Unrelated evidence
- Missing numeric evidence

These cases are useful for catching regressions in known edge cases. They are not a representative benchmark and must not be used to claim a general accuracy percentage.

The optional Gemini reviewer is tested with mocked responses in the API tests. No live provider key is stored in the repository, and CI does not call the external model.

Before claiming measurable accuracy, create a larger labelled dataset with diverse topics, paraphrases, multi-sentence evidence, dates, units, entity conflicts, and ambiguous cases. Report per-class precision and recall, not only overall accuracy.
