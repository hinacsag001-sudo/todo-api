# To-Do API

A small CRUD API for managing a to-do list, built with **FastAPI**.
Built for FlyRank Internship · Backend Track · Week 2 · Assignment A1.

Tasks are stored **in memory** — the list resets every time the server restarts.
That's intentional for this assignment; persistence (a real database) comes next week.

## What it does

Four endpoints, one for each CRUD operation:

| Operation | Method | Endpoint         | Description                  |
|-----------|--------|------------------|-------------------------------|
| Create    | POST   | `/tasks`         | Add a new task                |
| Read      | GET    | `/tasks`         | List all tasks                |
| Read      | GET    | `/tasks/{id}`    | Get a single task by id       |
| Update    | PUT    | `/tasks/{id}`    | Replace a task's title/done   |
| Delete    | DELETE | `/tasks/{id}`    | Remove a task                 |

A task looks like:

```json
{
  "id": 1,
  "title": "Buy milk",
  "done": false
}
```

`id` is assigned by the server; you only send `title` (and optionally `done`) when
creating or updating a task.

## Running it locally

Requires Python 3.9+.

```bash
# 1. clone the repo
git clone <your-repo-url>
cd todo-api

# 2. create a virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. install dependencies
pip install -r requirements.txt

# 4. run the server
uvicorn main:app --reload
```

The API is now running at `http://127.0.0.1:8000`.

## Testing it in Swagger UI

FastAPI generates interactive API docs automatically. With the server running, open:

```
http://127.0.0.1:8000/docs
```

From there you can expand any endpoint, click **Try it out**, fill in a request body
(for POST/PUT), and click **Execute** to see the real request and response —
no separate tool like Postman needed.

Suggested test sequence:
1. `POST /tasks` twice to create a couple of tasks.
2. `GET /tasks` to see them both.
3. `GET /tasks/{id}` for one of them.
4. `PUT /tasks/{id}` to mark one `done: true`.
5. `DELETE /tasks/{id}` to remove one.
6. `GET /tasks/{id}` on a deleted or made-up id — confirm you get a `404`.

## Project structure

```
todo-api/
├── main.py           # the whole API — FastAPI app, model, and 5 endpoints
├── requirements.txt  # fastapi + uvicorn
├── .gitignore
└── README.md
```

## Notes / design choices

- Storage is a plain Python `dict` (`tasks`), keyed by an auto-incrementing `id`
  from `itertools.count`. Nothing fancy — no database yet.
- `Task` (input) and `TaskOut` (output) are separate Pydantic models so the client
  never has to send an `id` — the server always owns it.
- Missing tasks return a proper `404` with a JSON error body, not a silent success.
- `DELETE` returns `204 No Content` (no body) on success, per HTTP convention.
