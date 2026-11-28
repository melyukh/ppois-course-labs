from __future__ import annotations

from datetime import date
from enum import Enum
from uuid import uuid4


class TaskStatus(Enum):
    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Task:
    """Отдельная работа в плане проекта."""

    def __init__(
        self,
        title: str,
        planned_start: date,
        planned_end: date,
        description: str = "",
        task_id: str | None = None,
    ) -> None:
        if not title.strip():
            raise ValueError("Название задачи не может быть пустым")
        if planned_end < planned_start:
            raise ValueError("Окончание задачи не может быть раньше начала")
        self._task_id = task_id or uuid4().hex
        self._title = title.strip()
        self._description = description.strip()
        self._planned_start = planned_start
        self._planned_end = planned_end
        self._status = TaskStatus.PLANNED
        self._actual_start: date | None = None
        self._actual_end: date | None = None

    @property
    def task_id(self) -> str:
        return self._task_id

    @property
    def title(self) -> str:
        return self._title

    @property
    def description(self) -> str:
        return self._description

    @property
    def planned_start(self) -> date:
        return self._planned_start

    @property
    def planned_end(self) -> date:
        return self._planned_end

    @property
    def status(self) -> TaskStatus:
        return self._status

    @property
    def actual_start(self) -> date | None:
        return self._actual_start

    @property
    def actual_end(self) -> date | None:
        return self._actual_end

    def start(self, on: date) -> None:
        if self._status is not TaskStatus.PLANNED:
            raise ValueError("Начать можно только запланированную задачу")
        self._actual_start = on
        self._status = TaskStatus.IN_PROGRESS

    def complete(self, on: date) -> None:
        if self._status is not TaskStatus.IN_PROGRESS:
            raise ValueError("Завершить можно только задачу в работе")
        if self._actual_start is not None and on < self._actual_start:
            raise ValueError("Дата завершения раньше даты начала")
        self._actual_end = on
        self._status = TaskStatus.COMPLETED

    def cancel(self) -> None:
        if self._status in (TaskStatus.COMPLETED, TaskStatus.CANCELLED):
            raise ValueError("Нельзя отменить завершённую или уже отменённую задачу")
        self._status = TaskStatus.CANCELLED

    def reschedule(self, planned_start: date, planned_end: date) -> None:
        if self._status is not TaskStatus.PLANNED:
            raise ValueError("Переносить можно только запланированную задачу")
        if planned_end < planned_start:
            raise ValueError("Окончание задачи не может быть раньше начала")
        self._planned_start, self._planned_end = planned_start, planned_end
