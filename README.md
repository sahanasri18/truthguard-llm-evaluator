# TruthGuard

**Evidence-grounded checking for AI-generated answers.**

TruthGuard splits an answer into checkable claims and compares each claim with reference text supplied by the user. Each claim receives one of three outcomes:

- **Supported** — the supplied evidence supports the claim.
- **Contradicted** — the supplied evidence conflicts with the claim.
- **Unverified** — the supplied evidence is insufficient to decide.

> These labels describe consistency with the supplied evidence, not universal truth. Gemini can extract exact claim excerpts and review them against the supplied evidence. Its verdict is still a model judgement, not a guarantee. Every non-unverified AI decision must include an exact evidence quote. If the model response cannot be validated, the system falls back to the documented lexical baseline.

## Phase status

<details>
<summary>Phase 1 — Foundation (implemented)</summary>

- FastAPI endpoint and input validation
- React + TypeScript interface
- Claim splitting and baseline evidence matching
- Supported / Contradicted / Unverified report
- Initial backend tests and architecture diagram

</details>

<details>
<summary>Phase 2 — Claim extraction (implemented)</summary>

- Optional Gemini structured extraction when `GEMINI_API_KEY` is configured
- Claims must be exact excerpts from the supplied answer; invalid model output is rejected
- Rule-based fallback works without an API key or when the provider fails
- Extraction method is included in the report

</details>

<details>
<summary>Phase 3 — Evidence verification (implemented)</summary>

- Optional Gemini evidence review compares all extracted claims against supplied reference text
- Each AI decision must include an exact evidence quote; invalid or incomplete responses are rejected
- If AI review is unavailable or fails validation, the rule-based baseline runs instead
- The fallback checks numeric mismatches, common opposite terms, and a small set of negation patterns
- The report identifies which verification method was used

</details>

<details>
<summary>Phase 4 — Quality and delivery (implemented)</summary>

- Backend regression tests for known support, contradiction, and unverified cases
- GitHub Actions checks backend tests and the production frontend build
- After checks pass on `main`, CI launches the app in a browser and commits real screenshots
- Evaluation limits and known failure cases are documented

</details>

## Technology

- Frontend: React, TypeScript, Vite
- Backend: Python, FastAPI, Pydantic
- Optional model: Gemini API
- Tests: Pytest and GitHub Actions

## Run locally

### Backend

```bash
cd backend
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

API health check: `http://localhost:8000/health`

To enable optional Gemini extraction and evidence review, copy `backend/.env.example` to `backend/.env`, add your API key, then run:

```bash
uvicorn app.main:app --reload --env-file .env
```

Without a key, the rule-based extractor and verifier remain available.

### Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local Vite URL printed in the terminal. The frontend expects the API at `http://localhost:8000`; set `VITE_API_URL` if the API is hosted elsewhere.

## Application screenshots

These PNGs were captured from the running React app in GitHub Actions after the API responded and the sample verification report rendered.

![TruthGuard home screen](screenshots/home.png)

![TruthGuard verification report](screenshots/verification-report.png)

## Visual overview

![TruthGuard claim-checking workflow](docs/workflow.svg)

![Illustrative verification report](docs/sample-report.svg)

The SVG report graphic is an illustration, not a screenshot or an accuracy result.

See [architecture notes](docs/architecture.md), [verification method](docs/verification-method.md), and [evaluation notes](docs/evaluation.md) for details and limitations.
