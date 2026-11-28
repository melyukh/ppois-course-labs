from datetime import date

import pytest

from lab2.source.enums.CertificateKind import CertificateKind
from lab2.source.exceptions.CretificatesErrors import (
    CertificateRevokedError,
    InvalidCertificatePeriodError,
)
from lab2.source.models.safety.Certificate import Certificate


def make_certificate():
    return Certificate(
        kind=CertificateKind.WORK_AT_HEIGHT,
        number="WAH-001",
        issued_by="Учебный центр",
        issued_on=date(2026, 1, 1),
        valid_until=date(2026, 12, 31),
    )


def test_certificate_properties_and_validity_boundaries():
    certificate = make_certificate()

    assert certificate.kind is CertificateKind.WORK_AT_HEIGHT
    assert certificate.number == "WAH-001"
    assert certificate.is_valid_on(date(2026, 1, 1))
    assert certificate.is_valid_on(date(2026, 12, 31))
    assert not certificate.is_valid_on(date(2025, 12, 31))
    assert not certificate.is_valid_on(date(2027, 1, 1))
    assert certificate.days_until_expiry(date(2026, 12, 1)) == 30


def test_certificate_expiration_window():
    certificate = make_certificate()

    assert certificate.is_expiring_within(date(2026, 12, 20), 11)
    assert not certificate.is_expiring_within(date(2026, 12, 1), 10)
    assert not certificate.is_expiring_within(date(2027, 1, 1), 30)


def test_certificate_can_be_renewed_only_to_later_date():
    certificate = make_certificate()
    certificate.renew(date(2027, 12, 31))

    assert certificate.valid_until == date(2027, 12, 31)
    assert certificate.renewals_count == 1

    with pytest.raises(InvalidCertificatePeriodError):
        certificate.renew(date(2027, 12, 31))


def test_revoked_certificate_is_invalid_from_revocation_date():
    certificate = make_certificate()
    certificate.revoke("Нарушение требований", date(2026, 6, 1))

    assert certificate.is_revoked
    assert certificate.revocation_reason == "Нарушение требований"
    assert certificate.is_valid_on(date(2026, 5, 31))
    assert not certificate.is_valid_on(date(2026, 6, 1))

    with pytest.raises(CertificateRevokedError):
        certificate.renew(date(2027, 12, 31))


def test_certificate_rejects_invalid_period_and_empty_revocation_reason():
    with pytest.raises(InvalidCertificatePeriodError):
        Certificate(
            CertificateKind.FIRST_AID, "FA-2", "Центр",
            date(2026, 1, 1), date(2026, 1, 1),
        )

    certificate = make_certificate()
    with pytest.raises(ValueError):
        certificate.revoke("  ", date(2026, 2, 1))
