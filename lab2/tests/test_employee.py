"""Сотрудник: Employee (расписание, смены, отчёты, выплаты, сертификаты)."""
from datetime import datetime, timedelta

import pytest

from lab2.source.enums.CertificateKind import CertificateKind as K
from lab2.source.enums.EmployeeRole import EmployeeRole as R
from lab2.source.enums.ShiftStatus import ShiftStatus
from lab2.source.enums.WorkUnit import WorkUnit as U
from lab2.source.exceptions.AuthorizationError import NotAuthorizedError
from lab2.source.exceptions.CretificatesErrors import CertificateRevokedError, InvalidCertificatePeriodError
from lab2.source.exceptions.SchedulesErrors import ShiftConflictError, ShiftNotFoundError
from lab2.source.exceptions.ShiftsErrors import InvalidShiftStateError
from lab2.source.exceptions.SiteError import SiteWorkNotAllowedError
from lab2.source.models.construction.ConstructionSite import ConstructionSite
from lab2.source.models.construction.Shift import Shift
from lab2.source.models.finance.Payment import Payment
from lab2.source.models.people.Employee import Employee
from lab2.source.models.reports.TimeReport import TimeReport
from lab2.source.models.reports.VolumeReport import VolumeReport
from lab2.source.models.safety.Certificate import Certificate

NOW = datetime(2026, 11, 27, 9)     # пятница
D = NOW.date()


def cert(kind=K.SAFETY_BRIEFING, number="C1", days=60):
    return Certificate(kind, number, "орг", D - timedelta(1), D + timedelta(days))


@pytest.fixture
def now():
    """Управляемое время: now[0] = ... двигает часы сотрудника."""
    return [NOW]


@pytest.fixture
def worker(now):
    employee = Employee("w1", "Рабочий", R.WORKER, "BY1", clock=lambda: now[0])
    employee.add_certificate(cert())
    return employee


@pytest.fixture
def site():
    manager = Employee("m", "Руководитель", R.SITE_MANAGER, "BY2", clock=lambda: NOW)
    manager.add_certificate(cert(K.SITE_MANAGER_LICENSE, "L1"))
    result = ConstructionSite("s", "Объект", "ул. 1", D, D + timedelta(100))
    result.submit_for_approval()
    result.approve(manager, D)
    result.start_works(D)
    return result


def planned(site, day=0, hour=9, hours=8):
    start = NOW.replace(hour=hour) + timedelta(days=day)
    return Shift(start, start + timedelta(hours=hours), site)


def work(worker, now, site, day=0, hours=8):
    """Полный цикл: запланировать, начать, завершить. Возвращает смену."""
    shift = planned(site, day, hours=hours)
    worker.add_shift(shift)
    now[0] = shift.start
    worker.start_shift(shift)
    now[0] = shift.start + timedelta(hours=hours)
    worker.complete_shift(shift)
    return shift


# ---------- создание ----------
@pytest.mark.parametrize("args", [
    dict(user_id="", name="n", payment_account="a"),
    dict(user_id="e", name=" ", payment_account="a"),
    dict(user_id="e", name="n", payment_account=""),
    dict(user_id="e", name="n", payment_account="a", hours_per_week=0),
    dict(user_id="e", name="n", payment_account="a", hours_per_week=81),
])
def test_employee_validation(args):
    with pytest.raises(ValueError):
        Employee(role=R.WORKER, **args)


def test_employee_equality_and_repr(worker):
    twin = Employee("w1", "Другое имя", R.ENGINEER, "BY9")
    assert worker == twin and hash(worker) == hash(twin) and worker != "w1"
    assert repr(worker) == "Employee('w1', 'Рабочий', worker)"


# ---------- выплаты ----------
def test_employee_payments(worker):
    worker.register_accrual(100)
    payment = Payment(worker, 40, NOW)
    worker.receive_payment(payment)
    assert (worker.accrued_amount, worker.paid_amount, worker.outstanding_amount) == (100, 40, 60)
    payment.refund("ошибка", NOW)
    assert worker.paid_amount == 0 and worker.outstanding_amount == 100
    worker.get_payment_history().clear()
    assert len(worker.get_payment_history()) == 1
    with pytest.raises(ValueError):
        worker.receive_payment(Payment(Employee("x", "Чужой", R.WORKER, "B"), 5, NOW))


# ---------- расписание ----------
def test_add_shift_rules(worker, site):
    shift = planned(site)
    worker.add_shift(shift)
    assert worker.shifts == [shift] and not worker.has_conflict(shift)
    with pytest.raises(ValueError):
        worker.add_shift(shift)                                       # уже в расписании
    with pytest.raises(ShiftConflictError):
        worker.add_shift(planned(site, hour=12))                      # пересечение
    assert worker.has_conflict(planned(site, hour=12))
    cancelled = planned(site, day=2)
    cancelled.cancel("отмена")
    with pytest.raises(InvalidShiftStateError):
        worker.add_shift(cancelled)                                   # финальная смена


