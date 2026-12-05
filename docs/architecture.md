# TruthGuard architecture

```mermaid
flowchart TD
  A[AI answer] --> C[React interface]
  B[Reference evidence] --> C
  C --> D[FastAPI validation]
  D --> E{Gemini API key?}
  E -->|Yes| F[Structured claim extraction]
  E -->|No or error| G[Rule-based claim splitting]
  F --> H[Evidence review]
  G --> I[Rule-based evidence matching]
  H --> J[Quote validation]
  J -->|Valid| K[Claim report]
  J -->|Invalid or error| I
  I --> K
  K --> C
```

## Trust boundary

The user-provided reference text is the only evidence source. The system does not browse the web, authenticate publishers, or prove that a source is correct.

## AI path

Gemini extracts verbatim claim excerpts and reviews those claims against the supplied reference text. Supported and contradicted decisions must include a quote that appears in the supplied evidence. The application rejects malformed or unsupported quotes and falls back to the baseline.

## Baseline limitations

- Sentence splitting can miss multi-clause claims.
- Word overlap is not semantic entailment.
- Negation and opposite-word checks cover only a small English vocabulary.
- Numeric comparison is basic and does not normalize units.
- Similar words can hide differences in dates, entities, context, and meaning.

These limits must remain visible until stronger methods are tested.
