from __future__ import annotations

from lab2.source.models.finance.Payment import Payment
from lab2.source.exceptions.PaymentsErrors import InvalidAmountError


class Supplier:
    """Поставщик и получатель выплат от строительной компании."""

    def __init__(
        self,
        user_id: str,
        name: str,
        payment_account: str,
    ) -> None:
        if not user_id.strip():
            raise ValueError("Идентификатор поставщика не может быть пустым")
        if not name.strip():
            raise ValueError("Название поставщика не может быть пустым")
        if not payment_account.strip():
            raise ValueError("Платёжный счёт не может быть пустым")

        self._user_id = user_id.strip()
        self._name = name.strip()
        self._payment_account = payment_account.strip()
        self._payments: list[Payment] = []
        self._accrued = 0.0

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

    # --- поведение ---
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

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Supplier) and self._user_id == other._user_id

    def __hash__(self) -> int:
        return hash((Supplier, self._user_id))

    def __repr__(self) -> str:
        return f"Supplier({self._user_id!r}, {self._name!r})"
