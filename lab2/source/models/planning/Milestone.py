from __future__ import annotations

from datetime import date
from uuid import uuid4

from lab2.source.models.planning.Task import Task, TaskStatus


class Milestone:
    """Контрольная точка проекта, достигаемая после выполнения связанных задач."""

    def __init__(
        self,
        name: str,
        planned_date: date,
        tasks: list[Task] | None = None,
        description: str = "",
        milestone_id: str | None = None,
    ) -> None:
        if not name.strip():
            raise ValueError("Название этапа не может быть пустым")
        self._milestone_id = milestone_id or uuid4().hex
        self._name = name.strip()
        self._description = description.strip()
        self._planned_date = planned_date
        self._tasks = list(tasks or [])
        self._completed_date: date | None = None

    @property
    def milestone_id(self) -> str:
        return self._milestone_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def description(self) -> str:
        return self._description

    @property
    def planned_date(self) -> date:
        return self._planned_date

    @property
    def tasks(self) -> list[Task]:
        return list(self._tasks)

    @property
    def completed_date(self) -> date | None:
        return self._completed_date

    @property
    def is_completed(self) -> bool:
        return self._completed_date is not None

    @property
    def is_achieved(self) -> bool:
        return bool(self._tasks) and all(t.status is TaskStatus.COMPLETED for t in self._tasks)

    def add_task(self, task: Task) -> None:
        if self.is_completed:
            raise ValueError("Нельзя менять завершённую контрольную точку")
        if task in self._tasks:
            raise ValueError("Задача уже привязана к этой контрольной точке")
        self._tasks.append(task)

    def complete(self, on: date) -> None:
        if self.is_completed:
            raise ValueError("Контрольная точка уже завершена")
        if not self.is_achieved:
            raise ValueError("Нельзя завершить контрольную точку: не все задачи выполнены")
        if on < self._planned_date and any(t.actual_end and t.actual_end > on for t in self._tasks):
            raise ValueError("Дата завершения противоречит датам выполнения задач")
        self._completed_date = on
