"""Оборудование: Equipment (осмотры и сертификаты)."""
from datetime import datetime, timedelta

import pytest

from lab2.source.enums.CertificateKind import CertificateKind as K
from lab2.source.enums.ViolationSeverity import ViolationSeverity as V
from lab2.source.exceptions.AuthorizationError import NotAuthorizedError
from lab2.source.exceptions.CretificatesErrors import CertificateRevokedError, InvalidCertificatePeriodError
from lab2.source.models.people.SafetyInspector import SafetyInspector
from lab2.source.models.resources.Equipment import Equipment
from lab2.source.models.safety.Certificate import Certificate

NOW = datetime(2026, 11, 27, 9)
D = NOW.date()


def cert(kind=K.WELDING, number="C1", days=60):
    return Certificate(kind, number, "орг", D - timedelta(1), D + timedelta(days))


@pytest.fixture
def crane():
    return Equipment("eq1", "Кран", inspection_interval_days=30, clock=lambda: NOW)


@pytest.fixture
def inspector():
    result = SafetyInspector("i", "Инспектор", "BY3", clock=lambda: NOW)
    result.add_certificate(cert(K.INSPECTOR_LICENSE, "IL"))
    return result


@pytest.mark.parametrize("args, error", [
    (dict(equipment_id="", name="n"), ValueError),
    (dict(equipment_id="e", name="  "), ValueError),
    (dict(equipment_id="e", name="n", inspection_interval_days=0), ValueError),
    (dict(equipment_id="e", name="n", inspection_interval_days=-3), ValueError),
    (dict(equipment_id="e", name="n", inspection_interval_days=True), TypeError),
    (dict(equipment_id="e", name="n", inspection_interval_days=1.5), TypeError),
    (dict(equipment_id="e", name="n", description=5), TypeError),
])
def test_equipment_validation(args, error):
    with pytest.raises(error):
        Equipment(**args)


def test_equipment_inspection_flow(crane, inspector):
    assert crane.needs_inspection(D) and crane.is_compliant() and crane.last_inspection_date is None
    inspector.note_violation("трещина", V.CRITICAL, D)
    report = crane.inspect(inspector, D)
    assert report.violation_count == 1 and crane.last_inspection_date == D
    assert not crane.needs_inspection(D + timedelta(29)) and crane.needs_inspection(D + timedelta(30))
    assert not crane.is_compliant() and crane.get_inspection_history() == [report]
    crane.resolve_violation(crane.get_violations()[0], D + timedelta(1))
    assert crane.is_compliant() and len(crane.all_violations()) == 1
    with pytest.raises(ValueError):
        crane.inspect(inspector, D - timedelta(1))                   # раньше предыдущего осмотра


def test_equipment_inspection_errors(crane, inspector):
    unlicensed = SafetyInspector("i2", "Без лицензии", "BY4", clock=lambda: NOW)
    unlicensed.note_violation("x", V.MINOR, D)
    with pytest.raises(NotAuthorizedError):
        crane.inspect(unlicensed, D)
    assert len(unlicensed.pending_findings) == 1 and crane.get_inspection_history() == []
    stranger = inspector.note_violation("чужое", V.MINOR, D)
    with pytest.raises(ValueError):
        crane.resolve_violation(stranger, D)


def test_equipment_certificates(crane):
    short, long_ = cert(days=10), cert(number="C2", days=50)
    crane.add_certificate(short)
    assert crane.has_valid_certificate(K.WELDING, D) and not crane.has_valid_certificate(K.FIRST_AID, D)
    assert crane.days_until_expiry(K.WELDING, D) == 10 and crane.days_until_expiry(K.FIRST_AID, D) is None
    assert crane.get_expiring_certificates(D, 10) == [short]
    with pytest.raises(ValueError):
        crane.get_expiring_certificates(D, -1)
    crane.add_certificate(long_)
    crane.revoke_certificate(long_, "брак")
    assert crane.days_until_expiry(K.WELDING, D) == 10 and crane.get_valid_certificates(D) == [short]


def test_equipment_rejects_bad_certificates(crane):
    crane.add_certificate(cert())
    revoked = cert(number="C3")
    revoked.revoke("брак", D)
    with pytest.raises(ValueError):
        crane.add_certificate(cert(K.FIRST_AID, "C1"))               # дубль номера
    with pytest.raises(CertificateRevokedError):
        crane.add_certificate(revoked)
    with pytest.raises(InvalidCertificatePeriodError):
        crane.add_certificate(Certificate(K.WELDING, "old", "о", D - timedelta(9), D - timedelta(1)))
    with pytest.raises(TypeError):
        crane.add_certificate("не сертификат")
    with pytest.raises(ValueError):
        crane.revoke_certificate(cert(number="чужой"), "x")


def test_equipment_equality_by_id(crane):
    twin = Equipment("eq1", "Другое название")
    assert crane == twin and hash(crane) == hash(twin) and crane != Equipment("eq2", "Кран") and crane != "eq1"
