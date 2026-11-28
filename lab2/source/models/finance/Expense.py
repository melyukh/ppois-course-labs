from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING
from uuid import uuid4

from lab2.source.enums.ExpenseCategory import ExpenseCategory
from lab2.source.exceptions.PaymentsErrors import InvalidAmountError

if TYPE_CHECKING:
    from lab2.source.models.finance.Payment import Payment


class Expense:
    """Один расход по объекту. После создания меняется только отменой."""

    def __init__(
        self,
        category: ExpenseCategory,
        amount: float,
        incurred_on: date,
        description: str = "",
        document_ref: str = "",
        payment: Payment | None = None,
        expense_id: str | None = None,
    ) -> None:
        if amount <= 0:
            raise InvalidAmountError("Сумма расхода должна быть больше нуля")
        self._expense_id = expense_id or uuid4().hex
        self._category = category
        self._amount = amount
        self._incurred_on = incurred_on
        self._description = description.strip()
        self._document_ref = document_ref.strip()
        self._payment = payment
        self._cancelled_on: date | None = None
        self._cancel_reason: str | None = None

    @classmethod
    def from_payment(cls, payment: Payment, category: ExpenseCategory, document_ref: str = "") -> Expense:
        """Расход, порождённый выплатой: сумма, дата и описание берутся из платежа."""
        paid_at: datetime = payment.paid_at
        return cls(category, payment.amount, paid_at.date(), payment.description, document_ref, payment)

    # --- чтение полей ---
    @property
    def expense_id(self) -> str:
        return self._expense_id

    @property
    def category(self) -> ExpenseCategory:
        return self._category

    @property
    def amount(self) -> float:
        return self._amount

    @property
    def incurred_on(self) -> date:
        return self._incurred_on

    @property
    def description(self) -> str:
        return self._description

    @property
    def document_ref(self) -> str:
        return self._document_ref

    @property
    def payment(self) -> Payment | None:
        return self._payment

    @property
    def cancelled_on(self) -> date | None:
        return self._cancelled_on

    @property
    def cancel_reason(self) -> str | None:
        return self._cancel_reason

    # --- вычисляемые значения ---
    @property
    def is_cancelled(self) -> bool:
        return self._cancelled_on is not None

    @property
    def net_amount(self) -> float:
        """Сколько расход реально весит в бюджете: 0 для отменённого."""
        return 0.0 if self.is_cancelled else self._amount

    @property
    def is_documented(self) -> bool:
        return bool(self._document_ref)

    @property
    def is_linked_to_payment(self) -> bool:
        return self._payment is not None

    # --- поведение ---
    def cancel(self, reason: str, on: date) -> None:
        if self.is_cancelled:
            raise ValueError(f"Расход {self._expense_id} уже отменён {self._cancelled_on}")
        if not reason.strip():
            raise ValueError("Нужно указать причину отмены")
        if on < self._incurred_on:
            raise ValueError("Нельзя отменить расход раньше, чем он возник")
        self._cancelled_on = on
        self._cancel_reason = reason.strip()

    def is_within(self, start: date, end: date) -> bool:
        """Попадает ли расход в период [start, end] (границы включены)."""
        return start <= self._incurred_on <= end
