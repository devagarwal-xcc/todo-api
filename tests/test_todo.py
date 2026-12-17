import pytest
from fastapi.testclient import TestClient

from app import todo
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_store():
    todo.configure_db(":memory:")
    todo.reset()
    yield
    todo.reset()


def test_create_todo():
    r = client.post("/todos", json={"title": "Learn OpenCode"})
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "Learn OpenCode"
    assert body["priority"] == "medium"


def test_create_todo_accepts_priority():
    r = client.post("/todos", json={"title": "Urgent", "priority": "high"})
    assert r.status_code == 201
    assert r.json()["priority"] == "high"


def test_create_todo_strips_surrounding_whitespace_from_title() -> None:
    r = client.post("/todos", json={"title": "  padded title  "})
    assert r.status_code == 201
    assert r.json()["title"] == "padded title"
    assert [t["title"] for t in client.get("/todos").json()] == ["padded title"]


def test_add_todo_strips_surrounding_whitespace_at_store_layer() -> None:
    item = todo.add_todo("  padded title  ")
    assert item["title"] == "padded title"
    assert [t["title"] for t in todo.list_todos()] == ["padded title"]


@pytest.mark.parametrize("title", ["", "   ", "\n\t"])
def test_create_todo_rejects_blank_title(title: str):
    r = client.post("/todos", json={"title": title})
    assert r.status_code == 422
    assert client.get("/todos").json() == []


def test_complete_todo():
    t = client.post("/todos", json={"title": "A"}).json()
    r = client.post(f"/todos/{t['id']}/done")
    assert r.json()["done"] is True


def test_complete_unknown_todo_returns_404():
    r = client.post("/todos/999/done")
    assert r.status_code == 404
    assert r.json()["detail"] == "Todo not found"


def test_delete_unknown_todo_returns_404_and_removes_nothing():
    client.post("/todos", json={"title": "A"})
    client.post("/todos", json={"title": "B"})
    r = client.delete("/todos/999")
    assert r.status_code == 404
    assert r.json()["detail"] == "Todo not found"
    assert len(client.get("/todos").json()) == 2


def test_complete_todo_twice_returns_done_true():
    t = client.post("/todos", json={"title": "A"}).json()
    first = client.post(f"/todos/{t['id']}/done")
    second = client.post(f"/todos/{t['id']}/done")

    assert first.status_code == 200
    assert first.json()["done"] is True
    assert second.status_code == 200
    assert second.json()["done"] is True


def test_delete_todo_twice_returns_404_on_second_call():
    t = client.post("/todos", json={"title": "A"}).json()
    first = client.delete(f"/todos/{t['id']}")
    second = client.delete(f"/todos/{t['id']}")

    assert first.status_code == 200
    assert first.json() == {"ok": True}
    assert second.status_code == 404
    assert second.json()["detail"] == "Todo not found"


def test_stats_pending_count():
    a = client.post("/todos", json={"title": "A"}).json()
    client.post("/todos", json={"title": "B"})
    client.post("/todos", json={"title": "C"})
    client.post(f"/todos/{a['id']}/done")
    assert client.get("/stats").json()["pending"] == 2


def test_update_todo_priority():
    t = client.post("/todos", json={"title": "A"}).json()
    r = client.patch(f"/todos/{t['id']}", json={"priority": "low"})
    assert r.status_code == 200
    assert r.json()["priority"] == "low"
    assert r.json()["id"] == t["id"]


def test_update_todo_rejects_invalid_priority():
    t = client.post("/todos", json={"title": "A"}).json()
    r = client.patch(f"/todos/{t['id']}", json={"priority": "urgent"})
    assert r.status_code == 422
    assert client.get(f"/todos").json()[0]["priority"] == "medium"


def test_update_unknown_todo_returns_404():
    r = client.patch("/todos/999", json={"priority": "high"})
    assert r.status_code == 404
    assert r.json()["detail"] == "Todo not found"


def test_old_db_without_priority_column_gets_migrated(tmp_path):
    db_path = tmp_path / "old.db"
    import sqlite3

    conn = sqlite3.connect(db_path)
    conn.execute(
        "CREATE TABLE todos (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0)"
    )
    conn.execute("INSERT INTO todos (title, done) VALUES (?, ?)", ("old task", 0))
    conn.commit()
    conn.close()

    todo.configure_db(str(db_path))
    todo.init_storage()
    rows = todo.list_todos()

    assert rows == [{"id": 1, "title": "old task", "done": False, "priority": "medium"}]


def test_list_todos_filters_by_done():
    a = client.post("/todos", json={"title": "A"}).json()
    client.post("/todos", json={"title": "B"})
    client.post(f"/todos/{a['id']}/done")

    r = client.get("/todos", params={"done": "true"})
    assert r.status_code == 200
    assert [t["title"] for t in r.json()] == ["A"]


def test_list_todos_filters_by_priority():
    client.post("/todos", json={"title": "A", "priority": "low"})
    client.post("/todos", json={"title": "B", "priority": "high"})
    client.post("/todos", json={"title": "C", "priority": "low"})

    r = client.get("/todos", params={"priority": "low"})
    assert r.status_code == 200
    assert [t["title"] for t in r.json()] == ["A", "C"]


def test_list_todos_filters_by_done_and_priority():
    a = client.post("/todos", json={"title": "A", "priority": "high"}).json()
    client.post("/todos", json={"title": "B", "priority": "high"})
    c = client.post("/todos", json={"title": "C", "priority": "low"}).json()
    client.post(f"/todos/{a['id']}/done")
    client.post(f"/todos/{c['id']}/done")

    r = client.get("/todos", params={"done": "true", "priority": "high"})
    assert r.status_code == 200
    assert [t["title"] for t in r.json()] == ["A"]


def test_list_todos_without_filters_returns_all():
    client.post("/todos", json={"title": "A", "priority": "low"})
    client.post("/todos", json={"title": "B", "priority": "high"})
    r = client.get("/todos")
    assert r.status_code == 200
    assert [t["title"] for t in r.json()] == ["A", "B"]


def test_list_todos_rejects_invalid_priority_filter():
    r = client.get("/todos", params={"priority": "urgent"})
    assert r.status_code == 422


def test_list_todos_rejects_invalid_done_filter():
    r = client.get("/todos", params={"done": "maybe"})
    assert r.status_code == 422
