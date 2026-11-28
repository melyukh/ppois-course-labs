from datetime import date, datetime

import pytest

from lab2.source.enums.EmployeeRole import EmployeeRole
from lab2.source.enums.ShiftType import ShiftType
from lab2.source.models.finance.Payroll import Payroll
from lab2.source.models.people.Employee import Employee
from lab2.source.models.reports.TimeReport import TimeReport
from lab2.source.models.reports.WorkLog import WorkLog
from lab2.source.exceptions.PaymentsErrors import InvalidAmountError


def make_employee():
    return Employee(
        user_id="emp-pay-01",
        name="Анна Смирнова",
        role=EmployeeRole.ENGINEER,
        payment_account="BANK-001",
        clock=lambda: datetime(2026, 3, 10, 18, 0),
    )


def make_time_report(employee, shift_type=ShiftType.REGULAR, hours=8.0):
    # Для расчёта Payroll важны поля отчёта; смена здесь нужна как источник типа смены.
    class ShiftStub:
        def __init__(self, kind):
            self.shift_type = kind
            self.date = date(2026, 3, 10)

    return TimeReport(
        employee=employee,
        shift=ShiftStub(shift_type),
        worked_hours=hours,
        submitted_at=datetime(2026, 3, 10, 18, 0),
    )


def test_department_payroll_calculates_accrues_and_pays_employee():
    employee = make_employee()
    log = WorkLog()
    payroll = Payroll(log, clock=lambda: datetime(2026, 3, 15, 12, 0))
    payroll.set_rate(employee, 25.0)

    report = make_time_report(employee, ShiftType.REGULAR, 8)
    log.submit_time(report)

    assert payroll.calculate(employee) == 200.0
    assert employee.accrued_amount == 0.0

    assert payroll.settle(employee) == 200.0
    assert employee.accrued_amount == 200.0
    assert payroll.is_settled(report)
    assert payroll.calculate(employee) == 0.0

    payment = payroll.payout(employee)
    assert payment.amount == 200.0
    assert employee.paid_amount == 200.0
    assert employee.outstanding_amount == 0.0
    assert payment in employee.get_payment_history()


def test_payroll_applies_shift_type_multiplier():
    employee = make_employee()
    log = WorkLog()
    payroll = Payroll(log)
    payroll.set_rate(employee, 20.0)

    overtime_report = make_time_report(employee, ShiftType.OVERTIME, 3)
    night_report = make_time_report(employee, ShiftType.NIGHT, 2)

    assert payroll.report_pay(overtime_report) == 90.0
    assert payroll.report_pay(night_report) == 56.0


def test_payroll_does_not_settle_same_report_twice():
    employee = make_employee()
    log = WorkLog()
    payroll = Payroll(log)
    payroll.set_rate(employee, 30.0)
    report = make_time_report(employee, hours=5)
    log.submit_time(report)

    assert payroll.settle(employee) == 150.0
    assert payroll.settle(employee) == 0.0
    assert employee.accrued_amount == 150.0


def test_payroll_rejects_missing_rate_and_invalid_payout():
    employee = make_employee()
    payroll = Payroll(WorkLog())

    with pytest.raises(Exception):
        payroll.payout(employee)

    payroll.set_rate(employee, 10.0)
    employee.register_accrual(50.0)
    with pytest.raises(Exception):
        payroll.payout(employee, 60.0)


def test_refund_reduces_net_paid_amount_and_restores_outstanding_balance():
    employee = make_employee()
    payroll = Payroll(
        WorkLog(),
        clock=lambda: datetime(2026, 3, 15, 12, 0),
    )
    employee.register_accrual(120.0)
    payment = payroll.payout(employee, 70.0)

    assert employee.paid_amount == 70.0
    payroll.refund(employee, payment, "Ошибочная выплата")

    assert payment.is_refunded
    assert payment.net_amount == 0.0
    assert employee.paid_amount == 0.0
    assert employee.outstanding_amount == 120.0
