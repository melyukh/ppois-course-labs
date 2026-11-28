from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Callable

from lab2.source.enums.ApprovalStatus import ApprovalStatus
from lab2.source.enums.CertificateKind import CertificateKind
from lab2.source.exceptions.ApprovalError import InvalidApprovalStateError
from lab2.source.exceptions.AuthorizationError import NotAuthorizedError

if TYPE_CHECKING:
    from lab2.source.models.people.Employee import Employee


class ApprovalFlow:
    """Процесс утверждения (черновик → на утверждении → утверждён/отклонён). Общая часть для IApprovable."""

    def __init__(
        self,
        can_approve: Callable[[Employee], bool],
        required_certificate: CertificateKind | None = None,
    ) -> None:
        self._can_approve = can_approve
        self._required_certificate = required_certificate
        self._status = ApprovalStatus.DRAFT
        self._approved_by: Employee | None = None
        self._approval_date: date | None = None
        self._rejection_reason: str | None = None

    @property
    def status(self) -> ApprovalStatus:
        return self._status

    @property
    def approved_by(self) -> Employee | None:
        return self._approved_by

    @property
    def approval_date(self) -> date | None:
        return self._approval_date

    @property
    def rejection_reason(self) -> str | None:
        return self._rejection_reason

    def submit(self) -> None:
        if self._status is not ApprovalStatus.DRAFT:
            raise InvalidApprovalStateError("Отправить на утверждение можно только черновик")
        self._status = ApprovalStatus.PENDING

    def can_be_approved_by(self, employee: Employee) -> bool:
        return self._can_approve(employee)

    def approve(self, by: Employee, on: date) -> None:
        self._check_decision(by)
        kind = self._required_certificate
        if kind is not None and not by.has_valid_certificate(kind, on):
            raise NotAuthorizedError(f"У {by.name} нет действующего допуска «{kind.value}» на {on}")
        self._status = ApprovalStatus.APPROVED
        self._approved_by = by
        self._approval_date = on

    def reject(self, by: Employee, reason: str) -> None:
        self._check_decision(by)
        if not reason.strip():
            raise ValueError("Нужно указать причину отклонения")
        self._status = ApprovalStatus.REJECTED
        self._approved_by = by
        self._rejection_reason = reason.strip()

    def is_approved(self) -> bool:
        return self._status is ApprovalStatus.APPROVED

    def _check_decision(self, by: Employee) -> None:
        if self._status is not ApprovalStatus.PENDING:
            raise InvalidApprovalStateError(
                f"Решение принимается только на этапе утверждения, сейчас: {self._status.value}"
            )
        if not self.can_be_approved_by(by):
            raise NotAuthorizedError(f"{by.name} не вправе утверждать")
