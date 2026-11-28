from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Callable

from lab2.source.enums.ShiftType import ShiftType
from lab2.source.exceptions.PaymentsErrors import InvalidAmountError
from lab2.source.models.finance.Payment import Payment

if TYPE_CHECKING:
    from lab2.source.interfaces.IPayable import IPayable
    from lab2.source.models.people.Employee import Employee
    from lab2.source.models.reports.TimeReport import TimeReport
    from lab2.source.models.reports.WorkLog import WorkLog

# Во сколько раз смена данного типа оплачивается выше обычной
DEFAULT_MULTIPLIERS: dict[ShiftType, float] = {
    ShiftType.REGULAR: 1.0,
    ShiftType.OVERTIME: 1.5,
    ShiftType.NIGHT: 1.4,
    ShiftType.WEEKEND: 2.0,
    ShiftType.HOLIDAY: 2.0,
}


class Payroll:
    """Бухгалтерия: хранит ставки, считает оплату по отчётам о времени, начисляет, платит и возвращает.

    У сотрудника и у отчётов никаких денежных данных нет, они только у Payroll.
    """

    def __init__(
        self,
        log: WorkLog,
        multipliers: dict[ShiftType, float] | None = None,
        clock: Callable[[], datetime] = datetime.now,
    ) -> None:
        multipliers = dict(DEFAULT_MULTIPLIERS if multipliers is None else multipliers)
        missing = set(ShiftType) - set(multipliers)
        if missing:
            raise ValueError(f"Не заданы коэффициенты для: {', '.join(sorted(t.value for t in missing))}")
        if any(k <= 0 for k in multipliers.values()):
            raise ValueError("Коэффициенты должны быть положительными")
        self._log = log
        self._multipliers = multipliers
        self._clock = clock
        self._rates: dict[str, float] = {}     # user_id -> ставка за час
        self._settled: set[str] = set()        # id учтённых отчётов

    @property
    def log(self) -> WorkLog:
        return self._log

    # --- ставки и коэффициенты ---
    def set_rate(self, employee: Employee, hourly_rate: float) -> None:
        if hourly_rate <= 0:
            raise InvalidAmountError("Часовая ставка должна быть больше нуля")
        self._rates[employee.user_id] = hourly_rate

    def has_rate(self, employee: Employee) -> bool:
        return employee.user_id in self._rates

    def rate_of(self, employee: Employee) -> float:
        if employee.user_id not in self._rates:
            raise ValueError(f"Для сотрудника {employee.name} не задана ставка")
        return self._rates[employee.user_id]

    @property
    def multipliers(self) -> dict[ShiftType, float]:
        return dict(self._multipliers)

    def multiplier_for(self, shift_type: ShiftType) -> float:
        return self._multipliers[shift_type]

    # --- расчёт ---
    def report_pay(self, report: TimeReport) -> float:
        """Оплата по одному отчёту: часы × ставка × коэффициент типа смены."""
        return round(
            report.worked_hours * self.rate_of(report.employee) * self._multipliers[report.shift_type], 2
        )

    def is_settled(self, report: TimeReport) -> bool:
        return report.report_id in self._settled

    def unsettled_reports(self, employee: Employee) -> list[TimeReport]:
        return [r for r in self._log.time_reports(employee) if not self.is_settled(r)]

    def calculate(self, employee: Employee) -> float:
        """Сколько причитается за ещё не учтённые отчёты (ничего не меняет)."""
        return round(sum(self.report_pay(r) for r in self.unsettled_reports(employee)), 2)

    # --- начисление и выплаты ---
    def settle(self, employee: Employee) -> float:
        """Начислить сотруднику оплату по неучтённым отчётам и пометить их учтёнными."""
        reports = self.unsettled_reports(employee)
        amount = round(sum(self.report_pay(r) for r in reports), 2)
        if amount > 0:
            employee.register_accrual(amount)
        self._settled.update(r.report_id for r in reports)
        return amount

    def payout(self, payee: IPayable, amount: float | None = None) -> Payment:
        """Выплатить сумму (по умолчанию всю задолженность). Возвращает созданный платёж."""
        to_pay = payee.outstanding_amount if amount is None else amount
        if to_pay <= 0:
            raise InvalidAmountError("Нечего выплачивать")
        if round(to_pay, 2) > payee.outstanding_amount:
            raise InvalidAmountError(
                f"Нельзя выплатить {to_pay}: задолженность только {payee.outstanding_amount}"
            )
        payment = Payment(payee, to_pay, self._clock(), "Выплата")
        payee.receive_payment(payment)
        return payment

    def refund(self, payee: IPayable, payment: Payment, reason: str) -> None:
        """Вернуть ранее сделанный платёж получателя."""
        if payment not in payee.get_payment_history():
            raise ValueError("Этот платёж не относится к получателю")
        payment.refund(reason, self._clock())