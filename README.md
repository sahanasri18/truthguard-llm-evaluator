# TruthGuard

**Evidence-grounded checking for AI-generated answers.**

TruthGuard breaks an answer into checkable claims and compares each claim with reference text supplied by the user. It reports each claim as:

- **Supported** — the supplied evidence supports the claim.
- **Contradicted** — the supplied evidence conflicts with the claim.
- **Unverified** — the supplied evidence is not enough to decide.

> TruthGuard checks consistency with the evidence provided. It does not establish universal truth or independently certify a source.

## Project status

Phase 1 — foundation is being implemented.

## Planned stack

- React + TypeScript frontend
- Python + FastAPI backend
- SQLite for local history
- Optional Gemini API for claim extraction, with deterministic fallback
- Pytest and frontend tests

## Four phases

1. Foundation: API, interface, input validation, and verification workflow.
2. Claim extraction: structured claim extraction with safe fallback.
3. Evidence checking: evidence matching and transparent claim labels.
4. Quality and delivery: tests, evaluation examples, documentation, and screenshots.

## Screenshots

Application screenshots will be added after the interface is run and checked. Diagrams in `docs/` will explain the workflow and architecture.

## Local development

Instructions will be added as the implementation lands.
