from typing import Protocol
from datetime import date
from lab2.source.enums.ApprovalStatus import ApprovalStatus

class IApprovable(Protocol):
    """Документ, допуск сотрудника, оборудования, объект, который нужно утвердить или отклонить."""

    @property
    def status(self) -> ApprovalStatus: ...

    @property
    def approved_by(self) -> Employee | None: ...

    @property
    def approval_date(self) -> date | None: ...

    @property
    def rejection_reason(self) -> str | None: ...

    def can_be_approved_by(self, employee: Employee) -> bool:
        """Есть ли у сотрудника право утверждать этот объект."""
        ...

    def approve(self, by: Employee, on: date) -> None:
        """Утвердить. Бросает исключение, если нет прав или статус не позволяет."""
        ...

    def reject(self, by: Employee, reason: str) -> None:
        """Отклонить с указанием причины."""
        ...

    def is_approved(self) -> bool: ...