"""Бухгалтерия: Payroll (ставки, расчёт, начисление, выплаты, возвраты)."""
from datetime import datetime, timedelta

import pytest

from lab2.source.enums.EmployeeRole import EmployeeRole as R
from lab2.source.enums.ShiftType import ShiftType as T
from lab2.source.exceptions.PaymentsErrors import InvalidAmountError
from lab2.source.models.construction.ConstructionSite import ConstructionSite
from lab2.source.models.construction.Shift import Shift
from lab2.source.models.finance.Payment import Payment
from lab2.source.models.finance.Payroll import DEFAULT_MULTIPLIERS, Payroll
from lab2.source.models.people.Employee import Employee
from lab2.source.models.people.Supplier import Supplier
from lab2.source.models.reports.TimeReport import TimeReport
from lab2.source.models.reports.WorkLog import WorkLog

NOW = datetime(2026, 11, 27, 9)
D = NOW.date()


@pytest.fixture
def site():
    return ConstructionSite("s", "Объект", "ул. 1", D, D + timedelta(100))


@pytest.fixture
def worker():
    return Employee("w", "Рабочий", R.WORKER, "BY1", clock=lambda: NOW)


@pytest.fixture
def payroll():
    return Payroll(WorkLog(), clock=lambda: NOW)


def report(worker, site, hours=8, shift_type=T.REGULAR, day=0):
    start = NOW + timedelta(days=day)
    return TimeReport(worker, Shift(start, start + timedelta(hours=hours), site, shift_type), hours, NOW)


# ---------- создание и ставки ----------
def test_payroll_multipliers_validation():
    partial = {T.REGULAR: 1.0}
    with pytest.raises(ValueError):
        Payroll(WorkLog(), partial)                                   # не все типы смен
    with pytest.raises(ValueError):
        Payroll(WorkLog(), {**DEFAULT_MULTIPLIERS, T.NIGHT: 0})
    custom = Payroll(WorkLog(), {**DEFAULT_MULTIPLIERS, T.NIGHT: 2.0})
    assert custom.multiplier_for(T.NIGHT) == 2.0
    custom.multipliers[T.NIGHT] = 99                                  # наружу отдаётся копия
    assert custom.multiplier_for(T.NIGHT) == 2.0


def test_payroll_rates(payroll, worker):
    assert not payroll.has_rate(worker)
    with pytest.raises(ValueError):
        payroll.rate_of(worker)
    for bad in (0, -5):
        with pytest.raises(InvalidAmountError):
            payroll.set_rate(worker, bad)
    payroll.set_rate(worker, 10)
    assert payroll.has_rate(worker) and payroll.rate_of(worker) == 10 and payroll.multiplier_for(T.OVERTIME) == 1.5
    assert payroll.log is not None


# ---------- расчёт ----------
def test_payroll_report_pay_uses_multiplier(payroll, worker, site):
    payroll.set_rate(worker, 10)
    assert payroll.report_pay(report(worker, site, 4)) == 40
    assert payroll.report_pay(report(worker, site, 4, T.OVERTIME)) == 60
    assert payroll.report_pay(report(worker, site, 3, T.WEEKEND)) == 60


def test_payroll_needs_rate_when_there_are_reports(payroll, worker, site):
    assert payroll.calculate(worker) == 0 and payroll.settle(worker) == 0     # отчётов нет, ставка не нужна
    payroll.log.submit_time(report(worker, site))
    with pytest.raises(ValueError):
        payroll.calculate(worker)
    with pytest.raises(ValueError):
        payroll.settle(worker)
    assert worker.accrued_amount == 0 and len(payroll.unsettled_reports(worker)) == 1


def test_payroll_settle_is_idempotent(payroll, worker, site):
    payroll.set_rate(worker, 10)
    first, second = report(worker, site, 4), report(worker, site, 4, T.OVERTIME, day=1)
    payroll.log.submit_time(first)
    payroll.log.submit_time(second)
    assert payroll.calculate(worker) == 100 and worker.accrued_amount == 0   # calculate ничего не меняет
    assert payroll.settle(worker) == 100 and worker.accrued_amount == 100
    assert payroll.is_settled(first) and payroll.unsettled_reports(worker) == []
    assert payroll.settle(worker) == 0 and worker.accrued_amount == 100       # повторно не начисляет


# ---------- выплаты и возвраты ----------
@pytest.fixture
def owed(payroll, worker, site):
    payroll.set_rate(worker, 10)
    payroll.log.submit_time(report(worker, site, 10))
    payroll.settle(worker)                                            # долг 100
    return worker


def test_payroll_payout(payroll, owed):
    part = payroll.payout(owed, 30)
    assert part.amount == 30 and owed.outstanding_amount == 70 and part in owed.get_payment_history()
    rest = payroll.payout(owed)                                       # по умолчанию вся задолженность
    assert rest.amount == 70 and owed.outstanding_amount == 0


@pytest.mark.parametrize("amount", [0, -1, 100.01])
def test_payroll_rejects_bad_payout(payroll, owed, amount):
    with pytest.raises(InvalidAmountError):
        payroll.payout(owed, amount)
    assert owed.paid_amount == 0


def test_payroll_rejects_payout_without_debt(payroll, worker):
    with pytest.raises(InvalidAmountError):
        payroll.payout(worker)


def test_payroll_pays_any_payee(payroll):
    supplier = Supplier("p", "Поставщик", "BY0")
    supplier.register_accrual(50)
    assert payroll.payout(supplier).amount == 50 and supplier.outstanding_amount == 0


def test_payroll_refund(payroll, owed):
    payment = payroll.payout(owed, 40)
    with pytest.raises(ValueError):
        payroll.refund(owed, Payment(Supplier("q", "Другой", "B"), 5, NOW), "x")
    payroll.refund(owed, payment, "ошибка")
    assert payment.is_refunded and owed.paid_amount == 0 and owed.outstanding_amount == 100
