from dotenv import load_dotenv

load_dotenv()  # reads .env before anything below reads os.environ

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from postgres_repository import PostgresTaskRepository

app = FastAPI(
    title="To-Do API",
    description="A small CRUD API for managing a to-do list (Postgres storage, via Docker).",
    version="3.0.0",
)

# The ONLY line that says "we're using Postgres." Every route below talks to
# `repo` through the TaskRepository interface — swapping this one line for
# `InMemoryTaskRepository()` would make every route below work unchanged.
repo = PostgresTaskRepository()


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Return errors as {"error": "..."} instead of FastAPI's default {"detail": "..."}."""
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})


class Task(BaseModel):
    """What the client sends us when creating/updating a task.
    title defaults to "" (rather than being required) so a missing title
    reaches our own validation and returns 400, not FastAPI's default 422."""
    title: str = ""
    done: bool = False


class TaskOut(Task):
    """What we send back: the task plus its id."""
    id: int


@app.get("/")
def root():
    return {"message": "To-Do API is running (Postgres via Docker). Visit /docs for Swagger UI."}


@app.get("/tasks", response_model=list[TaskOut])
def get_tasks():
    """READ (all): list every task."""
    return [TaskOut(**row) for row in repo.get_all()]


@app.get("/tasks/{task_id}", response_model=TaskOut)
def get_task(task_id: int):
    """READ (one): fetch a single task by id, or 404 if it doesn't exist."""
    row = repo.get_by_id(task_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskOut(**row)


@app.post("/tasks", response_model=TaskOut, status_code=201)
def create_task(task: Task):
    """CREATE: insert a new task. A missing or blank title is rejected with 400."""
    if not task.title or not task.title.strip():
        raise HTTPException(status_code=400, detail="title is required")
    row = repo.create(task.title, task.done)
    return TaskOut(**row)


@app.put("/tasks/{task_id}", response_model=TaskOut)
def update_task(task_id: int, task: Task):
    """UPDATE: replace an existing task's title/done, or 404 if it doesn't exist."""
    if not task.title or not task.title.strip():
        raise HTTPException(status_code=400, detail="title is required")
    row = repo.update(task_id, task.title, task.done)
    if row is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskOut(**row)


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    """DELETE: remove a task, or 404 if it doesn't exist."""
    deleted = repo.delete(task_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Task not found")
