from datetime import date, datetime

import pytest

from lab2.source.enums.CertificateKind import CertificateKind
from lab2.source.enums.EmployeeRole import EmployeeRole
from lab2.source.enums.ShiftType import ShiftType
from lab2.source.models.construction.ConstructionSite import ConstructionSite
from lab2.source.models.construction.Shift import Shift
from lab2.source.models.people.Employee import Employee
from lab2.source.models.reports.WorkLog import WorkLog
from lab2.source.models.safety.Certificate import Certificate


class MutableClock:
    def __init__(self, value):
        self.value = value

    def __call__(self):
        return self.value


def test_employee_shift_work_report_and_worklog_process():
    clock = MutableClock(datetime(2026, 6, 1, 8, 0))
    employee = Employee(
        "worker-01", "Павел Орлов", EmployeeRole.WORKER, "ACC-W",
        clock=clock,
    )
    employee.add_certificate(Certificate(
        CertificateKind.SAFETY_BRIEFING,
        "SB-001",
        "Учебный центр",
        date(2026, 1, 1),
        date(2026, 12, 31),
    ))

    manager = Employee("mgr-06", "Руководитель", EmployeeRole.SITE_MANAGER, "ACC-M")
    manager.add_certificate(Certificate(
        CertificateKind.SITE_MANAGER_LICENSE,
        "SM-006",
        "Комиссия",
        date(2026, 1, 1),
        date(2026, 12, 31),
    ))
    site = ConstructionSite(
        "SITE-06", "Объект №6", "Адрес объекта",
        date(2026, 1, 1), date(2026, 12, 31),
    )
    site.submit_for_approval()
    site.approve(manager, date(2026, 6, 1))
    site.start_works(date(2026, 6, 1))

    shift = Shift(
        datetime(2026, 6, 1, 8, 0),
        datetime(2026, 6, 1, 17, 0),
        site,
        ShiftType.REGULAR,
    )
    employee.add_shift(shift)
    employee.start_shift(shift)

    clock.value = datetime(2026, 6, 1, 16, 0)
    time_report = employee.complete_shift(shift)

    assert shift.worked_hours == 8.0
    assert time_report.worked_hours == 8.0
    assert employee.worked_hours((
        datetime(2026, 6, 1, 0, 0),
        datetime(2026, 6, 2, 0, 0),
    )) == 8.0

    log = WorkLog()
    log.submit_time(time_report)
    assert log.time_report_for(shift) is time_report
    assert log.total_hours(employee) == 8.0


def test_employee_cannot_start_shift_without_safety_briefing():
    clock = MutableClock(datetime(2026, 6, 2, 8, 0))
    employee = Employee(
        "worker-02", "Мария", EmployeeRole.WORKER, "ACC-W2",
        clock=clock,
    )
    manager = Employee("mgr-02", "Руководитель", EmployeeRole.SITE_MANAGER, "ACC-M2")
    manager.add_certificate(Certificate(
        CertificateKind.SITE_MANAGER_LICENSE, "SM-002", "Комиссия",
        date(2026, 1, 1), date(2026, 12, 31),
    ))
    site = ConstructionSite(
        "SITE-02", "Объект №2", "Адрес",
        date(2026, 1, 1), date(2026, 12, 31),
    )
    site.submit_for_approval()
    site.approve(manager, date(2026, 6, 2))
    site.start_works(date(2026, 6, 2))
    shift = Shift(
        datetime(2026, 6, 2, 8), datetime(2026, 6, 2, 17), site
    )
    employee.add_shift(shift)

    with pytest.raises(Exception):
        employee.start_shift(shift)


def test_employee_rejects_overlapping_shifts():
    employee = Employee("worker-03", "Сотрудник", EmployeeRole.WORKER, "ACC-W3")
    site = ConstructionSite(
        "SITE-03", "Объект №3", "Адрес",
        date(2026, 1, 1), date(2026, 12, 31),
    )
    first = Shift(datetime(2026, 6, 3, 8), datetime(2026, 6, 3, 16), site)
    second = Shift(datetime(2026, 6, 3, 15), datetime(2026, 6, 3, 18), site)

    employee.add_shift(first)
    with pytest.raises(Exception):
        employee.add_shift(second)
