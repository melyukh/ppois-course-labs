from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING
from uuid import uuid4

from lab2.source.enums.InvoiceStatus import InvoiceStatus
from lab2.source.exceptions.ContractsErrors import InvalidContractStateError
from lab2.source.exceptions.PaymentsErrors import InvalidAmountError

if TYPE_CHECKING:
    from lab2.source.models.contracts.Contract import Contract


class Invoice:
    """Счёт заказчику по договору. Оплачивается частями, отменить можно только неоплаченный."""

    def __init__(
        self,
        contract: Contract,
        amount: float,
        issued_on: date,
        due_on: date,
        description: str = "",
        invoice_id: str | None = None,
    ) -> None:
        if amount <= 0:
            raise InvalidAmountError("Сумма счёта должна быть больше нуля")
        if due_on < issued_on:
            raise ValueError("Срок оплаты не может быть раньше даты выставления")
        self._invoice_id = invoice_id or uuid4().hex
        self._contract = contract
        self._amount = amount
        self._issued_on = issued_on
        self._due_on = due_on
        self._description = description.strip()
        self._payments: list[tuple[date, float]] = []
        self._cancelled_on: date | None = None
        self._cancel_reason: str | None = None

    # --- чтение полей ---
    @property
    def invoice_id(self) -> str:
        return self._invoice_id

    @property
    def contract(self) -> Contract:
        return self._contract

    @property
    def amount(self) -> float:
        return self._amount

    @property
    def issued_on(self) -> date:
        return self._issued_on

    @property
    def due_on(self) -> date:
        return self._due_on

    @property
    def description(self) -> str:
        return self._description

    @property
    def cancel_reason(self) -> str | None:
        return self._cancel_reason

    @property
    def payments(self) -> list[tuple[date, float]]:
        """История оплат: (дата, сумма)."""
        return list(self._payments)

    # --- вычисляемые значения ---
    @property
    def paid_amount(self) -> float:
        return round(sum(a for _, a in self._payments), 2)

    @property
    def balance(self) -> float:
        """Сколько ещё должен заказчик по этому счёту."""
        return 0.0 if self._cancelled_on is not None else round(self._amount - self.paid_amount, 2)

    @property
    def status(self) -> InvoiceStatus:
        if self._cancelled_on is not None:
            return InvoiceStatus.CANCELLED
        if self.balance == 0:
            return InvoiceStatus.PAID
        return InvoiceStatus.PARTIALLY_PAID if self._payments else InvoiceStatus.ISSUED

    @property
    def last_payment_date(self) -> date | None:
        return self._payments[-1][0] if self._payments else None

    def is_overdue(self, today: date) -> bool:
        return self.status.is_open and today > self._due_on

    def days_overdue(self, today: date) -> int:
        return (today - self._due_on).days if self.is_overdue(today) else 0

    # --- поведение ---
    def register_payment(self, amount: float, on: date) -> None:
        if not self.status.is_open:
            raise InvalidContractStateError(f"Счёт {self._invoice_id} закрыт: {self.status.value}")
        if amount <= 0:
            raise InvalidAmountError("Сумма оплаты должна быть больше нуля")
        if round(amount, 2) > self.balance:
            raise InvalidAmountError(f"Оплата {amount} больше остатка по счёту {self.balance}")
        if on < self._issued_on:
            raise ValueError("Оплата не может быть раньше выставления счёта")
        self._payments.append((on, amount))

    def cancel(self, reason: str, on: date) -> None:
        if self._cancelled_on is not None or self._payments:
            raise InvalidContractStateError("Отменить можно только неоплаченный и неотменённый счёт")
        if not reason.strip():
            raise ValueError("Нужно указать причину отмены")
        self._cancelled_on = on
        self._cancel_reason = reason.strip()
