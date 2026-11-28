from __future__ import annotations

from datetime import date, datetime
from typing import Callable, TYPE_CHECKING

from lab2.source.enums.CertificateKind import CertificateKind
from lab2.source.exceptions.CretificatesErrors import (
    CertificateRevokedError,
    InvalidCertificatePeriodError,
)
from lab2.source.models.safety.Certificate import Certificate
from lab2.source.models.safety.InspectionReport import InspectionReport
from lab2.source.models.safety.Violation import Violation

if TYPE_CHECKING:
    from lab2.source.models.people.SafetyInspector import SafetyInspector


class Equipment:
    """Строительное оборудование, подлежащее осмотрам и сертификации."""

    def __init__(
        self,
        equipment_id: str,
        name: str,
        inspection_interval_days: int = 30,
        description: str = "",
        clock: Callable[[], datetime] = datetime.now,
    ) -> None:
        if not isinstance(equipment_id, str) or not equipment_id.strip():
            raise ValueError("Идентификатор оборудования не может быть пустым")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Название оборудования не может быть пустым")
        if isinstance(inspection_interval_days, bool) or not isinstance(inspection_interval_days, int):
            raise TypeError("Интервал осмотра должен быть целым числом")
        if inspection_interval_days <= 0:
            raise ValueError("Интервал осмотра должен быть положительным")
        if not isinstance(description, str):
            raise TypeError("Описание должно быть строкой")

        self._equipment_id = equipment_id.strip()
        self._name = name.strip()
        self._description = description.strip()
        self._inspection_interval_days = inspection_interval_days
        self._clock = clock
        self._certificates: list[Certificate] = []
        self._violations: list[Violation] = []
        self._inspection_history: list[InspectionReport] = []
        self._last_inspection_date: date | None = None

    @property
    def equipment_id(self) -> str:
        return self._equipment_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def description(self) -> str:
        return self._description

    # --- IInspectable ---
    @property
    def last_inspection_date(self) -> date | None:
        return self._last_inspection_date

    @property
    def inspection_interval_days(self) -> int:
        return self._inspection_interval_days

    def needs_inspection(self, today: date) -> bool:
        if self._last_inspection_date is None:
            return True
        return (today - self._last_inspection_date).days >= self._inspection_interval_days

    def inspect(self, inspector: SafetyInspector, on: date) -> InspectionReport:
        if self._last_inspection_date is not None and on < self._last_inspection_date:
            raise ValueError("Дата осмотра не может быть раньше предыдущего осмотра")
        inspector.ensure_can_inspect(on)
        findings = inspector.take_findings()
        report = InspectionReport(self._name, inspector, on, findings)
        self._violations.extend(findings)
        self._inspection_history.append(report)
        self._last_inspection_date = on
        inspector.register_report(report)
        return report

    def get_violations(self) -> list[Violation]:
        return [violation for violation in self._violations if not violation.is_resolved]

    def all_violations(self) -> list[Violation]:
        return list(self._violations)

    def resolve_violation(self, violation: Violation, on: date) -> None:
        if not any(item is violation for item in self._violations):
            raise ValueError("Это нарушение не относится к данному оборудованию")
        violation.resolve(on)

    def is_compliant(self) -> bool:
        return not self.get_violations()

    def get_inspection_history(self) -> list[InspectionReport]:
        return list(self._inspection_history)

    # --- ICertifiable ---
    @property
    def certificates(self) -> list[Certificate]:
        return list(self._certificates)

    def add_certificate(self, certificate: Certificate) -> None:
        if not isinstance(certificate, Certificate):
            raise TypeError("Ожидается объект Certificate")
        today = self._clock().date()
        if certificate.is_revoked:
            raise CertificateRevokedError(
                f"Сертификат {certificate.number} аннулирован"
            )
        if certificate.is_expired_on(today):
            raise InvalidCertificatePeriodError(
                f"Сертификат {certificate.number} уже истёк"
            )
        if any(item.number == certificate.number for item in self._certificates):
            raise ValueError(f"Сертификат {certificate.number} уже добавлен")
        self._certificates.append(certificate)

    def revoke_certificate(self, certificate: Certificate, reason: str) -> None:
        if not any(item is certificate for item in self._certificates):
            raise ValueError("Этот сертификат не относится к данному оборудованию")
        certificate.revoke(reason, self._clock().date())

    def has_valid_certificate(self, kind: CertificateKind, on: date) -> bool:
        return any(
            item.kind is kind and item.is_valid_on(on)
            for item in self._certificates
        )

    def get_valid_certificates(self, on: date) -> list[Certificate]:
        return [item for item in self._certificates if item.is_valid_on(on)]

    def get_expiring_certificates(self, on: date, within_days: int) -> list[Certificate]:
        if within_days < 0:
            raise ValueError("Количество дней не может быть отрицательным")
        return [
            item for item in self._certificates
            if item.is_expiring_within(on, within_days)
        ]

    def days_until_expiry(self, kind: CertificateKind, on: date) -> int | None:
        days = [
            item.days_until_expiry(on)
            for item in self._certificates
            if item.kind is kind and not item.is_revoked
        ]
        return max(days) if days else None

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Equipment) and self._equipment_id == other._equipment_id

    def __hash__(self) -> int:
        return hash((Equipment, self._equipment_id))

    def __repr__(self) -> str:
        return f"Equipment({self._equipment_id!r}, {self._name!r})"
