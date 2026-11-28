from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from lab2.source.models.planning.Task import Task
from lab2.source.models.planning.Crew import Crew
from lab2.source.models.planning.Milestone import Milestone

if TYPE_CHECKING:
    from lab2.source.models.construction.ConstructionSite import ConstructionSite


class Project:
    """Планирование работ, бригад и контрольных точек для строительного объекта."""

    def __init__(
        self,
        project_id: str,
        name: str,
        site: ConstructionSite,
        planned_start: date,
        planned_end: date,
    ) -> None:
        if not project_id.strip() or not name.strip():
            raise ValueError("Идентификатор и название проекта не могут быть пустыми")
        if planned_end <= planned_start:
            raise ValueError("Окончание проекта должно быть позже начала")
        self._project_id = project_id.strip()
        self._name = name.strip()
        self._site = site
        self._planned_start = planned_start
        self._planned_end = planned_end
        self._tasks: list[Task] = []
        self._crews: list[Crew] = []
        self._milestones: list[Milestone] = []

    @property
    def project_id(self) -> str:
        return self._project_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def site(self) -> ConstructionSite:
        return self._site

    @property
    def planned_start(self) -> date:
        return self._planned_start

    @property
    def planned_end(self) -> date:
        return self._planned_end

    @property
    def tasks(self) -> list[Task]:
        return list(self._tasks)

    @property
    def crews(self) -> list[Crew]:
        return list(self._crews)

    @property
    def milestones(self) -> list[Milestone]:
        return list(self._milestones)

    def add_task(self, task: Task) -> None:
        if task in self._tasks:
            raise ValueError("Задача уже добавлена в проект")
        if task.planned_start < self._planned_start or task.planned_end > self._planned_end:
            raise ValueError("Сроки задачи выходят за рамки проекта")
        self._tasks.append(task)

    def add_crew(self, crew: Crew) -> None:
        if crew in self._crews:
            raise ValueError("Бригада уже добавлена в проект")
        self._crews.append(crew)

    def add_milestone(self, milestone: Milestone) -> None:
        if milestone in self._milestones:
            raise ValueError("Контрольная точка уже добавлена в проект")
        if not self._planned_start <= milestone.planned_date <= self._planned_end:
            raise ValueError("Дата контрольной точки выходит за рамки проекта")
        self._milestones.append(milestone)

    def overdue_tasks(self, on: date) -> list[Task]:
        from lab2.source.models.planning.Task import TaskStatus
        return [
            task for task in self._tasks
            if task.status not in (TaskStatus.COMPLETED, TaskStatus.CANCELLED)
            and task.planned_end < on
        ]

    @property
    def completion_ratio(self) -> float:
        if not self._tasks:
            return 0.0
        from lab2.source.models.planning.Task import TaskStatus
        completed = sum(task.status is TaskStatus.COMPLETED for task in self._tasks)
        return completed / len(self._tasks)
