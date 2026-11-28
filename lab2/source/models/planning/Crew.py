from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lab2.source.models.people.Employee import Employee
    from lab2.source.models.people.Foreman import Foreman


class Crew:
    """Рабочая бригада: прораб и список сотрудников."""

    def __init__(self, crew_id: str, name: str, foreman: Foreman) -> None:
        if not crew_id.strip() or not name.strip():
            raise ValueError("Идентификатор и название бригады не могут быть пустыми")
        self._crew_id = crew_id.strip()
        self._name = name.strip()
        self._foreman = foreman
        self._members: list[Employee] = []
        self.add_member(foreman)

    @property
    def crew_id(self) -> str:
        return self._crew_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def foreman(self) -> Foreman:
        return self._foreman

    @property
    def members(self) -> list[Employee]:
        return list(self._members)

    @property
    def size(self) -> int:
        return len(self._members)

    def add_member(self, employee: Employee) -> None:
        if employee in self._members:
            raise ValueError(f"{employee.name} уже входит в бригаду")
        self._members.append(employee)
        if employee is not self._foreman:
            self._foreman.add_team_member(employee)

    def remove_member(self, employee: Employee) -> None:
        if employee is self._foreman:
            raise ValueError("Нельзя удалить прораба из бригады")
        if employee not in self._members:
            raise ValueError("Сотрудник не входит в эту бригаду")
        self._members.remove(employee)
        self._foreman.remove_team_member(employee)

    def contains(self, employee: Employee) -> bool:
        return employee in self._members
