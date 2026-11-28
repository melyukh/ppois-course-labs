from __future__ import annotations

from datetime import datetime
from typing import Callable

from lab2.source.models.people.Employee import Employee
from lab2.source.enums.EmployeeRole import EmployeeRole


class Accountant(Employee):
    """Бухгалтер строительной компании с закреплённым участком учёта."""

    def __init__(
        self,
        user_id: str,
        name: str,
        payment_account: str,
        accounting_section: str = "общий учёт",
        hours_per_week: int = 40,
        clock: Callable[[], datetime] = datetime.now,
    ) -> None:
        if not accounting_section.strip():
            raise ValueError("Участок учёта не может быть пустым")

        super().__init__(
            user_id,
            name,
            EmployeeRole.ACCOUNTANT,
            payment_account,
            hours_per_week,
            clock,
        )
        self._accounting_section = accounting_section.strip()

    @property
    def accounting_section(self) -> str:
        return self._accounting_section

    def change_accounting_section(self, section: str) -> None:
        if not section.strip():
            raise ValueError("Участок учёта не может быть пустым")
        self._accounting_section = section.strip()
