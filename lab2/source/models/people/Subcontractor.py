from __future__ import annotations

from datetime import date, datetime
from typing import Callable

from lab2.source.enums.CertificateKind import CertificateKind
from lab2.source.exceptions.CretificatesErrors import (
    CertificateRevokedError,
    InvalidCertificatePeriodError,
)
from lab2.source.exceptions.PaymentsErrors import InvalidAmountError
from lab2.source.models.finance.Payment import Payment
from lab2.source.models.safety.Certificate import Certificate


class Subcontractor:
    """Субподрядчик, получатель выплат и владелец сертификатов."""

    def __init__(
        self,
        user_id: str,
        name: str,
        payment_account: str,
        clock: Callable[[], datetime] = datetime.now,
    ) -> None:
        if not user_id.strip():
            raise ValueError("Идентификатор субподрядчика не может быть пустым")
        if not name.strip():
            raise ValueError("Название субподрядчика не может быть пустым")
        if not payment_account.strip():
            raise ValueError("Платёжный счёт не может быть пустым")

        self._user_id = user_id.strip()
        self._name = name.strip()
        self._payment_account = payment_account.strip()
        self._clock = clock
        self._payments: list[Payment] = []
        self._accrued = 0.0
        self._certificates: list[Certificate] = []

    # --- идентификация ---
    @property
    def user_id(self) -> str:
        return self._user_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def payment_account(self) -> str:
        return self._payment_account

    # --- состояние расчётов ---
    @property
    def accrued_amount(self) -> float:
        return round(self._accrued, 2)

    @property
    def paid_amount(self) -> float:
        """Сумма выплат с учётом возвратов."""
        return round(sum(payment.net_amount for payment in self._payments), 2)

    @property
    def outstanding_amount(self) -> float:
        return round(self._accrued - self.paid_amount, 2)

    # --- выплаты ---
    def register_accrual(self, amount: float) -> None:
        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            raise InvalidAmountError("Сумма начисления должна быть числом")
        if amount <= 0:
            raise InvalidAmountError("Сумма начисления должна быть больше нуля")
        self._accrued += float(amount)

    def receive_payment(self, payment: Payment) -> None:
        if not isinstance(payment, Payment):
            raise TypeError("Ожидается объект Payment")
        if payment.recipient is not self:
            raise ValueError("Платёж адресован другому получателю")
        if any(item.payment_id == payment.payment_id for item in self._payments):
            raise ValueError(f"Платёж {payment.payment_id} уже зарегистрирован")
        self._payments.append(payment)

    def get_payment_history(self) -> list[Payment]:
        """Возвращает копию истории платежей."""
        return list(self._payments)

    # --- сертификаты и допуски ---
    @property
    def certificates(self) -> list[Certificate]:
        """Возвращает копию списка сертификатов."""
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
            raise ValueError("Этот сертификат не относится к субподрядчику")
        certificate.revoke(reason, self._clock().date())

    def has_valid_certificate(self, kind: CertificateKind, on: date) -> bool:
        return any(
            certificate.kind is kind and certificate.is_valid_on(on)
            for certificate in self._certificates
        )

    def get_valid_certificates(self, on: date) -> list[Certificate]:
        return [
            certificate
            for certificate in self._certificates
            if certificate.is_valid_on(on)
        ]

    def get_expiring_certificates(
        self, on: date, within_days: int
    ) -> list[Certificate]:
        if within_days < 0:
            raise ValueError("Количество дней не может быть отрицательным")
        return [
            certificate
            for certificate in self._certificates
            if certificate.is_expiring_within(on, within_days)
        ]

    def days_until_expiry(self, kind: CertificateKind, on: date) -> int | None:
        """Дней до истечения самого позднего неаннулированного сертификата."""
        days = [
            certificate.days_until_expiry(on)
            for certificate in self._certificates
            if certificate.kind is kind and not certificate.is_revoked
        ]
        return max(days) if days else None

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Subcontractor) and self._user_id == other._user_id

    def __hash__(self) -> int:
        return hash((Subcontractor, self._user_id))

    def __repr__(self) -> str:
        return f"Subcontractor({self._user_id!r}, {self._name!r})"
