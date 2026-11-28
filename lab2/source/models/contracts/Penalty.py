from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING
from uuid import uuid4

from lab2.source.enums.ExpenseCategory import ExpenseCategory
from lab2.source.exceptions.ContractsErrors import InvalidContractStateError
from lab2.source.exceptions.PaymentsErrors import InvalidAmountError
from lab2.source.models.finance.Expense import Expense

if TYPE_CHECKING:
    from lab2.source.models.contracts.Contract import Contract


class Penalty:
    """Штраф по договору (обычно за просрочку работ), который платит компания. Оплачивается или прощается."""

    def __init__(
        self,
        contract: Contract,
        reason: str,
        amount: float,
        imposed_on: date,
        penalty_id: str | None = None,
    ) -> None:
        if not reason.strip():
            raise ValueError("Нужно указать причину штрафа")
        if amount <= 0:
            raise InvalidAmountError("Сумма штрафа должна быть больше нуля")
        self._penalty_id = penalty_id or uuid4().hex
        self._contract = contract
        self._reason = reason.strip()
        self._amount = amount
        self._imposed_on = imposed_on
        self._paid_on: date | None = None
        self._waived_on: date | None = None
        self._waive_reason: str | None = None

    @property
    def penalty_id(self) -> str:
        return self._penalty_id

    @property
    def contract(self) -> Contract:
        return self._contract

    @property
    def reason(self) -> str:
        return self._reason

    @property
    def amount(self) -> float:
        return self._amount

    @property
    def imposed_on(self) -> date:
        return self._imposed_on

    @property
    def paid_on(self) -> date | None:
        return self._paid_on

    @property
    def waived_on(self) -> date | None:
        return self._waived_on

    @property
    def waive_reason(self) -> str | None:
        return self._waive_reason

    @property
    def is_paid(self) -> bool:
        return self._paid_on is not None

    @property
    def is_waived(self) -> bool:
        return self._waived_on is not None

    @property
    def is_open(self) -> bool:
        return not (self.is_paid or self.is_waived)

    @property
    def amount_due(self) -> float:
        """Сколько компания ещё должна по штрафу: 0 для оплаченного и прощённого."""
        return self._amount if self.is_open else 0.0

    def pay(self, on: date) -> None:
        self._check_open()
        if on < self._imposed_on:
            raise ValueError("Оплата штрафа не может быть раньше его наложения")
        self._paid_on = on

    def waive(self, reason: str, on: date) -> None:
        self._check_open()
        if not reason.strip():
            raise ValueError("Нужно указать причину прощения штрафа")
        if on < self._imposed_on:
            raise ValueError("Штраф нельзя простить раньше, чем он наложен")
        self._waived_on = on
        self._waive_reason = reason.strip()

    def to_expense(self) -> Expense:
        """Расход для бюджета: создаётся только по оплаченному штрафу."""
        if self._paid_on is None:
            raise InvalidContractStateError("Расход возникает только после оплаты штрафа")
        return Expense(ExpenseCategory.OTHER, self._amount, self._paid_on, f"Штраф: {self._reason}")

    def _check_open(self) -> None:
        if not self.is_open:
            raise InvalidContractStateError("Штраф уже оплачен или прощён")
