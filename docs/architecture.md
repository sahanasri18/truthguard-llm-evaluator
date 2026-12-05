# TruthGuard architecture

    flowchart TD
      A[AI answer] --> C[React interface]
      B[Reference evidence] --> C
      C --> D[FastAPI validation]
      D --> E[Claim splitting]
      E --> F[Evidence matching]
      F --> G{Evidence strength}
      G -->|Strong match| H[Supported or Contradicted]
      G -->|Weak or no match| I[Unverified]
      H --> J[Verification report]
      I --> J

## Trust boundary

The user-provided reference text is the only evidence source in this baseline. The system does not browse the web, authenticate publishers, or prove that a source is correct.

## Current limitations

- Sentence splitting can miss multi-clause claims.
- Term overlap is a screening heuristic, not semantic entailment.
- Negation handling covers only a small set of English patterns.
- Similar terms can still hide differences in context, dates, quantities, or entities.

These limits must remain visible until stronger methods are tested.