def test_remove_and_cancel_shift(worker, site, now):
    shift = planned(site)
    with pytest.raises(ShiftNotFoundError):
        worker.remove_shift(shift)
    worker.add_shift(shift)
    worker.remove_shift(shift)
    assert worker.shifts == []
    worker.add_shift(shift)
    worker.cancel_shift(shift)
    assert shift.status is ShiftStatus.CANCELLED and shift.cancel_reason == "Отменена сотрудником"
    with pytest.raises(InvalidShiftStateError):
        worker.remove_shift(shift)                                    # убрать можно только запланированную


def test_start_shift_requires_active_site_and_briefing(worker, site, now):
    stranger = planned(site)
    with pytest.raises(ShiftNotFoundError):
        worker.start_shift(stranger)
    shift = planned(site)
    worker.add_shift(shift)
    site.suspend("ветер")
    with pytest.raises(SiteWorkNotAllowedError):
        worker.start_shift(shift)
    site.resume_work()
    now[0] = NOW + timedelta(days=200)                                # инструктаж истёк
    with pytest.raises(NotAuthorizedError):
        worker.start_shift(shift)
    assert shift.status is ShiftStatus.PLANNED


def test_shift_flow_produces_reports(worker, site, now):
    shift = work(worker, now, site, hours=6)
    assert shift.status is ShiftStatus.COMPLETED
    report = worker.report_volume(shift, 30, U.SQUARE_METERS, "кладка")
    assert isinstance(report, VolumeReport) and report.work_volume == 30 and report.description == "кладка"
    other = planned(site, day=1)
    worker.add_shift(other)
    with pytest.raises(InvalidShiftStateError):
        worker.report_volume(other, 1, U.PIECES)                      # смена не завершена
    now[0] = other.start
    worker.start_shift(other)
    now[0] = other.start + timedelta(hours=4)
    result = worker.complete_shift(other)
    assert isinstance(result, TimeReport) and result.worked_hours == 4 and result.employee is worker


# ---------- часы и доступность ----------
def test_worked_and_overpaid_hours(site, now):
    worker = Employee("w", "Рабочий", R.WORKER, "BY1", hours_per_week=10, clock=lambda: now[0])
    worker.add_certificate(cert())
    work(worker, now, site, day=0)                    # пт, 8 ч
    work(worker, now, site, day=1)                    # сб, 8 ч, та же неделя
    work(worker, now, site, day=7)                    # следующая неделя, 8 ч
    period = (NOW - timedelta(1), NOW + timedelta(10))
    assert worker.worked_hours(period) == 24
    assert worker.overpayed_hours(period) == 6        # (16-10) + max(0, 8-10)
    assert worker.worked_hours((NOW - timedelta(1), NOW + timedelta(1))) == 8   # только пятница
    for method in (worker.worked_hours, worker.overpayed_hours, worker.is_available):
        with pytest.raises(ValueError):
            method((NOW, NOW))


def test_is_available(worker, site):
    shift = planned(site)                              # 9:00-17:00
    worker.add_shift(shift)
    assert not worker.is_available((shift.start + timedelta(hours=1), shift.end + timedelta(hours=1)))
    assert worker.is_available((shift.end, shift.end + timedelta(hours=2)))   # граница не пересекается
    shift.cancel("отмена")
    assert worker.is_available((shift.start, shift.end))


# ---------- сертификаты ----------
def test_employee_certificate_rules(worker):
    revoked = cert(number="R")
    revoked.revoke("брак", D)
    with pytest.raises(CertificateRevokedError):
        worker.add_certificate(revoked)
    with pytest.raises(InvalidCertificatePeriodError):
        worker.add_certificate(Certificate(K.WELDING, "old", "о", D - timedelta(9), D - timedelta(1)))
    with pytest.raises(ValueError):
        worker.add_certificate(cert(K.WELDING, "C1"))                 # дубль номера
    with pytest.raises(ValueError):
        worker.revoke_certificate(cert(number="чужой"), "x")


def test_employee_certificate_queries(worker):
    long_ = cert(K.SAFETY_BRIEFING, "C2", days=90)
    worker.add_certificate(long_)
    assert worker.days_until_expiry(K.SAFETY_BRIEFING, D) == 90 and worker.days_until_expiry(K.WELDING, D) is None
    assert worker.has_valid_certificate(K.SAFETY_BRIEFING, D) and not worker.has_valid_certificate(K.WELDING, D)
    assert len(worker.get_valid_certificates(D)) == 2 and worker.get_expiring_certificates(D, 60) != []
    worker.revoke_certificate(long_, "брак")
    assert worker.days_until_expiry(K.SAFETY_BRIEFING, D) == 60
    assert len(worker.certificates) == 2
