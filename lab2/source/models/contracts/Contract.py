from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from lab2.source.enums.ContractStatus import ContractStatus
from lab2.source.enums.InvoiceStatus import InvoiceStatus
from lab2.source.exceptions.ContractsErrors import InvalidContractStateError
from lab2.source.exceptions.PaymentsErrors import InvalidAmountError
from lab2.source.models.contracts.Invoice import Invoice
from lab2.source.models.contracts.Penalty import Penalty

if TYPE_CHECKING:
    from lab2.source.models.construction.ConstructionSite import ConstructionSite
    from lab2.source.models.contracts.Estimate import Estimate
    from lab2.source.models.people.Customer import Customer


class Contract:
    """Договор подряда с заказчиком: цена по смете, счета, штрафы, жизненный цикл."""

    def __init__(
        self,
        contract_id: str,
        customer: Customer,
        site: ConstructionSite,
        estimate: Estimate,
        start_date: date,
        end_date: date,
        markup_percent: float = 0.0,
        prepayment_percent: float = 0.0,
        daily_penalty_percent: float = 0.1,
    ) -> None:
        if not contract_id.strip():
            raise ValueError("Идентификатор договора не может быть пустым")
        if end_date <= start_date:
            raise ValueError("Окончание договора должно быть позже начала")
        if estimate.site is not site:
            raise ValueError("Смета относится к другому объекту")
        if markup_percent < 0:
            raise ValueError("Наценка не может быть отрицательной")
        if not 0 <= prepayment_percent <= 100:
            raise ValueError("Предоплата должна быть от 0 до 100 процентов")
        if not 0 <= daily_penalty_percent <= 100:
            raise ValueError("Пени в день должны быть от 0 до 100 процентов")
        self._contract_id = contract_id.strip()
        self._customer = customer
        self._site = site
        self._estimate = estimate
        self._start_date = start_date
        self._end_date = end_date
        self._markup_percent = markup_percent
        self._prepayment_percent = prepayment_percent
        self._daily_penalty_percent = daily_penalty_percent
        self._status = ContractStatus.DRAFT
        self._signed_on: date | None = None
        self._price: float | None = None          # фиксируется при подписании
        self._closed_on: date | None = None
        self._termination_reason: str | None = None
        self._prepayment_invoiced = False
        self._invoices: list[Invoice] = []
        self._penalties: list[Penalty] = []

    # --- чтение полей ---
    @property
    def contract_id(self) -> str:
        return self._contract_id

    @property
    def customer(self) -> Customer:
        return self._customer

    @property
    def site(self) -> ConstructionSite:
        return self._site

    @property
    def estimate(self) -> Estimate:
        return self._estimate

    @property
    def start_date(self) -> date:
        return self._start_date

    @property
    def end_date(self) -> date:
        return self._end_date

    @property
    def status(self) -> ContractStatus:
        return self._status

    @property
    def signed_on(self) -> date | None:
        return self._signed_on

    @property
    def closed_on(self) -> date | None:
        return self._closed_on

    @property
    def termination_reason(self) -> str | None:
        return self._termination_reason

    @property
    def invoices(self) -> list[Invoice]:
        return list(self._invoices)

    @property
    def penalties(self) -> list[Penalty]:
        return list(self._penalties)

    # --- цена ---
    @property
    def price(self) -> float:
        """Цена договора: по смете с наценкой. После подписания зафиксирована."""
        if self._price is not None:
            return self._price
        return round(self._estimate.total * (1 + self._markup_percent / 100), 2)

    @property
    def required_prepayment(self) -> float:
        return round(self.price * self._prepayment_percent / 100, 2)

    # --- жизненный цикл ---
    def sign(self, on: date) -> None:
        if self._status is not ContractStatus.DRAFT:
            raise InvalidContractStateError("Подписать можно только черновик договора")
        if not self._estimate.is_approved():
            raise InvalidContractStateError("Договор нельзя подписать без утверждённой сметы")
        self._price = self.price
        self._signed_on = on
        self._status = ContractStatus.ACTIVE

    def complete(self, on: date) -> None:
        if self._status is not ContractStatus.ACTIVE:
            raise InvalidContractStateError("Закрыть можно только действующий договор")
        if not self.is_fully_invoiced or self.balance_due > 0:
            raise InvalidContractStateError("Нельзя закрыть договор: есть невыставленная или неоплаченная сумма")
        if any(p.is_open for p in self._penalties):
            raise InvalidContractStateError("Нельзя закрыть договор: есть неоплаченные штрафы")
        self._closed_on = on
        self._status = ContractStatus.COMPLETED

    def terminate(self, reason: str, on: date) -> None:
        """Расторгнуть договор; неоплаченные счета отменяются."""
        if self._status.is_final:
            raise InvalidContractStateError("Договор уже закрыт или расторгнут")
        if not reason.strip():
            raise ValueError("Нужно указать причину расторжения")
        for invoice in self._invoices:
            if invoice.status.is_open and not invoice.payments:
                invoice.cancel("Договор расторгнут", on)
        self._closed_on = on
        self._termination_reason = reason.strip()
        self._status = ContractStatus.TERMINATED

    # --- счета ---
    def issue_invoice(self, amount: float, issued_on: date, due_on: date, description: str = "") -> Invoice:
        if not self._status.accepts_invoices:
            raise InvalidContractStateError("Счета выставляются только по действующему договору")
        if amount <= 0:
            raise InvalidAmountError("Сумма счёта должна быть больше нуля")
        if round(amount, 2) > self.uninvoiced:
            raise InvalidAmountError(f"Счёт на {amount} больше невыставленного остатка {self.uninvoiced}")
        invoice = Invoice(self, amount, issued_on, due_on, description)
        self._invoices.append(invoice)
        return invoice

    def issue_prepayment_invoice(self, issued_on: date, due_on: date) -> Invoice:
        """Счёт на предоплату по условиям договора (один раз)."""
        if self._prepayment_invoiced:
            raise InvalidContractStateError("Счёт на предоплату уже выставлен")
        if self.required_prepayment <= 0:
            raise InvalidContractStateError("Предоплата по договору не предусмотрена")
        invoice = self.issue_invoice(self.required_prepayment, issued_on, due_on, "Предоплата")
        self._prepayment_invoiced = True
        return invoice

    @property
    def invoiced_total(self) -> float:
        return round(sum(i.amount for i in self._invoices if i.status is not InvoiceStatus.CANCELLED), 2)

    @property
    def paid_total(self) -> float:
        return round(sum(i.paid_amount for i in self._invoices), 2)

    @property
    def balance_due(self) -> float:
        """Сколько заказчик должен по выставленным счетам."""
        return round(sum(i.balance for i in self._invoices), 2)

    @property
    def uninvoiced(self) -> float:
        return round(self.price - self.invoiced_total, 2)

    @property
    def is_fully_invoiced(self) -> bool:
        return self.uninvoiced == 0

    def overdue_invoices(self, today: date) -> list[Invoice]:
        return [i for i in self._invoices if i.is_overdue(today)]

    # --- сроки и штрафы ---
    def is_overdue(self, today: date) -> bool:
        return not self._status.is_final and today > self._end_date

    def days_left(self, today: date) -> int:
        return (self._end_date - today).days

    def delay_days(self, actual_end: date) -> int:
        return max(0, (actual_end - self._end_date).days)

    def calculate_delay_penalty(self, actual_end: date) -> float:
        """Пени за просрочку: цена × процент в день × число дней."""
        return round(self.price * self._daily_penalty_percent / 100 * self.delay_days(actual_end), 2)

    def impose_penalty(self, reason: str, amount: float, on: date) -> Penalty:
        if self._status is not ContractStatus.ACTIVE:
            raise InvalidContractStateError("Штрафы накладываются только по действующему договору")
        penalty = Penalty(self, reason, amount, on)
        self._penalties.append(penalty)
        return penalty

    def impose_delay_penalty(self, actual_end: date, on: date) -> Penalty:
        if self.delay_days(actual_end) == 0:
            raise ValueError("Просрочки нет, штраф не начисляется")
        return self.impose_penalty(
            f"Просрочка {self.delay_days(actual_end)} дн.", self.calculate_delay_penalty(actual_end), on
        )

    @property
    def open_penalties_total(self) -> float:
        return round(sum(p.amount_due for p in self._penalties), 2)

    def __repr__(self) -> str:
        return f"Contract({self._contract_id!r}, {self._status.value}, {self.price:g})"
