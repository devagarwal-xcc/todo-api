import pytest
from fastapi.testclient import TestClient

from app import todo
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_store():
    todo.reset()
    yield
    todo.reset()


def test_create_todo():
    r = client.post("/todos", json={"title": "Learn OpenCode"})
    assert r.status_code == 201
    assert r.json()["title"] == "Learn OpenCode"


def test_complete_todo():
    t = client.post("/todos", json={"title": "A"}).json()
    r = client.post(f"/todos/{t['id']}/done")
    assert r.json()["done"] is True


def test_delete_unknown_todo_removes_nothing():
    client.post("/todos", json={"title": "A"})
    client.post("/todos", json={"title": "B"})
    client.delete("/todos/999")
    assert len(client.get("/todos").json()) == 2


def test_stats_pending_count():
    a = client.post("/todos", json={"title": "A"}).json()
    client.post("/todos", json={"title": "B"})
    client.post("/todos", json={"title": "C"})
    client.post(f"/todos/{a['id']}/done")
    assert client.get("/stats").json()["pending"] == 2
