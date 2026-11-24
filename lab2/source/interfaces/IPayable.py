from typing import Protocol, List
from lab2.source.dataclasses.Payment import Payment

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
    def calculate_payment(self) -> float:
        """Сумма к выплате по условиям конкретного получателя."""
        ...

    def accrue_amount(self, amount: float) -> None:
        """Начислить сумму. При некорректной сумме бросает исключение."""
        ...

    def pay(self, amount: float) -> None:
        """Выплатить сумму. Нельзя платить больше задолженности."""
        ...

    def get_payment_history(self) -> List[Payment]:
        """Вернуть копию списка платежей (не сам внутренний список)."""
        ...
