---
description: Add a new FastAPI endpoint with logic, schema and tests
---

Add this feature to the Todo API: $ARGUMENTS

Steps:
1. Put the business logic in app/todo.py with type hints.
2. Add a Pydantic model in app/main.py if the endpoint takes a body.
3. Add the route in app/main.py with correct status codes (HTTPException for errors).
4. Add pytest tests in tests/test_todo.py using TestClient (happy path + at least one error case).
5. Run `pytest -q` and fix until green.
6. Summarise what changed in 3 bullet points.