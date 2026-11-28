from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from lab2.source.models.reports.WorkReport import WorkReport
from lab2.source.enums.ShiftType import ShiftType

if TYPE_CHECKING:
    from lab2.source.models.people import Employee
    from lab2.source.models.construction.Shift import Shift


class TimeReport(WorkReport):
    """Отчёт об отработанном времени: кто и сколько часов отработал. Основа для расчёта оплаты."""

    def __init__(
        self,
        employee: Employee,
        shift: Shift,
        worked_hours: float,
        submitted_at: datetime,
        report_id: str | None = None,
    ) -> None:
        if worked_hours <= 0:
            raise ValueError("Отработанные часы должны быть больше нуля")
        super().__init__(employee, shift, submitted_at, report_id)
        self._worked_hours = worked_hours

    @property
    def worked_hours(self) -> float:
        return self._worked_hours

    @property
    def is_overtime(self) -> bool:
        return self.shift_type is ShiftType.OVERTIME

    def summary(self) -> str:
        return f"{self._employee.name}, {self.work_date}: отработано {self._worked_hours:g} ч"