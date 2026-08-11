"""
The Repository interface: a contract for "somewhere tasks are stored."

Both the old in-memory/SQLite storage and the new Postgres storage implement
this same interface. main.py only ever talks to this interface — it never
knows or cares which database is actually behind it. That's the whole point
of this assignment: swapping the implementation is a one-file change.
"""

from typing import Protocol, Optional


class TaskRow(dict):
    """A task as {"id": int, "title": str, "done": bool}."""
    pass


class TaskRepository(Protocol):
    def get_all(self) -> list[TaskRow]:
        ...

    def get_by_id(self, task_id: int) -> Optional[TaskRow]:
        ...

    def create(self, title: str, done: bool) -> TaskRow:
        ...

    def update(self, task_id: int, title: str, done: bool) -> Optional[TaskRow]:
        """Returns the updated row, or None if task_id doesn't exist."""
        ...

    def delete(self, task_id: int) -> bool:
        """Returns True if a row was deleted, False if task_id didn't exist."""
        ...
