"""
The Postgres implementation of TaskRepository — the active storage.
Swapping InMemoryTaskRepository for this one is the entire "storage swap"
this assignment is about; main.py's routes never had to change to make it
happen.
"""

import os
from typing import Optional

import psycopg2
import psycopg2.extras

from repository import TaskRow


class PostgresTaskRepository:
    def __init__(self, database_url: Optional[str] = None):
        self.database_url = database_url or os.environ["DATABASE_URL"]

    def _get_connection(self):
        return psycopg2.connect(self.database_url)

    def get_all(self) -> list[TaskRow]:
        conn = self._get_connection()
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute("SELECT id, title, done FROM tasks ORDER BY id")
            rows = cur.fetchall()
        conn.close()
        return [TaskRow(id=r["id"], title=r["title"], done=r["done"]) for r in rows]

    def get_by_id(self, task_id: int) -> Optional[TaskRow]:
        conn = self._get_connection()
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute("SELECT id, title, done FROM tasks WHERE id = %s", (task_id,))
            row = cur.fetchone()
        conn.close()
        if row is None:
            return None
        return TaskRow(id=row["id"], title=row["title"], done=row["done"])

    def create(self, title: str, done: bool) -> TaskRow:
        conn = self._get_connection()
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO tasks (title, done) VALUES (%s, %s) RETURNING id",
                (title, done),
            )
            new_id = cur.fetchone()[0]
        conn.commit()
        conn.close()
        return TaskRow(id=new_id, title=title, done=done)

    def update(self, task_id: int, title: str, done: bool) -> Optional[TaskRow]:
        conn = self._get_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM tasks WHERE id = %s", (task_id,))
            if cur.fetchone() is None:
                conn.close()
                return None
            cur.execute(
                "UPDATE tasks SET title = %s, done = %s WHERE id = %s",
                (title, done, task_id),
            )
        conn.commit()
        conn.close()
        return TaskRow(id=task_id, title=title, done=done)

    def delete(self, task_id: int) -> bool:
        conn = self._get_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM tasks WHERE id = %s", (task_id,))
            if cur.fetchone() is None:
                conn.close()
                return False
            cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
        conn.commit()
        conn.close()
        return True
