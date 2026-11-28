from datetime import date

import pytest

from lab2.source.enums.CertificateKind import CertificateKind
from lab2.source.enums.EmployeeRole import EmployeeRole
from lab2.source.enums.ViolationSeverity import ViolationSeverity
from lab2.source.models.construction.ConstructionSite import ConstructionSite
from lab2.source.models.people.Employee import Employee
from lab2.source.models.people.SafetyInspector import SafetyInspector
from lab2.source.models.safety.Certificate import Certificate


TODAY = date(2026, 5, 10)


def add_certificate(employee, kind, number):
    employee.add_certificate(Certificate(
        kind=kind,
        number=number,
        issued_by="Аттестационная комиссия",
        issued_on=date(2025, 1, 1),
        valid_until=date(2027, 1, 1),
    ))


def approved_active_site():
    manager = Employee("mgr-01", "Руководитель", EmployeeRole.SITE_MANAGER, "ACC-M")
    add_certificate(manager, CertificateKind.SITE_MANAGER_LICENSE, "LIC-M-01")
    site = ConstructionSite(
        "SITE-01", "Жилой комплекс", "ул. Строителей, 1",
        date(2026, 1, 1), date(2026, 12, 31),
    )
    site.submit_for_approval()
    site.approve(manager, TODAY)
    site.start_works(TODAY)
    return site


def test_critical_safety_violation_suspends_work_until_resolved():
    site = approved_active_site()
    inspector = SafetyInspector("insp-01", "Инспектор", "ACC-I")
    add_certificate(inspector, CertificateKind.INSPECTOR_LICENSE, "LIC-I-01")

    violation = inspector.note_violation(
        "Отсутствует защитное ограждение",
        ViolationSeverity.CRITICAL,
        TODAY,
    )
    report = site.inspect(inspector, TODAY)

    assert report.violation_count == 1
    assert report.requires_work_stop
    assert site.get_violations() == [violation]
    assert site.blocking_violations() == [violation]
    assert site.work_status.value == "suspended"
    assert inspector.inspections_count == 1
    assert inspector.total_violations_found == 1
    assert inspector.pending_findings == []

    site.resolve_violation(violation, date(2026, 5, 11))
    assert site.is_compliant()
    site.resume_work()
    assert site.allows_work


def test_inspector_without_license_cannot_inspect_site():
    site = approved_active_site()
    inspector = SafetyInspector("insp-02", "Новый инспектор", "ACC-I2")

    with pytest.raises(Exception):
        site.inspect(inspector, TODAY)


def test_minor_violation_does_not_require_work_stop():
    site = approved_active_site()
    inspector = SafetyInspector("insp-03", "Инспектор 3", "ACC-I3")
    add_certificate(inspector, CertificateKind.INSPECTOR_LICENSE, "LIC-I-03")
    inspector.note_violation(
        "Не установлена информационная табличка",
        ViolationSeverity.MINOR,
        TODAY,
    )

    report = site.inspect(inspector, TODAY)

    assert report.is_passed
    assert not report.requires_work_stop
    assert site.work_status.value == "active"


def test_resolved_violation_is_removed_from_open_violations():
    site = approved_active_site()
    inspector = SafetyInspector("insp-04", "Инспектор 4", "ACC-I4")
    add_certificate(inspector, CertificateKind.INSPECTOR_LICENSE, "LIC-I-04")
    violation = inspector.note_violation(
        "Повреждён кабельный короб",
        ViolationSeverity.MAJOR,
        TODAY,
    )
    site.inspect(inspector, TODAY)

    site.resolve_violation(violation, date(2026, 5, 12))

    assert violation.is_resolved
    assert violation.was_resolved_in_time
    assert site.get_violations() == []
    assert site.is_compliant()
