from datetime import date

import pytest

from lab2.source.enums.EmployeeRole import EmployeeRole
from lab2.source.models.construction.ConstructionSite import ConstructionSite
from lab2.source.models.people.Employee import Employee
from lab2.source.models.people.Foreman import Foreman
from lab2.source.models.planning.Crew import Crew
from lab2.source.models.planning.Milestone import Milestone
from lab2.source.models.planning.Project import Project
from lab2.source.models.planning.Task import Task, TaskStatus


START = date(2026, 1, 1)
END = date(2026, 12, 31)


def make_site():
    return ConstructionSite("PLAN-SITE", "Плановый объект", "Адрес", START, END)


def test_project_plans_tasks_crews_and_milestones_through_completion():
    site = make_site()
    project = Project("PRJ-01", "Строительство корпуса", site, START, END)

    foundation = Task(
        "Фундамент", date(2026, 1, 10), date(2026, 2, 10),
        "Земляные работы и заливка",
    )
    walls = Task(
        "Возведение стен", date(2026, 2, 11), date(2026, 5, 1)
    )
    project.add_task(foundation)
    project.add_task(walls)

    foreman = Foreman("fm-01", "Прораб", "ACC-F")
    worker = Employee("w-01", "Рабочий", EmployeeRole.WORKER, "ACC-W")
    crew = Crew("CREW-01", "Бригада №1", foreman)
    crew.add_member(worker)
    project.add_crew(crew)

    milestone = Milestone(
        "Фундамент готов", date(2026, 2, 10), tasks=[foundation]
    )
    project.add_milestone(milestone)

    assert project.completion_ratio == 0.0
    assert crew.size == 2
    assert crew.contains(worker)
    assert project.crews == [crew]

    foundation.start(date(2026, 1, 10))
    foundation.complete(date(2026, 2, 8))
    assert milestone.is_achieved
    milestone.complete(date(2026, 2, 8))
    assert milestone.is_completed

    walls.start(date(2026, 2, 11))
    walls.complete(date(2026, 4, 20))
    assert project.completion_ratio == 1.0
    assert project.overdue_tasks(date(2026, 5, 2)) == []


def test_project_rejects_task_outside_project_dates():
    project = Project("PRJ-02", "Проект", make_site(), START, END)
    outside_task = Task(
        "Поздняя задача", date(2027, 1, 1), date(2027, 1, 5)
    )

    with pytest.raises(ValueError):
        project.add_task(outside_task)


def test_task_lifecycle_and_rescheduling_rules():
    task = Task("Монтаж", date(2026, 3, 1), date(2026, 3, 10))
    task.reschedule(date(2026, 3, 2), date(2026, 3, 12))
    task.start(date(2026, 3, 2))

    with pytest.raises(ValueError):
        task.reschedule(date(2026, 3, 3), date(2026, 3, 13))

    task.complete(date(2026, 3, 11))
    assert task.status is TaskStatus.COMPLETED
    assert task.actual_end == date(2026, 3, 11)


def test_crew_does_not_allow_removing_its_foreman():
    foreman = Foreman("fm-02", "Прораб 2", "ACC-F2")
    crew = Crew("CREW-02", "Бригада №2", foreman)

    with pytest.raises(ValueError):
        crew.remove_member(foreman)
