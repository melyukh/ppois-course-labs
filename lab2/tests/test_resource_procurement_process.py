from datetime import date

import pytest

from lab2.source.enums.CertificateKind import CertificateKind
from lab2.source.enums.EmployeeRole import EmployeeRole
from lab2.source.enums.MaterialCategory import MaterialCategory
from lab2.source.models.people.Employee import Employee
from lab2.source.models.people.Supplier import Supplier
from lab2.source.models.resources.Material import Material
from lab2.source.models.resources.PurchaseOrder import PurchaseOrder
from lab2.source.models.resources.StockEntry import StockEntry
from lab2.source.models.resources.Warehouse import Warehouse
from lab2.source.models.safety.Certificate import Certificate


TODAY = date(2026, 4, 1)


def make_approver():
    manager = Employee(
        "manager-01", "Олег Иванов", EmployeeRole.SITE_MANAGER, "ACC-M",
        clock=lambda: __import__("datetime").datetime(2026, 4, 1, 9),
    )
    manager.add_certificate(Certificate(
        CertificateKind.SITE_MANAGER_LICENSE,
        "SM-001",
        "Аттестационная комиссия",
        date(2025, 1, 1),
        date(2027, 1, 1),
    ))
    return manager


def make_material():
    return Material(
        material_id="MAT-CEM-01",
        name="Цемент М500",
        category=MaterialCategory.CONCRETE,
        unit_price=520.0,
        description="Портландцемент",
    )


def test_procurement_order_approval_and_receipt_into_warehouse():
    supplier = Supplier("sup-01", "ООО СтройСнаб", "SUP-ACC-01")
    material = make_material()
    order = PurchaseOrder("PO-2026-001", supplier, TODAY, date(2026, 4, 5))
    order.add_item(material, quantity=100)
    order.add_item(material, quantity=20, unit_price=500)

    assert order.total_amount == 62_000.0
    order.submit_for_approval()
    manager = make_approver()
    order.approve(manager, TODAY)

    assert order.is_approved()
    assert order.approved_by is manager
    assert order.approval_date == TODAY

    warehouse = Warehouse("WH-01", "Центральный склад", "Промзона, 1")
    stock = StockEntry(material, warehouse)
    warehouse.add_entry(stock)

    # Приёмка поставки отражается складским приходом после утверждения заказа.
    stock.receive(120, date(2026, 4, 5), "Поставка по PO-2026-001")

    assert warehouse.get_quantity(material.material_id) == 120
    assert warehouse.get_total_value() == 62_400.0
    assert stock.movements == [
        (date(2026, 4, 5), 120.0, "Поставка по PO-2026-001")
    ]


def test_purchase_order_cannot_be_submitted_without_items():
    supplier = Supplier("sup-02", "Поставщик", "SUP-ACC-02")
    order = PurchaseOrder("PO-EMPTY", supplier, TODAY)

    with pytest.raises(Exception):
        order.submit_for_approval()


def test_purchase_order_requires_authorized_certified_approver():
    supplier = Supplier("sup-03", "Поставщик", "SUP-ACC-03")
    order = PurchaseOrder("PO-003", supplier, TODAY)
    order.add_item(make_material(), 10)
    order.submit_for_approval()

    engineer_without_license = Employee(
        "eng-01", "Инженер", EmployeeRole.ENGINEER, "ACC-E"
    )
    with pytest.raises(Exception):
        order.approve(engineer_without_license, TODAY)

    worker = Employee("worker-01", "Рабочий", EmployeeRole.WORKER, "ACC-W")
    with pytest.raises(Exception):
        order.approve(worker, TODAY)


def test_stock_entry_prevents_issuing_more_than_available():
    material = make_material()
    warehouse = Warehouse("WH-02", "Склад №2", "Участок 2")
    stock = StockEntry(material, warehouse, quantity=15)
    warehouse.add_entry(stock)

    with pytest.raises(ValueError):
        stock.issue(16, TODAY, "Выдача на объект")

    assert stock.quantity == 15
    stock.issue(5, TODAY, "Выдача на объект")
    assert stock.quantity == 10
    assert warehouse.get_quantity(material.material_id) == 10


def test_warehouse_rejects_stock_entry_for_another_warehouse():
    material = make_material()
    first = Warehouse("WH-A", "Склад А", "Адрес А")
    second = Warehouse("WH-B", "Склад Б", "Адрес Б")
    entry = StockEntry(material, first)

    with pytest.raises(ValueError):
        second.add_entry(entry)
