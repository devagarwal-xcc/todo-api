from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app import todo

app = FastAPI(title="Todo API")


class TodoCreate(BaseModel):
    title: str


@app.get("/todos")
def list_todos():
    return todo.list_todos()


@app.post("/todos", status_code=201)
def create_todo(payload: TodoCreate):
    return todo.add_todo(payload.title)


@app.post("/todos/{todo_id}/done")
def complete(todo_id: int):
    item = todo.complete_todo(todo_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return item


@app.delete("/todos/{todo_id}")
def delete(todo_id: int):
    if not todo.delete_todo(todo_id):
        raise HTTPException(status_code=404, detail="Todo not found")
    return {"ok": True}


@app.get("/stats")
def stats():
    return {"total": len(todo.list_todos()), "pending": todo.pending_count()}
