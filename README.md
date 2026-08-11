# To-Do API — Containerized Stack (A3)

A small CRUD API for managing a to-do list — FastAPI app + Postgres, both in
Docker, started with **one command**: `docker compose up`.

## Honest note on the swap

This assignment asks to replace "the in-memory store" with Postgres. To make
that swap possible without touching route code, storage sits behind a
`TaskRepository` interface (`repository.py`). `in_memory_repository.py` is
the original storage; `postgres_repository.py` is the new one — both
implement the exact same interface. **`main.py` — every route, every status
code, every validation rule — did not change** when the storage swapped;
only the one import in `main.py` that decides which repository to use did.

## The stack

```
Client -> FastAPI app (Docker container) -> Postgres (Docker container, named volume)
```

Two services in `docker-compose.yml`:
- **`db`** — official `postgres:16` image. On first startup only, it runs
  `init.sql` to create the `tasks` table and seed 3 example tasks (Postgres's
  entrypoint only runs `/docker-entrypoint-initdb.d/*.sql` against an empty
  data directory, so this never re-seeds on later restarts).
- **`app`** — built from the local `Dockerfile`, runs the FastAPI app, and
  waits for `db` to report healthy (`depends_on: condition: service_healthy`)
  before starting.

Postgres's data lives in a **named volume** (`pgdata`), not inside the
container's writable layer — that's what makes the data survive both an app
restart and a full container restart/recreate. Only `docker compose down -v`
(explicitly removing volumes) would wipe it.

## Environment variables

```bash
cp .env.example .env
```

```
DATABASE_URL=postgresql://todo_user:todo_password@localhost:5432/todo_db
POSTGRES_USER=todo_user
POSTGRES_PASSWORD=todo_password
POSTGRES_DB=todo_db
```

`.env` itself is gitignored; `.env.example` is the committed template.
Note: `DATABASE_URL` in `.env` points at `localhost` — that's for running
the app *outside* Docker. Inside `docker-compose.yml`, the `app` service is
given a different `DATABASE_URL` that points at `db` (Postgres's hostname on
Docker's internal network) instead — containers can't reach each other via
`localhost`, only via service name.

## How to run it — one command

Requires Docker Desktop (or Docker Engine + Compose).

```bash
cp .env.example .env      # first time only
docker compose up
```

API at `http://127.0.0.1:8000`, docs at `http://127.0.0.1:8000/docs`.

Stop with `Ctrl+C`, then `docker compose down` (keeps the volume — data
survives). `docker compose down -v` also deletes the volume — data gone.

## How persistence was verified

1. `docker compose up` — stack starts, `GET /tasks` shows the 3 seeded tasks.
2. `POST /tasks` a new task, e.g. `{"title": "Prove persistence"}` — confirmed
   with `GET /tasks`, now 4 tasks.
3. `docker compose down` — both containers stop and are removed (the volume
   is not, since `-v` wasn't passed).
4. `docker compose up` again — Postgres container is recreated from scratch
   but re-attaches to the same `pgdata` volume. Because the data directory
   is no longer empty, `init.sql` does **not** re-run, so no re-seeding, no
   duplicates.
5. `GET /tasks` — all 4 tasks are still there, including "Prove persistence."

That sequence (steps 2–5) is also the fastest way to sanity-check the whole
assignment in under a minute.

## What it does

Same five endpoints throughout — only the storage underneath changed.

| Operation | Method | Endpoint      | Description                  |
|-----------|--------|---------------|-------------------------------|
| Create    | POST   | `/tasks`      | Insert a new task             |
| Read      | GET    | `/tasks`      | List all tasks                |
| Read      | GET    | `/tasks/{id}` | Get a single task             |
| Update    | PUT    | `/tasks/{id}` | Update a task's title/done    |
| Delete    | DELETE | `/tasks/{id}` | Remove a task                 |

Validation: empty/missing `title` → `400`. Unknown `id` → `404`. Errors are
shaped as `{"error": "..."}`.

## Project structure

```
todo-api/
├── main.py                   # FastAPI app + routes — talks only to `repo`, never SQL directly
├── repository.py              # TaskRepository interface both implementations follow
├── postgres_repository.py     # Active storage — implements TaskRepository over Postgres
├── in_memory_repository.py    # Original storage — kept for comparison, not imported by main.py
├── init.sql                   # Creates the tasks table + seeds 3 example tasks, runs once
├── docker-compose.yml          # app + db services, named volume for persistence
├── Dockerfile                  # builds the app image
├── .dockerignore
├── .env.example                 # committed template for required env vars
├── requirements.txt
├── .gitignore                   # .env and tasks.db are ignored
└── README.md
```

## Optional stretch (not attempted)

Redis-in-compose and `EXPLAIN ANALYZE` indexing are listed as optional
stretch goals — neither is implemented here; the required scope (Postgres in
Docker, repository swap, compose stack, persistence proof) is covered above.
