# Verification method

TruthGuard has two paths. The selected path is shown in every report.

## Optional Gemini path

1. Extract checkable claims as exact excerpts from the answer.
2. Send the extracted claims and user-provided reference text to Gemini in one structured request.
3. Ask for one decision per claim: supported, contradicted, or unverified.
4. Require an exact evidence quote for every supported or contradicted decision.
5. Reject the whole model response if a claim is missing, duplicated, unknown, or paired with a quote that is not present in the supplied evidence.
6. Fall back to the rule-based path if the provider is unavailable or the response fails validation.

Exact-quote validation confirms that the cited text exists in the supplied evidence. It does not prove that the model interpreted the quote correctly. Model judgements can still be wrong.

## Rule-based fallback

When no API key is configured or a provider call fails:

1. Split the answer and evidence into sentence-like passages.
2. Compare normalized word sets.
3. Mark a claim supported only when the best lexical overlap is high enough.
4. Detect a small set of numeric mismatches, opposite-word pairs, and negation conflicts.
5. Return unverified when the evidence match is weak or insufficient.

This fallback is a simple screening heuristic, not semantic entailment. It cannot reliably handle complex paraphrases, dates, entity swaps, multi-sentence reasoning, or nuanced language.

## Scope

Both paths compare only against the reference text supplied by the user. TruthGuard does not independently authenticate sources, browse the web, or establish universal truth.
