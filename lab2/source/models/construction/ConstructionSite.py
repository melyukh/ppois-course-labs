from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from lab2.source.models.safety.InspectionReport import InspectionReport
from lab2.source.models.safety.Violation import Violation
from lab2.source.enums.ApprovalStatus import ApprovalStatus
from lab2.source.enums.CertificateKind import CertificateKind
from lab2.source.enums.EmployeeRole import EmployeeRole
from lab2.source.enums.SiteStatus import SiteStatus
from lab2.source.exceptions.ApprovalError import InvalidApprovalStateError
from lab2.source.exceptions.AuthorizationError import NotAuthorizedError
from lab2.source.exceptions.SiteError import SiteWorkNotAllowedError

if TYPE_CHECKING:
    from lab2.source.models.people.Employee import Employee
    from lab2.source.models.people.SafetyInspector import SafetyInspector


class ConstructionSite:
    """Строительный объект: утверждается (IApprovable) и периодически проверяется (IInspectable).

    status — состояние утверждения (требование IApprovable),
    work_status — рабочее состояние объекта (идут ли работы).
    """

    def __init__(
        self,
        site_id: str,
        name: str,
        address: str,
        planned_start: date,
        planned_end: date,
        inspection_interval_days: int = 14,
    ) -> None:
        if not site_id.strip() or not name.strip() or not address.strip():
            raise ValueError("Идентификатор, название и адрес объекта не могут быть пустыми")
        if planned_end <= planned_start:
            raise ValueError("Плановое окончание должно быть позже начала")
        if inspection_interval_days <= 0:
            raise ValueError("Интервал инспекций должен быть положительным")
        self._site_id = site_id.strip()
        self._name = name.strip()
        self._address = address.strip()
        self._planned_start = planned_start
        self._planned_end = planned_end
        self._inspection_interval_days = inspection_interval_days
        self._manager: Employee | None = None
        # утверждение
        self._approval_status = ApprovalStatus.DRAFT
        self._approved_by: Employee | None = None
        self._approval_date: date | None = None
        self._rejection_reason: str | None = None
        # работы
        self._work_status = SiteStatus.PLANNED
        self._suspend_reason: str | None = None
        # инспекции
        self._violations: list[Violation] = []
        self._history: list[InspectionReport] = []
        self._last_inspection: date | None = None

    # --- чтение полей ---
    @property
    def site_id(self) -> str:
        return self._site_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def address(self) -> str:
        return self._address

    @property
    def planned_start(self) -> date:
        return self._planned_start

    @property
    def planned_end(self) -> date:
        return self._planned_end

    @property
    def manager(self) -> Employee | None:
        return self._manager

    @property
    def work_status(self) -> SiteStatus:
        return self._work_status

    @property
    def suspend_reason(self) -> str | None:
        return self._suspend_reason

    @property
    def allows_work(self) -> bool:
        """Работы разрешены: объект утверждён и находится в активной фазе."""
        return self.is_approved() and self._work_status.allows_work

    def assign_manager(self, employee: Employee) -> None:
        if employee.role is not EmployeeRole.SITE_MANAGER:
            raise ValueError("Руководителем объекта может быть только сотрудник с ролью руководителя объекта")
        self._manager = employee

    def is_overdue(self, today: date) -> bool:
        return not self._work_status.is_final and today > self._planned_end

    def days_to_planned_end(self, today: date) -> int:
        return (self._planned_end - today).days

    # --- утверждение (IApprovable) ---
    @property
    def status(self) -> ApprovalStatus:
        return self._approval_status

    @property
    def approved_by(self) -> Employee | None:
        return self._approved_by

    @property
    def approval_date(self) -> date | None:
        return self._approval_date

    @property
    def rejection_reason(self) -> str | None:
        return self._rejection_reason

    def submit_for_approval(self) -> None:
        if self._approval_status is not ApprovalStatus.DRAFT:
            raise InvalidApprovalStateError("Отправить на утверждение можно только черновик")
        self._approval_status = ApprovalStatus.PENDING

    def can_be_approved_by(self, employee: Employee) -> bool:
        return employee.role.can_approve

    def approve(self, by: Employee, on: date) -> None:
        self._check_pending()
        self._check_rights(by)
        if not by.has_valid_certificate(CertificateKind.SITE_MANAGER_LICENSE, on):
            raise NotAuthorizedError(f"У {by.name} нет действующей лицензии руководителя объекта на {on}")
        self._approval_status = ApprovalStatus.APPROVED
        self._approved_by = by
        self._approval_date = on

    def reject(self, by: Employee, reason: str) -> None:
        self._check_pending()
        self._check_rights(by)
        if not reason.strip():
            raise ValueError("Нужно указать причину отклонения")
        self._approval_status = ApprovalStatus.REJECTED
        self._approved_by = by
        self._rejection_reason = reason.strip()

    def is_approved(self) -> bool:
        return self._approval_status is ApprovalStatus.APPROVED

    # --- жизненный цикл работ ---
    def start_works(self, on: date) -> None:
        if not self.is_approved():
            raise InvalidApprovalStateError("Начинать работы можно только на утверждённом объекте")
        if self._work_status is not SiteStatus.PLANNED:
            raise SiteWorkNotAllowedError(f"Работы уже начаты или завершены: {self._work_status.value}")
        self._work_status = SiteStatus.ACTIVE

    def suspend(self, reason: str) -> None:
        if self._work_status is not SiteStatus.ACTIVE:
            raise SiteWorkNotAllowedError("Приостановить можно только идущие работы")
        if not reason.strip():
            raise ValueError("Нужно указать причину приостановки")
        self._work_status = SiteStatus.SUSPENDED
        self._suspend_reason = reason.strip()

    def resume_work(self) -> None:
        if self._work_status is not SiteStatus.SUSPENDED:
            raise SiteWorkNotAllowedError("Возобновить можно только приостановленный объект")
        if self.blocking_violations():
            raise SiteWorkNotAllowedError("Нельзя возобновить работы: есть неустранённые критические нарушения")
        self._work_status = SiteStatus.ACTIVE
        self._suspend_reason = None

    def complete_works(self, on: date) -> None:
        if self._work_status is not SiteStatus.ACTIVE:
            raise SiteWorkNotAllowedError("Завершить можно только идущие работы")
        if not self.is_compliant():
            raise SiteWorkNotAllowedError("Нельзя завершить объект с неустранёнными нарушениями")
        self._work_status = SiteStatus.COMPLETED

    # --- инспекции (IInspectable) ---
    @property
    def last_inspection_date(self) -> date | None:
        return self._last_inspection

    @property
    def inspection_interval_days(self) -> int:
        return self._inspection_interval_days

    def needs_inspection(self, today: date) -> bool:
        if self._last_inspection is None:
            return True
        return (today - self._last_inspection).days >= self._inspection_interval_days

    def inspect(self, inspector: SafetyInspector, on: date) -> InspectionReport:
        if self._work_status.is_final:
            raise SiteWorkNotAllowedError("Завершённый объект не инспектируется")
        if self._last_inspection is not None and on < self._last_inspection:
            raise ValueError("Дата инспекции не может быть раньше предыдущей")
        inspector.ensure_can_inspect(on)

        findings = inspector.take_findings()
        report = InspectionReport(self._name, inspector, on, findings)
        self._violations.extend(findings)
        self._history.append(report)
        self._last_inspection = on
        inspector.register_report(report)

        if report.requires_work_stop and self._work_status is SiteStatus.ACTIVE:
            self.suspend("Критические нарушения по результатам инспекции")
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

    # --- служебное ---
    def _check_pending(self) -> None:
        if self._approval_status is not ApprovalStatus.PENDING:
            raise InvalidApprovalStateError(
                f"Решение принимается только по объекту на утверждении, сейчас: {self._approval_status.value}"
            )

    def _check_rights(self, employee: Employee) -> None:
        if not self.can_be_approved_by(employee):
            raise NotAuthorizedError(f"{employee.name} не вправе утверждать объекты")

    def __repr__(self) -> str:
        return f"ConstructionSite({self._site_id!r}, {self._name!r}, {self._work_status.value})"