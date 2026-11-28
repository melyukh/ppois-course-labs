from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from lab2.source.models.reports.TimeReport import TimeReport
from lab2.source.models.reports.VolumeReport import VolumeReport
from lab2.source.enums.WorkUnit import WorkUnit

if TYPE_CHECKING:
    from lab2.source.models.people.Employee import Employee
    from lab2.source.models.construction.Shift import Shift

# Период [начало, конец) по времени сдачи отчёта
Period = tuple[datetime, datetime]


class WorkLog:
    """Журнал отчётов: хранит сданные отчёты и считает по ним часы и выработку. Ничего не платит."""

    def __init__(self) -> None:
        self._time_reports: list[TimeReport] = []
        self._volume_reports: list[VolumeReport] = []

    # --- приём отчётов ---
    def submit_time(self, report: TimeReport) -> None:
        if any(r.report_id == report.report_id for r in self._time_reports):
            raise ValueError(f"Отчёт {report.report_id} уже принят")
        if self.time_report_for(report.shift) is not None:
            raise ValueError("По этой смене отчёт о времени уже сдан")
        self._time_reports.append(report)

    def submit_volume(self, report: VolumeReport) -> None:
        if any(r.report_id == report.report_id for r in self._volume_reports):
            raise ValueError(f"Отчёт {report.report_id} уже принят")
        self._volume_reports.append(report)

    # --- выборки ---
    def time_reports(self, employee: Employee | None = None) -> list[TimeReport]:
        return [r for r in self._time_reports if employee is None or r.employee == employee]

    def volume_reports(self, employee: Employee | None = None) -> list[VolumeReport]:
        return [r for r in self._volume_reports if employee is None or r.employee == employee]

    def time_report_for(self, shift: Shift) -> TimeReport | None:
        return next((r for r in self._time_reports if r.shift is shift), None)

    # --- итоги ---
    def total_hours(self, employee: Employee, period: Period | None = None) -> float:
        return sum(r.worked_hours for r in self.time_reports(employee) if self._in(r, period))

    def total_volume(self, employee: Employee, unit: WorkUnit, period: Period | None = None) -> float:
        return sum(
            r.work_volume for r in self.volume_reports(employee) if r.unit is unit and self._in(r, period)
        )

    def output_per_hour(self, report: VolumeReport) -> float | None:
        """Выработка по смене: объём / часы; None, если по смене нет отчёта о времени."""
        time_report = self.time_report_for(report.shift)
        return None if time_report is None else report.work_volume / time_report.worked_hours

    def average_output_per_hour(self, employee: Employee, unit: WorkUnit) -> float | None:
        """Средняя выработка в данной единице по сменам, у которых есть оба отчёта; None, если таких нет."""
        volume = 0.0
        hours_by_shift: dict[int, float] = {}
        for r in self.volume_reports(employee):
            time_report = self.time_report_for(r.shift)
            if r.unit is unit and time_report is not None:
                volume += r.work_volume
                hours_by_shift[id(r.shift)] = time_report.worked_hours
        hours = sum(hours_by_shift.values())
        return volume / hours if hours else None

    @staticmethod
    def _in(report: TimeReport | VolumeReport, period: Period | None) -> bool:
        if period is None:
            return True
        start, end = period
        if end <= start:
            raise ValueError("Конец периода должен быть позже начала")
        return report.is_within(start, end)