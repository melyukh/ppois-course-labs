"""Заказ поставщику: PurchaseOrder и процесс утверждения."""
from datetime import date, datetime, timedelta

import pytest

from lab2.source.enums.ApprovalStatus import ApprovalStatus as S
from lab2.source.enums.CertificateKind import CertificateKind as K
from lab2.source.enums.EmployeeRole import EmployeeRole as R
from lab2.source.enums.MaterialCategory import MaterialCategory
from lab2.source.exceptions.ApprovalError import InvalidApprovalStateError
from lab2.source.exceptions.AuthorizationError import NotAuthorizedError
from lab2.source.models.people.Employee import Employee
from lab2.source.models.people.Supplier import Supplier
from lab2.source.models.resources.Material import Material
from lab2.source.models.resources.PurchaseOrder import PurchaseOrder
from lab2.source.models.safety.Certificate import Certificate

NOW = datetime(2026, 11, 27, 9)
D = NOW.date()


def approver(role=R.SITE_MANAGER, licensed=True):
    employee = Employee("m", "Руководитель", role, "BY1", clock=lambda: NOW)
    if licensed:
        employee.add_certificate(Certificate(K.SITE_MANAGER_LICENSE, "L1", "орг", D - timedelta(1), D + timedelta(100)))
    return employee


@pytest.fixture
def concrete():
    return Material("m1", "Бетон", MaterialCategory.CONCRETE, 100)


@pytest.fixture
def order():
    return PurchaseOrder(" o1 ", Supplier("p", "Поставщик", "BY0"), D)


@pytest.fixture
def pending(order, concrete):
    order.add_item(concrete, 2)
    order.submit_for_approval()
    return order


# ---------- создание ----------
def test_order_validation():
    supplier = Supplier("p", "Поставщик", "BY0")
    for bad_id in ("", "  "):
        with pytest.raises(ValueError):
            PurchaseOrder(bad_id, supplier, D)
    with pytest.raises(TypeError):
        PurchaseOrder("o", "не поставщик", D)
    with pytest.raises(ValueError):
        PurchaseOrder("o", supplier, D, D - timedelta(1))


def test_order_items_and_total(order, concrete):
    order.add_item(concrete, 2)                       # цена из материала
    order.add_item(concrete, 1.5, 80)                 # своя цена
    assert order.order_id == "o1" and order.status is S.DRAFT
    assert [i.total for i in order.items] == [200, 120] and order.total_amount == 320
    order.remove_item(0)
    assert order.total_amount == 120
    order.items.clear()
    assert len(order.items) == 1                      # копия


@pytest.mark.parametrize("quantity, price, error", [
    (0, None, ValueError), (-1, None, ValueError), ("1", None, TypeError), (True, None, TypeError),
    (1, -5, ValueError), (1, "5", TypeError),
])
def test_order_rejects_bad_items(order, concrete, quantity, price, error):
    with pytest.raises(error):
        order.add_item(concrete, quantity, price)
    assert order.items == []


def test_order_rejects_bad_item_operations(order, concrete):
    with pytest.raises(TypeError):
        order.add_item("не материал", 1)
    with pytest.raises(IndexError):
        order.remove_item(0)
    with pytest.raises(ValueError):
        order.set_delivery_date(D - timedelta(1))
    order.set_delivery_date(D + timedelta(3))
    assert order.delivery_date == D + timedelta(3)


# ---------- утверждение ----------
def test_order_cannot_be_submitted_empty_or_twice(order, concrete):
    with pytest.raises(InvalidApprovalStateError):
        order.submit_for_approval()
    order.add_item(concrete, 1)
    order.submit_for_approval()
    with pytest.raises(InvalidApprovalStateError):
        order.submit_for_approval()


def test_order_is_frozen_after_submit(pending, concrete):
    with pytest.raises(InvalidApprovalStateError):
        pending.add_item(concrete, 1)
    with pytest.raises(InvalidApprovalStateError):
        pending.remove_item(0)
    with pytest.raises(InvalidApprovalStateError):
        pending.set_delivery_date(D)


def test_order_approve(pending):
    manager = approver()
    assert pending.can_be_approved_by(manager) and not pending.can_be_approved_by(approver(R.WORKER, False))
    pending.approve(manager, D)
    assert pending.is_approved() and pending.approved_by is manager and pending.approval_date == D
    with pytest.raises(InvalidApprovalStateError):
        pending.approve(manager, D)                    # повторно нельзя


def test_order_approve_requires_rights(pending):
    for bad in (approver(R.WORKER, False), approver(licensed=False), approver(R.ACCOUNTANT, True)):
        with pytest.raises(NotAuthorizedError):
            pending.approve(bad, D)
    with pytest.raises(NotAuthorizedError):
        pending.approve("не сотрудник", D)
    assert pending.status is S.PENDING


def test_order_cannot_be_approved_from_draft(order):
    with pytest.raises(InvalidApprovalStateError):
        order.approve(approver(), D)
    with pytest.raises(InvalidApprovalStateError):
        order.reject(approver(), "x")


def test_order_reject(pending):
    manager = approver()
    for reason in ("", "   ", None):
        with pytest.raises(ValueError):
            pending.reject(manager, reason)
    with pytest.raises(NotAuthorizedError):
        pending.reject(approver(R.WORKER, False), "цена")
    pending.reject(manager, " дорого ")
    assert pending.status is S.REJECTED and pending.rejection_reason == "дорого" and not pending.is_approved()


def test_order_equality_and_repr(order):
    twin = PurchaseOrder("o1", Supplier("q", "Другой", "BY1"), D)
    assert order == twin and hash(order) == hash(twin) and order != PurchaseOrder("o2", order.supplier, D)
    assert repr(order).startswith("PurchaseOrder('o1', 'Поставщик'")
