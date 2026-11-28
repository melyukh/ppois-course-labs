from __future__ import annotations

from datetime import datetime
from typing import Callable

from lab2.source.models.people.Employee import Employee
from lab2.source.enums.EmployeeRole import EmployeeRole


class Foreman(Employee):
    """Прораб: руководит бригадой сотрудников на строительном объекте."""

    def __init__(
        self,
        user_id: str,
        name: str,
        payment_account: str,
        hours_per_week: int = 40,
        clock: Callable[[], datetime] = datetime.now,
    ) -> None:
        super().__init__(
            user_id,
            name,
            EmployeeRole.FOREMAN,
            payment_account,
            hours_per_week,
            clock,
        )
        self._team: list[Employee] = []

    @property
    def team(self) -> list[Employee]:
        return list(self._team)

    @property
    def team_size(self) -> int:
        return len(self._team)

    def add_team_member(self, employee: Employee) -> None:
        if not isinstance(employee, Employee):
            raise TypeError("В бригаду можно добавить только сотрудника Employee")
        if employee is self:
            raise ValueError("Прораб не может добавить самого себя в свою бригаду")
        if employee in self._team:
            raise ValueError(f"Сотрудник {employee.name} уже состоит в бригаде")
        self._team.append(employee)

    def remove_team_member(self, employee: Employee) -> None:
        if employee not in self._team:
            raise ValueError(f"Сотрудник {employee.name} не состоит в бригаде")
        self._team.remove(employee)

    def has_team_member(self, employee: Employee) -> bool:
        return employee in self._team
