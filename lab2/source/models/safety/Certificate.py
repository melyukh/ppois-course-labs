# certificate.py
from __future__ import annotations

from datetime import date

from lab2.source.enums.CertificateKind import CertificateKind
from lab2.source.exceptions.CretificatesErrors \
    import CertificateRevokedError, InvalidCertificatePeriodError


class Certificate:
    """Сертификат, допуск или лицензия со сроком действия."""

    def __init__(
        self,
        kind: CertificateKind,
        number: str,
        issued_by: str,
        issued_on: date,
        valid_until: date,
    ) -> None:
        if not number.strip():
            raise ValueError("Номер сертификата не может быть пустым")
        if valid_until <= issued_on:
            raise InvalidCertificatePeriodError("Срок действия должен заканчиваться после выдачи")
        self._kind = kind
        self._number = number.strip()
        self._issued_by = issued_by
        self._issued_on = issued_on
        self._valid_until = valid_until
        self._revoked_on: date | None = None
        self._revocation_reason: str | None = None
        self._renewals_count = 0

    # --- чтение полей ---
    @property
    def kind(self) -> CertificateKind:
        return self._kind

    @property
    def number(self) -> str:
        return self._number

    @property
    def issued_by(self) -> str:
        return self._issued_by

    @property
    def issued_on(self) -> date:
        return self._issued_on

    @property
    def valid_until(self) -> date:
        return self._valid_until

    @property
    def revoked_on(self) -> date | None:
        return self._revoked_on

    @property
    def revocation_reason(self) -> str | None:
        return self._revocation_reason

    @property
    def renewals_count(self) -> int:
        return self._renewals_count

    @property
    def is_revoked(self) -> bool:
        return self._revoked_on is not None

    # --- проверки ---
    def is_valid_on(self, on: date) -> bool:
        if on < self._issued_on or on > self._valid_until:
            return False
        return self._revoked_on is None or on < self._revoked_on

    def is_expired_on(self, on: date) -> bool:
        return on > self._valid_until

    def days_until_expiry(self, on: date) -> int:
        """Дней до окончания срока (отрицательное, если уже истёк)."""
        return (self._valid_until - on).days

    def is_expiring_within(self, on: date, days: int) -> bool:
        return self.is_valid_on(on) and 0 <= self.days_until_expiry(on) <= days

    # --- поведение ---
    def revoke(self, reason: str, on: date) -> None:
        if self.is_revoked:
            raise CertificateRevokedError(f"Сертификат {self._number} уже аннулирован")
        if not reason.strip():
            raise ValueError("Нужно указать причину аннулирования")
        if on < self._issued_on:
            raise InvalidCertificatePeriodError("Нельзя аннулировать сертификат до его выдачи")
        self._revoked_on = on
        self._revocation_reason = reason.strip()

    def renew(self, new_valid_until: date) -> None:
        if self.is_revoked:
            raise CertificateRevokedError("Аннулированный сертификат продлить нельзя")
        if new_valid_until <= self._valid_until:
            raise InvalidCertificatePeriodError("Новый срок должен быть позже текущего")
        self._valid_until = new_valid_until
        self._renewals_count += 1