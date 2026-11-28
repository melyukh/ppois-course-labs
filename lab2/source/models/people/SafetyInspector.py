from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING, Callable

from lab2.source.models.people.Employee import Employee
from lab2.source.models.safety.Violation import Violation
from lab2.source.enums.CertificateKind import CertificateKind
from lab2.source.enums.EmployeeRole import EmployeeRole
from lab2.source.enums.ViolationSeverity import ViolationSeverity
from lab2.source.exceptions.AuthorizationError import NotAuthorizedError

if TYPE_CHECKING:
    from lab2.source.models.safety.InspectionReport import InspectionReport


class SafetyInspector(Employee):
    """Инспектор по безопасности.

    Во время обхода фиксирует замечания через note_violation, затем объект
    (IInspectable.inspect) забирает их через take_findings и оформляет отчёт.
    """

    def __init__(
        self,
        user_id: str,
        name: str,
        payment_account: str,
        hours_per_week: int = 40,
        clock: Callable[[], datetime] = datetime.now,
    ) -> None:
        super().__init__(
            user_id, name, EmployeeRole.SAFETY_INSPECTOR, payment_account,
            hours_per_week, clock,
        )
        self._pending: list[Violation] = []
        self._reports: list[InspectionReport] = []

    # --- допуск ---
    def can_inspect(self, on: date) -> bool:
        return self.role.can_inspect and self.has_valid_certificate(CertificateKind.INSPECTOR_LICENSE, on)

    def ensure_can_inspect(self, on: date) -> None:
        if not self.can_inspect(on):
            raise NotAuthorizedError(f"У инспектора {self.name} нет действующей лицензии на {on}")

    # --- замечания во время обхода ---
    def note_violation(
        self,
        description: str,
        severity: ViolationSeverity,
        found_on: date,
        deadline: date | None = None,
    ) -> Violation:
        violation = Violation(description, severity, found_on, deadline)
        self._pending.append(violation)
        return violation

    @property
    def pending_findings(self) -> list[Violation]:
        return list(self._pending)

    def discard_findings(self) -> None:
        self._pending.clear()

    def take_findings(self) -> list[Violation]:
        """Отдать накопленные замечания и очистить список."""
        findings = list(self._pending)
        self._pending.clear()
        return findings

    # --- отчёты ---
    def register_report(self, report: InspectionReport) -> None:
        if report.inspector is not self:
            raise ValueError("Отчёт составлен другим инспектором")
        self._reports.append(report)

    @property
    def reports(self) -> list[InspectionReport]:
        return list(self._reports)

    @property
    def inspections_count(self) -> int:
        return len(self._reports)

    @property
    def total_violations_found(self) -> int:
        return sum(r.violation_count for r in self._reports)

    def reports_between(self, start: date, end: date) -> list[InspectionReport]:
        """Отчёты за период [start, end]."""
        return [r for r in self._reports if start <= r.inspected_on <= end]