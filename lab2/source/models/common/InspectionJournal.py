from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from lab2.source.models.safety.InspectionReport import InspectionReport

if TYPE_CHECKING:
    from lab2.source.models.people.SafetyInspector import SafetyInspector
    from lab2.source.models.safety.Violation import Violation


class InspectionJournal:
    """Журнал инспекций объекта: нарушения, отчёты, дата последней проверки. Общая часть для IInspectable."""

    def __init__(self, subject_name: str, interval_days: int) -> None:
        if not subject_name.strip():
            raise ValueError("Нужно указать, что проверяется")
        if interval_days <= 0:
            raise ValueError("Интервал инспекций должен быть положительным")
        self._subject_name = subject_name.strip()
        self._interval_days = interval_days
        self._violations: list[Violation] = []
        self._history: list[InspectionReport] = []
        self._last_inspection: date | None = None

    @property
    def last_inspection_date(self) -> date | None:
        return self._last_inspection

    @property
    def inspection_interval_days(self) -> int:
        return self._interval_days

    def needs_inspection(self, today: date) -> bool:
        if self._last_inspection is None:
            return True
        return (today - self._last_inspection).days >= self._interval_days

    def conduct(self, inspector: SafetyInspector, on: date) -> InspectionReport:
        """Провести инспекцию: забрать замечания инспектора, зафиксировать их и составить отчёт."""
        if self._last_inspection is not None and on < self._last_inspection:
            raise ValueError("Дата инспекции не может быть раньше предыдущей")
        inspector.ensure_can_inspect(on)
        findings = inspector.take_findings()
        report = InspectionReport(self._subject_name, inspector, on, findings)
        self._violations.extend(findings)
        self._history.append(report)
        self._last_inspection = on
        inspector.register_report(report)
        return report

    def get_violations(self) -> list[Violation]:
        """Неустранённые нарушения."""
        return [v for v in self._violations if not v.is_resolved]

    def all_violations(self) -> list[Violation]:
        return list(self._violations)

    def blocking_violations(self) -> list[Violation]:
        return [v for v in self.get_violations() if v.severity.blocks_work]

    def overdue_violations(self, on: date) -> list[Violation]:
        return [v for v in self._violations if v.is_overdue(on)]

    def resolve_violation(self, violation: Violation, on: date) -> None:
        if not any(v is violation for v in self._violations):
            raise ValueError("Это нарушение не относится к данному объекту")
        violation.resolve(on)

    def is_compliant(self) -> bool:
        return not self.get_violations()

    def get_inspection_history(self) -> list[InspectionReport]:
        return list(self._history)
