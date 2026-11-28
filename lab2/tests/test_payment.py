from datetime import datetime

import pytest

from lab2.source.exceptions.PaymentsErrors import (
    InvalidAmountError,
    PaymentAlreadyRefundedError,
)
from lab2.source.models.finance.Payment import Payment


class PayeeStub:
    pass


def test_payment_properties_and_net_amount():
    payee = PayeeStub()
    paid_at = datetime(2026, 2, 1, 10)
    payment = Payment(payee, 1250.50, paid_at, "Аванс", "PAY-1")

    assert payment.payment_id == "PAY-1"
    assert payment.recipient is payee
    assert payment.amount == 1250.50
    assert payment.paid_at == paid_at
    assert payment.description == "Аванс"
    assert payment.net_amount == 1250.50
    assert not payment.is_refunded


def test_payment_refund_changes_net_amount_to_zero():
    payment = Payment(PayeeStub(), 500, datetime(2026, 2, 1, 10))
    refunded_at = datetime(2026, 2, 2, 10)
    payment.refund("Ошибочный перевод", refunded_at)

    assert payment.is_refunded
    assert payment.net_amount == 0
    assert payment.refunded_at == refunded_at
    assert payment.refund_reason == "Ошибочный перевод"


def test_payment_rejects_invalid_refunds():
    paid_at = datetime(2026, 2, 1, 10)
    payment = Payment(PayeeStub(), 500, paid_at)

    with pytest.raises(ValueError):
        payment.refund(" ", datetime(2026, 2, 2, 10))
    with pytest.raises(ValueError):
        payment.refund("Причина", datetime(2026, 1, 31, 10))

    payment.refund("Причина", datetime(2026, 2, 2, 10))
    with pytest.raises(PaymentAlreadyRefundedError):
        payment.refund("Повтор", datetime(2026, 2, 3, 10))


def test_payment_validates_amount_and_period_membership():
    with pytest.raises(InvalidAmountError):
        Payment(PayeeStub(), 0, datetime(2026, 2, 1))

    payment = Payment(PayeeStub(), 10, datetime(2026, 2, 1, 12))
    assert payment.is_within(datetime(2026, 2, 1), datetime(2026, 2, 2))
    assert not payment.is_within(datetime(2026, 2, 2), datetime(2026, 2, 3))
