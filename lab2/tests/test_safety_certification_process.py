from datetime import date, datetime

import pytest

from lab2.source.enums.CertificateKind import CertificateKind
from lab2.source.enums.EmployeeRole import EmployeeRole
from lab2.source.models.people.Employee import Employee
from lab2.source.models.safety.Certificate import Certificate
from lab2.source.models.safety.SafetyTraining import SafetyTraining


TODAY = date(2026, 1, 15)


@pytest.fixture
def employee():
    return Employee(
        user_id="emp-001",
        name="Иван Петров",
        role=EmployeeRole.ENGINEER,
        payment_account="ACC-001",
        clock=lambda: datetime(2026, 1, 15, 9, 0),
    )


def test_successful_training_issues_certificate_and_registers_it(employee):
    training = SafetyTraining(
        employee=employee,
        training_name="Охрана труда",
        certificate_kind=CertificateKind.SAFETY_BRIEFING,
        trainer_name="Учебный центр",
        completed_on=TODAY,
        valid_until=date(2027, 1, 15),
    )

    certificate = training.issue_certificate()

    assert certificate in employee.certificates
    assert certificate is training.certificate
    assert certificate.kind is CertificateKind.SAFETY_BRIEFING
    assert certificate.issued_on == TODAY
    assert certificate.valid_until == date(2027, 1, 15)
    assert employee.has_valid_certificate(CertificateKind.SAFETY_BRIEFING, TODAY)


def test_failed_training_does_not_issue_certificate(employee):
    training = SafetyTraining(
        employee=employee,
        training_name="Работы на высоте",
        certificate_kind=CertificateKind.WORK_AT_HEIGHT,
        trainer_name="Учебный центр",
        completed_on=TODAY,
        valid_until=date(2027, 1, 15),
        passed=False,
    )

    assert not training.is_valid_on(TODAY)
    with pytest.raises(ValueError):
        training.issue_certificate()
    assert employee.certificates == []
    assert training.certificate is None


def test_certificate_expiration_and_revocation(employee):
    certificate = Certificate(
        kind=CertificateKind.ELECTRICAL_SAFETY,
        number="ES-100",
        issued_by="Учебный центр",
        issued_on=date(2025, 1, 1),
        valid_until=date(2026, 1, 31),
    )
    employee.add_certificate(certificate)

    assert employee.has_valid_certificate(
        CertificateKind.ELECTRICAL_SAFETY, date(2026, 1, 31)
    )
    assert certificate.is_expiring_within(TODAY, 20)

    employee.revoke_certificate(certificate, "Нарушение требований")
    assert certificate.is_revoked
    assert not employee.has_valid_certificate(
        CertificateKind.ELECTRICAL_SAFETY, TODAY
    )


def test_employee_rejects_duplicate_certificate_number(employee):
    first = Certificate(
        CertificateKind.FIRST_AID, "FA-1", "Центр", date(2025, 1, 1), date(2027, 1, 1)
    )
    second = Certificate(
        CertificateKind.WORK_AT_HEIGHT, "FA-1", "Центр", date(2025, 1, 1), date(2027, 1, 1)
    )
    employee.add_certificate(first)

    with pytest.raises(ValueError):
        employee.add_certificate(second)


def test_training_rejects_invalid_period_and_empty_names(employee):
    with pytest.raises(ValueError):
        SafetyTraining(
            employee, "", CertificateKind.SAFETY_BRIEFING, "Центр",
            TODAY, date(2027, 1, 1)
        )
    with pytest.raises(ValueError):
        SafetyTraining(
            employee, "Охрана труда", CertificateKind.SAFETY_BRIEFING, "Центр",
            TODAY, TODAY
        )
