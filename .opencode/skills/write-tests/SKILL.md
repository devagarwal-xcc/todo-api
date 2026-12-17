---
name: Write tests
description: Use when asked to write or improve tests for this FastAPI project. Covers pytest + TestClient style and the edge cases to include.
---

# Writing tests for this project

- Use pytest with fastapi.testclient.TestClient. Test through HTTP.
- Keep the clean_store autouse fixture in tests/test_todo.py.
- For every endpoint, cover:
  - happy path (status code + response body)
  - unknown id -> 404
  - invalid body (missing/empty field) -> 422
  - repeated calls (e.g. completing the same todo twice)
- One behaviour per test function; name it test_<what>_<expected>.
- Use @pytest.mark.parametrize when the same check runs on several inputs.
- Run `pytest -q` at the end and show the summary line.