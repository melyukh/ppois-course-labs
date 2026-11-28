# payment.py
from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import uuid4

from lab2.source.exceptions.PaymentsErrors import InvalidAmountError, PaymentAlreadyRefundedError  # поправь пути

if TYPE_CHECKING:
    from lab2.source.interfaces.IPayable import IPayable


class Payment:
    """Выплата получателю. После создания меняется только возвратом."""

    def __init__(
        self,
        recipient: IPayable,
        amount: float,
        paid_at: datetime,
        description: str = "",
        payment_id: str | None = None,
    ) -> None:
        if amount <= 0:
            raise InvalidAmountError("Сумма платежа должна быть больше нуля")
        self._payment_id = payment_id or uuid4().hex
        self._recipient = recipient
        self._amount = amount
        self._paid_at = paid_at
        self._description = description
        self._refunded_at: datetime | None = None
        self._refund_reason: str | None = None

    # --- чтение полей ---
    @property
    def payment_id(self) -> str:
        return self._payment_id

    @property
    def recipient(self) -> IPayable:
        return self._recipient

    @property
    def amount(self) -> float:
        return self._amount

    @property
    def paid_at(self) -> datetime:
        return self._paid_at

    @property
    def description(self) -> str:
        return self._description

    @property
    def refunded_at(self) -> datetime | None:
        return self._refunded_at

    @property
    def refund_reason(self) -> str | None:
        return self._refund_reason

    # --- вычисляемые значения ---
    @property
    def is_refunded(self) -> bool:
        return self._refunded_at is not None

    @property
    def net_amount(self) -> float:
        """Сколько реально осталось у получателя: 0 для возвращённого платежа."""
        return 0.0 if self.is_refunded else self._amount

    # --- поведение ---
    def refund(self, reason: str, at: datetime) -> None:
        if self.is_refunded:
            raise PaymentAlreadyRefundedError(
                f"Платёж {self._payment_id} уже возвращён {self._refunded_at}"
            )
        if not reason.strip():
            raise ValueError("Нужно указать причину возврата")
        if at < self._paid_at:
            raise ValueError("Возврат не может быть раньше самого платежа")
        self._refunded_at = at
        self._refund_reason = reason.strip()

    def is_within(self, start: datetime, end: datetime) -> bool:
        """Попадает ли платёж в период [start, end)."""
        return start <= self._paid_at < end