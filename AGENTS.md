# Project guide for AI agents

## About
Tiny in-memory Todo REST API built with FastAPI (Python 3.10+).

## Setup & commands
- Virtual env is in `.venv/`. It is already activated in the terminal.
- Run tests: `pytest -q`
- Run server: `uvicorn app.main:app --reload` (docs at http://127.0.0.1:8000/docs)

## Structure
- `app/todo.py`: all business logic (pure functions, no FastAPI imports)
- `app/main.py`: FastAPI routes only; validation via Pydantic models
- `tests/`: pytest tests using `fastapi.testclient.TestClient`

## Rules
- After changing anything in `app/`, always run `pytest -q` and make sure it passes.
- Keep logic in `app/todo.py`; routes in `app/main.py` should stay thin.
- Return proper HTTP status codes (404 for missing todo, 201 for create). Use `HTTPException`.
- Use type hints on every function.
- Do not add packages to `requirements.txt` without asking first.
- Every bug fix must come with a test in `tests/` that would have caught it.
- Reply in English or Roman Hinglish only. Never use Devanagari script.~
- Always commit with local git (git add / git commit). Use the GitHub MCP only for issues and pull requests, never to write files directly on GitHub.