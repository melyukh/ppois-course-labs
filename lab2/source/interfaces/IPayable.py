from typing import Protocol, List
from lab2.source.models.finance.Payment import Payment

class IPayable(Protocol):
    """Получатель выплат: кому и сколько должны."""

    # --- идентификация ---
    @property
    def name(self) -> str: ...

    @property
    def user_id(self) -> str: ...

    @property
    def payment_account(self) -> str: ...

    # --- состояние расчётов (только чтение) ---
    @property
    def accrued_amount(self) -> float:
        """Сколько начислено всего."""
        ...

    @property
    def paid_amount(self) -> float:
        """Сколько выплачено всего."""
        ...

    @property
    def outstanding_amount(self) -> float:
        """Задолженность: начислено минус выплачено."""
        ...

    # --- поведение ---
    def receive_payment(self, payment: Payment) -> None:
        """Добавляет в историю платеж или изменяет статус платежа"""
        ...

    def register_accrual(self, amount: float) -> None:
        """Увеличивает начисленное"""
        ...

    def get_payment_history(self) -> List[Payment]:
        """Вернуть копию списка платежей (не сам внутренний список)."""
        ...
