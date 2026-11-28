from __future__ import annotations

from datetime import datetime
from typing import Callable

from lab2.source.models.people.Employee import Employee
from lab2.source.enums.EmployeeRole import EmployeeRole


class Engineer(Employee):
    """Инженер: сотрудник с указанной инженерной специализацией."""

    def __init__(
        self,
        user_id: str,
        name: str,
        payment_account: str,
        specialization: str,
        hours_per_week: int = 40,
        clock: Callable[[], datetime] = datetime.now,
    ) -> None:
        if not specialization.strip():
            raise ValueError("Инженерная специализация не может быть пустой")

        super().__init__(
            user_id,
            name,
            EmployeeRole.ENGINEER,
            payment_account,
            hours_per_week,
            clock,
        )
        self._specialization = specialization.strip()

    @property
    def specialization(self) -> str:
        return self._specialization

    def change_specialization(self, specialization: str) -> None:
        if not specialization.strip():
            raise ValueError("Инженерная специализация не может быть пустой")
        self._specialization = specialization.strip()

    @property
    def can_approve_documents(self) -> bool:
        return self.role.can_approve
