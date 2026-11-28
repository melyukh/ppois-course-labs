from __future__ import annotations

from datetime import date, datetime
from typing import Callable

from lab2.source.models.people.Employee import Employee
from lab2.source.enums.CertificateKind import CertificateKind
from lab2.source.enums.EmployeeRole import EmployeeRole
from lab2.source.exceptions.AuthorizationError import NotAuthorizedError


class SiteManager(Employee):
    """Руководитель строительного объекта."""

    def __init__(
        self,
        user_id: str,
        name: str,
        payment_account: str,
        hours_per_week: int = 40,
        clock: Callable[[], datetime] = datetime.now,
    ) -> None:
        super().__init__(
            user_id,
            name,
            EmployeeRole.SITE_MANAGER,
            payment_account,
            hours_per_week,
            clock,
        )

    def can_manage_site(self, on: date) -> bool:
        """Есть ли у руководителя действующая лицензия руководителя объекта."""
        return (
            self.role is EmployeeRole.SITE_MANAGER
            and self.has_valid_certificate(CertificateKind.SITE_MANAGER_LICENSE, on)
        )

    def ensure_can_manage_site(self, on: date) -> None:
        if not self.can_manage_site(on):
            raise NotAuthorizedError(
                f"У руководителя {self.name} нет действующей лицензии "
                f"на управление объектом на {on}"
            )

    @property
    def can_approve_documents(self) -> bool:
        return self.role.can_approve
