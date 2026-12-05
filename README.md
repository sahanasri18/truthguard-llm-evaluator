# TruthGuard

**Evidence-grounded checking for AI-generated answers.**

TruthGuard splits an answer into checkable claims and compares each claim with reference text supplied by the user. Each claim receives one of three outcomes:

- **Supported** — the supplied text has a strong lexical match.
- **Contradicted** — a strong lexical match has a simple negation conflict.
- **Unverified** — the supplied text is insufficient or the match is weak.

> These labels describe consistency with the supplied text, not universal truth. The current matching method is a basic lexical baseline, not semantic fact verification. Gemini can extract exact claim excerpts and review them against the supplied evidence. Its verdict is still a model judgement, not a guarantee. Every non-unverified AI decision must include an exact evidence quote. If the model response cannot be validated, the system falls back to the documented lexical baseline.

## Phase status

<details>
<summary>Phase 1 — Foundation (implemented in repository)</summary>

- FastAPI endpoint and input validation
- React + TypeScript interface
- Claim splitting and baseline evidence matching
- Supported / Contradicted / Unverified report
- Initial backend tests and architecture diagram

</details>

<details>
<summary>Phase 2 — Claim extraction (implemented in repository)</summary>

- Optional Gemini structured extraction when `GEMINI_API_KEY` is configured
- Claims must be exact excerpts from the supplied answer; invalid model output is rejected
- Rule-based fallback works without an API key or when the provider fails
- Extraction mode is included in the report

</details>

<details>
<summary>Phase 3 — Evidence verification (implemented in repository)</summary>

- Optional Gemini evidence review compares all extracted claims against the supplied reference text
- Each AI decision must include an exact evidence quote; invalid or incomplete responses are rejected
- If the AI review is unavailable or fails validation, the rule-based baseline runs instead
- The fallback checks numeric mismatches and a small set of negation patterns
- The report identifies which verification method was used

</details>

<details>\n<summary>Phase 4 — Quality and delivery (implemented in repository)</summary>\n\n- Backend regression tests for known support, contradiction, and unverified cases\n- GitHub Actions checks backend tests and the production frontend build\n- After checks pass on `main`, CI launches the app in a browser and commits real screenshots\n- Evaluation limits and known failure cases are documented\n\n</details>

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
uvicorn app.main:app --reload --env-file .env
```

API health check: `http://localhost:8000/health`\n\nOptional Gemini extraction: copy `backend/.env.example` to `backend/.env`, add a Gemini API key, then start the API with the `--env-file .env` command above. Without a key, the rule-based extractor and verifier remain available.

### Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local Vite URL printed in the terminal. The frontend expects the API at `http://localhost:8000`; set `VITE_API_URL` if the API is hosted elsewhere.

## Visual overview

![TruthGuard claim-checking workflow](docs/workflow.svg)\n\n![Illustrative verification report](docs/sample-report.svg)\n\nThe report graphic is an illustration of the three result types, not a screenshot from a running app.

See [architecture notes](docs/architecture.md) for the system flow and known limitations. GitHub Actions runs the app, checks the three sample outcomes, and commits real browser screenshots to `screenshots/` after the backend tests and frontend build pass. The SVG report below is an illustration, not an application screenshot.
