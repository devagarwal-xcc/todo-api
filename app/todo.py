"""In-memory todo store."""

_todos: list[dict] = []
_next_id = 1


def add_todo(title: str) -> dict:
    global _next_id
    todo = {"id": _next_id, "title": title, "done": False}
    _next_id += 1
    _todos.append(todo)
    return todo


def list_todos() -> list[dict]:
    return _todos


def get_todo(todo_id: int) -> dict | None:
    for t in _todos:
        if t["id"] == todo_id:
            return t
    return None


def complete_todo(todo_id: int) -> dict | None:
    todo = get_todo(todo_id)
    if todo is None:
        return None
    todo["done"] = True
    return todo


def delete_todo(todo_id: int) -> bool:
    index = next((i for i, t in enumerate(_todos) if t["id"] == todo_id), -1)
    if index == -1:
        return False
    _todos.pop(index)
    return True


def pending_count() -> int:
    return len([t for t in _todos if not t["done"]])


def reset() -> None:
    global _next_id
    _todos.clear()
    _next_id = 1
