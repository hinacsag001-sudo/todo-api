"""
The original in-memory implementation of TaskRepository — kept in the repo
so the before/after swap is visible. main.py no longer imports this;
postgres_repository.py is the active storage now.
"""

import itertools
from typing import Optional

from repository import TaskRow


class InMemoryTaskRepository:
    def __init__(self):
        self._tasks: dict[int, dict] = {}
        self._next_id = itertools.count(1)

    def get_all(self) -> list[TaskRow]:
        return [TaskRow(id=i, **t) for i, t in self._tasks.items()]

    def get_by_id(self, task_id: int) -> Optional[TaskRow]:
        t = self._tasks.get(task_id)
        return TaskRow(id=task_id, **t) if t else None

    def create(self, title: str, done: bool) -> TaskRow:
        task_id = next(self._next_id)
        self._tasks[task_id] = {"title": title, "done": done}
        return TaskRow(id=task_id, title=title, done=done)

    def update(self, task_id: int, title: str, done: bool) -> Optional[TaskRow]:
        if task_id not in self._tasks:
            return None
        self._tasks[task_id] = {"title": title, "done": done}
        return TaskRow(id=task_id, title=title, done=done)

    def delete(self, task_id: int) -> bool:
        if task_id not in self._tasks:
            return False
        del self._tasks[task_id]
        return True
