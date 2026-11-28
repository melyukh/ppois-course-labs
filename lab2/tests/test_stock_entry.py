from datetime import date

import pytest

from lab2.source.enums.MaterialCategory import MaterialCategory
from lab2.source.models.resources.Material import Material
from lab2.source.models.resources.StockEntry import StockEntry
from lab2.source.models.resources.Warehouse import Warehouse


def make_stock(quantity=10):
    material = Material("MAT-STOCK", "Кирпич", MaterialCategory.BRICK, 25)
    warehouse = Warehouse("WH-STOCK", "Основной склад", "Складская улица, 1")
    entry = StockEntry(material, warehouse, quantity)
    warehouse.add_entry(entry)
    return material, warehouse, entry


def test_stock_entry_receipt_issue_and_movement_history():
    _, warehouse, entry = make_stock(10)

    entry.receive(5, date(2026, 4, 1), "Поставка")
    entry.issue(3, date(2026, 4, 2), "Выдача бригаде")

    assert entry.quantity == 12
    assert warehouse.get_quantity(entry.material.material_id) == 12
    assert entry.movements == [
        (date(2026, 4, 1), 5.0, "Поставка"),
        (date(2026, 4, 2), -3.0, "Выдача бригаде"),
    ]


def test_stock_entry_rejects_issue_above_balance_and_zero_movements():
    _, _, entry = make_stock(4)

    with pytest.raises(ValueError):
        entry.issue(5, date(2026, 4, 1))
    with pytest.raises(ValueError):
        entry.receive(0, date(2026, 4, 1))
    with pytest.raises(ValueError):
        entry.issue(0, date(2026, 4, 1))

    assert entry.quantity == 4


def test_stock_adjustment_requires_reason_and_records_difference():
    _, _, entry = make_stock(10)
    entry.adjust(7, date(2026, 4, 3), "Инвентаризация")

    assert entry.quantity == 7
    assert entry.movements[-1] == (
        date(2026, 4, 3), -3.0, "Инвентаризация"
    )

    with pytest.raises(ValueError):
        entry.adjust(8, date(2026, 4, 4), " ")


def test_warehouse_totals_and_removal_rules():
    material, warehouse, entry = make_stock(8)

    assert warehouse.get_entries_for_material(material.material_id) == [entry]
    assert warehouse.get_total_value() == 200.0

    with pytest.raises(ValueError):
        warehouse.remove_entry(entry)

    entry.issue(8, date(2026, 4, 5), "Полная выдача")
    warehouse.remove_entry(entry)
    assert warehouse.entries == []
