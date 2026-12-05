# TruthGuard

**Evidence-grounded checking for AI-generated answers.**

TruthGuard splits an answer into checkable claims and compares each claim with reference text supplied by the user. Each claim receives one of three outcomes:

- **Supported** — the supplied text has a strong lexical match.
- **Contradicted** — a strong lexical match has a simple negation conflict.
- **Unverified** — the supplied text is insufficient or the match is weak.

> These labels describe consistency with the supplied text, not universal truth. The current matching method is a basic lexical baseline, not semantic fact verification. Gemini is used only to extract exact claim excerpts; it does not decide whether claims are true.

## Phase status

<details>
<summary>Phase 1 — Foundation (implemented in repository)</summary>

- FastAPI endpoint and input validation
- React + TypeScript interface
- Claim splitting and baseline evidence matching
- Supported / Contradicted / Unverified report
- Initial backend tests and architecture diagram

</details>

<details>\n<summary>Phase 2 — Claim extraction (implemented in repository)</summary>\n\n- Optional Gemini structured extraction when `GEMINI_API_KEY` is configured\n- Claims must be exact excerpts from the supplied answer; invalid model output is rejected\n- Rule-based fallback works without an API key or when the provider fails\n- Extraction mode is included in the report\n\n</details>\n\n3. **Phase 3 — Evidence verification:** improve evidence matching, contradiction handling, and traceable explanations.
3. **Phase 3 — Evidence verification:** improve evidence matching, contradiction handling, and traceable explanations.
4. **Phase 4 — Quality and delivery:** run tests, evaluate known examples, fix defects, document limitations, and capture real application screenshots.

## Technology

- Frontend: React, TypeScript, Vite
- Backend: Python, FastAPI, Pydantic
- Tests: Pytest
- Storage: SQLite only if a useful history requirement is confirmed; not part of the current foundation

## Run locally

### Backend

```bash
cd backend
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

API health check: `http://localhost:8000/health`\n\nOptional Gemini extraction: copy `backend/.env.example` to `backend/.env`, add a Gemini API key, and export the variables before starting the API. Without a key, the rule-based extractor remains available.

### Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local Vite URL printed in the terminal. The frontend expects the API at `http://localhost:8000`; set `VITE_API_URL` if the API is hosted elsewhere.

## Visual overview

![TruthGuard claim-checking workflow](docs/workflow.svg)

See [architecture notes](docs/architecture.md) for the system flow and known limitations. Application screenshots will be added only after the interface is actually run and verified.
