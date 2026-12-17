from types import ModuleType
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

from app import todo

app = FastAPI(title="Todo API")


@app.on_event("startup")
def startup() -> None:
    todo.init_storage()


def get_store() -> ModuleType:
    """Dependency that provides the todo store module."""
    return todo


StoreDep = Annotated[ModuleType, Depends(get_store)]

Priority = Literal["low", "medium", "high"]


class TodoCreate(BaseModel):
    title: str = Field(min_length=1)
    priority: Priority = "medium"

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("title must not be blank")
        return value.strip()


class TodoUpdate(BaseModel):
    priority: Priority


@app.get("/todos")
def list_todos(
    store: StoreDep,
    done: bool | None = None,
    priority: Priority | None = None,
) -> list[dict]:
    return store.list_todos(done=done, priority=priority)


@app.post("/todos", status_code=201)
def create_todo(payload: TodoCreate, store: StoreDep) -> dict:
    return store.add_todo(payload.title, payload.priority)


@app.post("/todos/{todo_id}/done")
def complete(todo_id: int, store: StoreDep) -> dict:
    item = store.complete_todo(todo_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return item


@app.patch("/todos/{todo_id}")
def update_todo(todo_id: int, payload: TodoUpdate, store: StoreDep) -> dict:
    item = store.update_todo(todo_id, payload.priority)
    if item is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return item


@app.delete("/todos/{todo_id}")
def delete(todo_id: int, store: StoreDep) -> dict[str, bool]:
    if not store.delete_todo(todo_id):
        raise HTTPException(status_code=404, detail="Todo not found")
    return {"ok": True}


@app.get("/stats")
def stats(store: StoreDep) -> dict[str, int]:
    return {"total": len(store.list_todos()), "pending": store.pending_count()}
