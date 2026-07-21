import itertools

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(
    title="To-Do API",
    description="A small CRUD API for managing a to-do list (in-memory storage).",
    version="1.0.0",
)


class Task(BaseModel):
    """What the client sends us when creating/updating a task."""
    title: str
    done: bool = False


class TaskOut(Task):
    """What we send back: the task plus its id."""
    id: int


# In-memory "database". Resets every time the server restarts — that's expected.
tasks: dict[int, Task] = {}
next_id = itertools.count(1)


@app.get("/")
def root():
    return {"message": "To-Do API is running. Visit /docs for Swagger UI."}


@app.get("/tasks", response_model=list[TaskOut])
def get_tasks():
    """READ (all): list every task."""
    return [TaskOut(id=task_id, **task.dict()) for task_id, task in tasks.items()]


@app.post("/tasks", response_model=TaskOut, status_code=201)
def create_task(task: Task):
    """CREATE: add a new task and return it with its new id."""
    task_id = next(next_id)
    tasks[task_id] = task
    return TaskOut(id=task_id, **task.dict())


@app.get("/tasks/{task_id}", response_model=TaskOut)
def get_task(task_id: int):
    """READ (one): fetch a single task by id, or 404 if it doesn't exist."""
    task = tasks.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskOut(id=task_id, **task.dict())


@app.put("/tasks/{task_id}", response_model=TaskOut)
def update_task(task_id: int, task: Task):
    """UPDATE: replace an existing task's title/done, or 404 if it doesn't exist."""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    tasks[task_id] = task
    return TaskOut(id=task_id, **task.dict())


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    """DELETE: remove a task, or 404 if it doesn't exist."""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    del tasks[task_id]
