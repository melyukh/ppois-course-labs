from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from lab2.source.enums.ApprovalStatus import ApprovalStatus
from lab2.source.enums.EmployeeRole import EmployeeRole
from lab2.source.exceptions.ApprovalError import InvalidApprovalStateError
from lab2.source.exceptions.AuthorizationError import NotAuthorizedError
from lab2.source.models.common.ApprovalFlow import ApprovalFlow

if TYPE_CHECKING:
    from lab2.source.models.construction.ConstructionSite import ConstructionSite
    from lab2.source.models.people.Employee import Employee


class Blueprint:
    """Чертёж объекта (IApprovable): версии, утверждение. Правка утверждённого чертежа сбрасывает утверждение.

    Автор не вправе утверждать собственный чертёж.
    """

    AUTHOR_ROLES = (EmployeeRole.ENGINEER, EmployeeRole.SITE_MANAGER)

    def __init__(
        self,
        blueprint_id: str,
        title: str,
        discipline: str,
        site: ConstructionSite,
        author: Employee,
        created_on: date,
    ) -> None:
        if not blueprint_id.strip() or not title.strip() or not discipline.strip():
            raise ValueError("Идентификатор, название и раздел чертежа не могут быть пустыми")
        if author.role not in self.AUTHOR_ROLES:
            raise NotAuthorizedError("Чертежи составляет только инженер или руководитель объекта")
        self._blueprint_id = blueprint_id.strip()
        self._title = title.strip()
        self._discipline = discipline.strip()
        self._site = site
        self._author = author
        self._created_on = created_on
        self._version = 1
        self._revisions: list[tuple[int, date, str]] = [(1, created_on, "Первая версия")]
        self._flow = self._new_flow()

    # --- чтение полей ---
    @property
    def blueprint_id(self) -> str:
        return self._blueprint_id

    @property
    def title(self) -> str:
        return self._title

    @property
    def discipline(self) -> str:
        return self._discipline

    @property
    def site(self) -> ConstructionSite:
        return self._site

    @property
    def author(self) -> Employee:
        return self._author

    @property
    def created_on(self) -> date:
        return self._created_on

    @property
    def version(self) -> int:
        return self._version

    @property
    def last_revised_on(self) -> date:
        return self._revisions[-1][1]

    @property
    def revisions(self) -> list[tuple[int, date, str]]:
        """История версий: (номер, дата, что изменено)."""
        return list(self._revisions)

    def days_since_last_revision(self, today: date) -> int:
        return (today - self.last_revised_on).days

    # --- версии ---
    def revise(self, note: str, on: date) -> None:
        """Выпустить новую версию. Утверждение сбрасывается, чертёж снова черновик."""
        if self._flow.status is ApprovalStatus.PENDING:
            raise InvalidApprovalStateError("Чертёж на утверждении, менять его нельзя")
        if not note.strip():
            raise ValueError("Нужно описать, что изменено")
        if on < self.last_revised_on:
            raise ValueError("Дата новой версии не может быть раньше предыдущей")
        self._version += 1
        self._revisions.append((self._version, on, note.strip()))
        self._flow = self._new_flow()

    # --- утверждение (IApprovable) ---
    @property
    def status(self) -> ApprovalStatus:
        return self._flow.status

    @property
    def approved_by(self) -> Employee | None:
        return self._flow.approved_by

    @property
    def approval_date(self) -> date | None:
        return self._flow.approval_date

    @property
    def rejection_reason(self) -> str | None:
        return self._flow.rejection_reason

    def submit_for_approval(self) -> None:
        self._flow.submit()

    def can_be_approved_by(self, employee: Employee) -> bool:
        return self._flow.can_be_approved_by(employee)

    def approve(self, by: Employee, on: date) -> None:
        self._flow.approve(by, on)

    def reject(self, by: Employee, reason: str) -> None:
        self._flow.reject(by, reason)

    def is_approved(self) -> bool:
        return self._flow.is_approved()

    @property
    def allows_construction(self) -> bool:
        """По чертежу можно строить: утверждены и чертёж, и сам объект."""
        return self.is_approved() and self._site.is_approved()

    # --- служебное ---
    def _new_flow(self) -> ApprovalFlow:
        return ApprovalFlow(self._can_approve)

    def _can_approve(self, employee: Employee) -> bool:
        return employee.role.can_approve and employee != self._author

    def __repr__(self) -> str:
        return f"Blueprint({self._blueprint_id!r}, {self._title!r}, v{self._version})"
