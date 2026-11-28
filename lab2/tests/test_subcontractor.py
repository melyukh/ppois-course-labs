"""Субподрядчик: Subcontractor (выплаты и сертификаты)."""
from datetime import datetime, timedelta

import pytest

from lab2.source.enums.CertificateKind import CertificateKind as K
from lab2.source.exceptions.CretificatesErrors import CertificateRevokedError, InvalidCertificatePeriodError
from lab2.source.exceptions.PaymentsErrors import InvalidAmountError
from lab2.source.models.finance.Payment import Payment
from lab2.source.models.people.Subcontractor import Subcontractor
from lab2.source.models.safety.Certificate import Certificate

NOW = datetime(2026, 11, 27, 9)
D = NOW.date()


@pytest.fixture
def sub():
    return Subcontractor("s1", "ООО Электро", "BY00", clock=lambda: NOW)


def cert(kind=K.ELECTRICAL_SAFETY, number="C1", days=60):
    return Certificate(kind, number, "орг", D - timedelta(1), D + timedelta(days))


@pytest.mark.parametrize("user_id, name, account", [("", "n", "a"), ("s", " ", "a"), ("s", "n", "")])
def test_subcontractor_validation(user_id, name, account):
    with pytest.raises(ValueError):
        Subcontractor(user_id, name, account)


def test_subcontractor_accrual_and_payments(sub):
    sub.register_accrual(100)
    first, second = Payment(sub, 30, NOW, "x"), Payment(sub, 20, NOW, "y")
    sub.receive_payment(first)
    sub.receive_payment(second)
    assert (sub.accrued_amount, sub.paid_amount, sub.outstanding_amount) == (100, 50, 50)
    first.refund("ошибка", NOW)
    assert sub.paid_amount == 20 and sub.outstanding_amount == 80
    sub.get_payment_history().clear()
    assert len(sub.get_payment_history()) == 2                       # наружу отдаётся копия


@pytest.mark.parametrize("amount, error", [(0, InvalidAmountError), (-5, InvalidAmountError), (True, InvalidAmountError), ("10", InvalidAmountError)])
def test_subcontractor_rejects_bad_accrual(sub, amount, error):
    with pytest.raises(error):
        sub.register_accrual(amount)
    assert sub.accrued_amount == 0


def test_subcontractor_rejects_bad_payments(sub):
    other = Subcontractor("s2", "Другой", "BY01", clock=lambda: NOW)
    payment = Payment(sub, 10, NOW, "x")
    sub.receive_payment(payment)
    with pytest.raises(ValueError):
        sub.receive_payment(payment)                                 # дубль
    with pytest.raises(ValueError):
        sub.receive_payment(Payment(other, 5, NOW))                  # чужой получатель
    with pytest.raises(TypeError):
        sub.receive_payment("не платёж")


def test_subcontractor_certificates(sub):
    short, long_ = cert(days=10), cert(number="C2", days=50)
    sub.add_certificate(short)
    assert sub.has_valid_certificate(K.ELECTRICAL_SAFETY, D) and not sub.has_valid_certificate(K.WELDING, D)
    assert sub.days_until_expiry(K.ELECTRICAL_SAFETY, D) == 10 and sub.days_until_expiry(K.WELDING, D) is None
    assert sub.get_expiring_certificates(D, 10) == [short] and sub.get_expiring_certificates(D, 9) == []
    with pytest.raises(ValueError):
        sub.get_expiring_certificates(D, -1)
    sub.add_certificate(long_)
    assert sub.days_until_expiry(K.ELECTRICAL_SAFETY, D) == 50 and len(sub.get_valid_certificates(D)) == 2
    sub.revoke_certificate(long_, "брак")
    assert sub.days_until_expiry(K.ELECTRICAL_SAFETY, D) == 10
    with pytest.raises(ValueError):
        sub.revoke_certificate(cert(number="чужой"), "x")


def test_subcontractor_rejects_bad_certificates(sub):
    sub.add_certificate(cert())
    revoked = cert(number="C3")
    revoked.revoke("брак", D)
    expired = Certificate(K.WELDING, "old", "орг", D - timedelta(9), D - timedelta(1))
    with pytest.raises(ValueError):
        sub.add_certificate(cert(K.WELDING, "C1"))                   # дубль номера
    with pytest.raises(CertificateRevokedError):
        sub.add_certificate(revoked)
    with pytest.raises(InvalidCertificatePeriodError):
        sub.add_certificate(expired)
    with pytest.raises(TypeError):
        sub.add_certificate("не сертификат")


def test_subcontractor_equality_by_id(sub):
    twin = Subcontractor("s1", "Другое название", "BY99")
    assert sub == twin and hash(sub) == hash(twin) and sub != Subcontractor("s2", "n", "a") and sub != "s1"
