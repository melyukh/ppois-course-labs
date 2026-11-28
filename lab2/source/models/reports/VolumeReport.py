from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from lab2.source.models.reports.WorkReport import WorkReport
from lab2.source.enums.WorkUnit import WorkUnit

if TYPE_CHECKING:
    from lab2.source.models.people.Employee import Employee
    from lab2.source.models.construction.Shift import Shift


class VolumeReport(WorkReport):
    """Отчёт об объёме выполненной работы: сколько сделано за смену, в какой единице."""

    def __init__(
        self,
        employee: Employee,
        shift: Shift,
        work_volume: float,
        unit: WorkUnit,
        submitted_at: datetime,
        description: str = "",
        report_id: str | None = None,
    ) -> None:
        if work_volume < 0:
            raise ValueError("Объём работы не может быть отрицательным")
        super().__init__(employee, shift, submitted_at, report_id)
        self._work_volume = work_volume
        self._unit = unit
        self._description = description.strip()

    @property
    def work_volume(self) -> float:
        return self._work_volume

    @property
    def unit(self) -> WorkUnit:
        return self._unit

    @property
    def description(self) -> str:
        return self._description

    def summary(self) -> str:
        return f"{self._employee.name}, {self.work_date}: выполнено {self._work_volume:g} {self._unit.symbol}"