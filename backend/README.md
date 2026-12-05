# Backend

Install dependencies with `python -m pip install -r requirements.txt`.

Run the API from this directory:

```bash
uvicorn app.main:app --reload
```

Run tests:

```bash
pytest
```

The initial checker is a transparent lexical baseline, not an LLM fact-checker.
