from __future__ import annotations

from datetime import date, datetime
from typing import Callable

from lab2.source.enums.CertificateKind import CertificateKind
from lab2.source.exceptions.CretificatesErrors import CertificateRevokedError, InvalidCertificatePeriodError
from lab2.source.models.safety.Certificate import Certificate


class CertificateBook:
    """Реестр сертификатов владельца. Общая часть для ICertifiable."""

    def __init__(self, clock: Callable[[], datetime] = datetime.now) -> None:
        self._clock = clock
        self._certificates: list[Certificate] = []

    @property
    def certificates(self) -> list[Certificate]:
        return list(self._certificates)

    def add_certificate(self, certificate: Certificate) -> None:
        today = self._clock().date()
        if certificate.is_revoked:
            raise CertificateRevokedError(f"Сертификат {certificate.number} аннулирован")
        if certificate.is_expired_on(today):
            raise InvalidCertificatePeriodError(f"Сертификат {certificate.number} уже истёк")
        if any(c.number == certificate.number for c in self._certificates):
            raise ValueError(f"Сертификат {certificate.number} уже добавлен")
        self._certificates.append(certificate)

    def revoke_certificate(self, certificate: Certificate, reason: str) -> None:
        if certificate not in self._certificates:
            raise ValueError("Этот сертификат не относится к владельцу")
        certificate.revoke(reason, self._clock().date())

    def has_valid_certificate(self, kind: CertificateKind, on: date) -> bool:
        return any(c.kind is kind and c.is_valid_on(on) for c in self._certificates)

    def get_valid_certificates(self, on: date) -> list[Certificate]:
        return [c for c in self._certificates if c.is_valid_on(on)]

    def get_expiring_certificates(self, on: date, within_days: int) -> list[Certificate]:
        return [c for c in self._certificates if c.is_expiring_within(on, within_days)]

    def days_until_expiry(self, kind: CertificateKind, on: date) -> int | None:
        """Дней до истечения самого позднего неаннулированного сертификата вида; None, если такого нет."""
        days = [c.days_until_expiry(on) for c in self._certificates if c.kind is kind and not c.is_revoked]
        return max(days) if days else None
