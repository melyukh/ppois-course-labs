from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date, datetime
from typing import TYPE_CHECKING
from uuid import uuid4

from lab2.source.enums.ShiftType import ShiftType

if TYPE_CHECKING:
    from lab2.source.models.people.Employee import Employee
    from lab2.source.models.construction.Shift import Shift


class WorkReport(ABC):
    """Общая часть отчётов сотрудника о смене: кто, по какой смене и когда сдал. Не меняется.

    Конкретные отчёты: TimeReport (сколько отработано) и VolumeReport (сколько сделано).
    """

    def __init__(
        self,
        employee: Employee,
        shift: Shift,
        submitted_at: datetime,
        report_id: str | None = None,
    ) -> None:
        self._report_id = report_id or uuid4().hex
        self._employee = employee
        self._shift = shift
        self._submitted_at = submitted_at

    @property
    def report_id(self) -> str:
        return self._report_id

    @property
    def employee(self) -> Employee:
        return self._employee

    @property
    def shift(self) -> Shift:
        return self._shift

    @property
    def submitted_at(self) -> datetime:
        return self._submitted_at

    @property
    def work_date(self) -> date:
        return self._shift.date

    @property
    def shift_type(self) -> ShiftType:
        return self._shift.shift_type

    def is_within(self, start: datetime, end: datetime) -> bool:
        """Сдан ли отчёт в период [start, end)."""
        return start <= self._submitted_at < end

    @abstractmethod
    def summary(self) -> str:
        """Краткое описание отчёта одной строкой."""