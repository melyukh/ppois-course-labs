from __future__ import annotations

from typing import TYPE_CHECKING

from lab2.source.models.finance.Payment import Payment

if TYPE_CHECKING:
    from lab2.source.interfaces.IPayable import IPayable


class PaymentLedger:
    """Книга получателя: начислено, полученные платежи, задолженность. Только записывает, решения принимает Payroll."""

    def __init__(self, owner: IPayable) -> None:
        self._owner = owner
        self._accrued = 0.0
        self._payments: list[Payment] = []

    @property
    def accrued_amount(self) -> float:
        return round(self._accrued, 2)

    @property
    def paid_amount(self) -> float:
        """Получено с учётом возвратов."""
        return round(sum(p.net_amount for p in self._payments), 2)

    @property
    def outstanding_amount(self) -> float:
        return round(self._accrued - self.paid_amount, 2)

    def register_accrual(self, amount: float) -> None:
        self._accrued += amount

    def receive_payment(self, payment: Payment) -> None:
        if payment.recipient is not self._owner:
            raise ValueError("Платёж адресован другому получателю")
        self._payments.append(payment)

    def get_payment_history(self) -> list[Payment]:
        return list(self._payments)
