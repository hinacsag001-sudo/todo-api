from fastapi import FastAPI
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


@app.get("/")
def root():
    return {"message": "To-Do API is running. Visit /docs for Swagger UI."}
