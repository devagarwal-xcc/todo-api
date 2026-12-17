import sqlite3
from typing import Literal

Priority = Literal["low", "medium", "high"]
ALLOWED_PRIORITIES = {"low", "medium", "high"}

_db_path = "todos.db"
_conn: sqlite3.Connection | None = None


def _row_to_todo(row: sqlite3.Row) -> dict:
    return {
        "id": int(row["id"]),
        "title": str(row["title"]),
        "done": bool(row["done"]),
        "priority": str(row["priority"]),
    }


def _init_db(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            done INTEGER NOT NULL DEFAULT 0,
            priority TEXT NOT NULL DEFAULT 'medium'
        )
        """
    )
    columns = {
        row["name"] for row in conn.execute("PRAGMA table_info(todos)").fetchall()
    }
    if "priority" not in columns:
        conn.execute(
            "ALTER TABLE todos ADD COLUMN priority TEXT NOT NULL DEFAULT 'medium'"
        )
    conn.commit()


def _get_conn() -> sqlite3.Connection:
    global _conn
    if _conn is None:
        _conn = sqlite3.connect(_db_path, check_same_thread=False)
        _conn.row_factory = sqlite3.Row
        _init_db(_conn)
    return _conn


def configure_db(path: str) -> None:
    global _db_path, _conn
    if _conn is not None:
        _conn.close()
    _db_path = path
    _conn = None


def init_storage() -> None:
    _get_conn()


def add_todo(title: str, priority: str = "medium") -> dict:
    conn = _get_conn()
    cursor = conn.execute(
        "INSERT INTO todos (title, done, priority) VALUES (?, ?, ?)",
        (title.strip(), 0, priority),
    )
    conn.commit()
    todo_id = int(cursor.lastrowid)
    row = conn.execute(
        "SELECT id, title, done, priority FROM todos WHERE id = ?",
        (todo_id,),
    ).fetchone()
    assert row is not None
    return _row_to_todo(row)


def list_todos(done: bool | None = None, priority: str | None = None) -> list[dict]:
    conn = _get_conn()
    query = "SELECT id, title, done, priority FROM todos"
    clauses: list[str] = []
    params: list[object] = []
    if done is not None:
        clauses.append("done = ?")
        params.append(1 if done else 0)
    if priority is not None:
        clauses.append("priority = ?")
        params.append(priority)
    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    query += " ORDER BY id"
    rows = conn.execute(query, tuple(params)).fetchall()
    return [_row_to_todo(row) for row in rows]


def get_todo(todo_id: int) -> dict | None:
    conn = _get_conn()
    row = conn.execute(
        "SELECT id, title, done, priority FROM todos WHERE id = ?",
        (todo_id,),
    ).fetchone()
    if row is None:
        return None
    return _row_to_todo(row)


def complete_todo(todo_id: int) -> dict | None:
    conn = _get_conn()
    row = conn.execute(
        "SELECT id, title, done, priority FROM todos WHERE id = ?",
        (todo_id,),
    ).fetchone()
    if row is None:
        return None
    conn.execute("UPDATE todos SET done = ? WHERE id = ?", (1, todo_id))
    conn.commit()
    updated = conn.execute(
        "SELECT id, title, done, priority FROM todos WHERE id = ?",
        (todo_id,),
    ).fetchone()
    assert updated is not None
    return _row_to_todo(updated)


def update_todo(todo_id: int, priority: str) -> dict | None:
    conn = _get_conn()
    row = conn.execute(
        "SELECT id, title, done, priority FROM todos WHERE id = ?",
        (todo_id,),
    ).fetchone()
    if row is None:
        return None
    conn.execute("UPDATE todos SET priority = ? WHERE id = ?", (priority, todo_id))
    conn.commit()
    updated = conn.execute(
        "SELECT id, title, done, priority FROM todos WHERE id = ?",
        (todo_id,),
    ).fetchone()
    assert updated is not None
    return _row_to_todo(updated)


def delete_todo(todo_id: int) -> bool:
    conn = _get_conn()
    cursor = conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    conn.commit()
    return cursor.rowcount > 0


def pending_count() -> int:
    conn = _get_conn()
    row = conn.execute("SELECT COUNT(*) AS c FROM todos WHERE done = ?", (0,)).fetchone()
    assert row is not None
    return int(row["c"])


def reset() -> None:
    conn = _get_conn()
    conn.execute("DELETE FROM todos")
    conn.execute("DELETE FROM sqlite_sequence WHERE name = ?", ("todos",))
    conn.commit()
