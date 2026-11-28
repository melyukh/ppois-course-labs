"""Поставщик: Supplier (начисления и выплаты)."""
from datetime import datetime

import pytest

from lab2.source.exceptions.PaymentsErrors import InvalidAmountError
from lab2.source.models.finance.Payment import Payment
from lab2.source.models.people.Supplier import Supplier

NOW = datetime(2026, 11, 27, 9)


@pytest.fixture
def supplier():
    return Supplier("p1", "ООО Бетон", "BY00")


@pytest.mark.parametrize("user_id, name, account", [("", "n", "a"), (" ", "n", "a"), ("p", "", "a"), ("p", "n", "  ")])
def test_supplier_validation(user_id, name, account):
    with pytest.raises(ValueError):
        Supplier(user_id, name, account)


def test_supplier_strips_values():
    s = Supplier(" p1 ", " Бетон ", " BY00 ")
    assert (s.user_id, s.name, s.payment_account) == ("p1", "Бетон", "BY00")


def test_supplier_balances_with_refund(supplier):
    supplier.register_accrual(100)
    first, second = Payment(supplier, 30, NOW), Payment(supplier, 20, NOW)
    supplier.receive_payment(first)
    supplier.receive_payment(second)
    assert (supplier.accrued_amount, supplier.paid_amount, supplier.outstanding_amount) == (100, 50, 50)
    first.refund("ошибка", NOW)
    assert supplier.paid_amount == 20 and supplier.outstanding_amount == 80
    supplier.get_payment_history().clear()
    assert len(supplier.get_payment_history()) == 2                  # копия


@pytest.mark.parametrize("amount", [0, -1, True, "5", None])
def test_supplier_rejects_bad_accrual(supplier, amount):
    with pytest.raises(InvalidAmountError):
        supplier.register_accrual(amount)
    assert supplier.accrued_amount == 0


def test_supplier_rejects_bad_payments(supplier):
    other = Supplier("p2", "Другой", "BY01")
    payment = Payment(supplier, 10, NOW)
    supplier.receive_payment(payment)
    with pytest.raises(ValueError):
        supplier.receive_payment(payment)                            # дубль
    with pytest.raises(ValueError):
        supplier.receive_payment(Payment(other, 5, NOW))             # чужой получатель
    with pytest.raises(TypeError):
        supplier.receive_payment("не платёж")


def test_supplier_equality_and_repr(supplier):
    twin = Supplier("p1", "Другое имя", "BY99")
    assert supplier == twin and hash(supplier) == hash(twin) and len({supplier, twin}) == 1
    assert supplier != Supplier("p2", "ООО Бетон", "BY00") and supplier != "p1"
    assert repr(supplier) == "Supplier('p1', 'ООО Бетон')"
