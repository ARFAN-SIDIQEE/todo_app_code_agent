import os
from pathlib import Path
from typing import List, Optional
import sqlite3
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="Todo App")

BASE_DIR = Path(__file__).resolve().parent

def get_db_path() -> str:
    db_env = os.environ.get("DB_PATH", "todos.db")
    if not os.path.isabs(db_env):
        return str(BASE_DIR / db_env)
    return db_env

def get_db_connection():
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            completed BOOLEAN NOT NULL DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()

@app.on_event("startup")
def on_startup():
    init_db()

@app.get("/", response_class=HTMLResponse)
def read_root():
    html_path = BASE_DIR / "static" / "index.html"
    if html_path.exists():
        return html_path.read_text(encoding="utf-8")
    return "<html><body><h1>Todo App</h1></body></html>"

class Todo(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    completed: bool = False

class TodoCreate(BaseModel):
    title: str
    description: Optional[str] = None
    completed: Optional[bool] = False

class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None

@app.get("/todos/", response_model=List[Todo])
def list_todos():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, description, completed FROM todos")
    rows = cursor.fetchall()
    conn.close()
    return [
        Todo(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            completed=bool(row["completed"])
        )
        for row in rows
    ]

@app.post("/todos/", response_model=Todo, status_code=status.HTTP_201_CREATED)
def create_todo(todo_in: TodoCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    completed_val = 1 if todo_in.completed else 0
    cursor.execute(
        "INSERT INTO todos (title, description, completed) VALUES (?, ?, ?)",
        (todo_in.title, todo_in.description, completed_val)
    )
    conn.commit()
    todo_id = cursor.lastrowid
    cursor.execute("SELECT id, title, description, completed FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()
    conn.close()
    return Todo(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        completed=bool(row["completed"])
    )

@app.get("/todos/{todo_id}", response_model=Todo)
def get_todo(todo_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, description, completed FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    return Todo(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        completed=bool(row["completed"])
    )

@app.put("/todos/{todo_id}", response_model=Todo)
def update_todo(todo_id: int, todo_in: TodoUpdate):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, description, completed FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    
    current_title = row["title"]
    current_desc = row["description"]
    current_completed = row["completed"]

    new_title = todo_in.title if todo_in.title is not None else current_title
    new_desc = todo_in.description if todo_in.description is not None else current_desc
    new_completed = current_completed
    if todo_in.completed is not None:
        new_completed = 1 if todo_in.completed else 0

    cursor.execute(
        "UPDATE todos SET title = ?, description = ?, completed = ? WHERE id = ?",
        (new_title, new_desc, new_completed, todo_id)
    )
    conn.commit()

    cursor.execute("SELECT id, title, description, completed FROM todos WHERE id = ?", (todo_id,))
    updated_row = cursor.fetchone()
    conn.close()

    return Todo(
        id=updated_row["id"],
        title=updated_row["title"],
        description=updated_row["description"],
        completed=bool(updated_row["completed"])
    )

@app.patch("/todos/{todo_id}/toggle", response_model=Todo)
def toggle_todo(todo_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, description, completed FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    
    new_completed = 0 if row["completed"] else 1
    cursor.execute("UPDATE todos SET completed = ? WHERE id = ?", (new_completed, todo_id))
    conn.commit()

    cursor.execute("SELECT id, title, description, completed FROM todos WHERE id = ?", (todo_id,))
    updated_row = cursor.fetchone()
    conn.close()

    return Todo(
        id=updated_row["id"],
        title=updated_row["title"],
        description=updated_row["description"],
        completed=bool(updated_row["completed"])
    )

@app.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(todo_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    
    cursor.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    conn.commit()
    conn.close()
    return None
