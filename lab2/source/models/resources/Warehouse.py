from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lab2.source.models.resources.StockEntry import StockEntry


class Warehouse:
    """Склад строительной компании, хранящий записи об остатках материалов."""

    def __init__(self, warehouse_id: str, name: str, address: str) -> None:
        if not isinstance(warehouse_id, str) or not warehouse_id.strip():
            raise ValueError("Идентификатор склада не может быть пустым")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Название склада не может быть пустым")
        if not isinstance(address, str) or not address.strip():
            raise ValueError("Адрес склада не может быть пустым")

        self._warehouse_id = warehouse_id.strip()
        self._name = name.strip()
        self._address = address.strip()
        self._entries: list[StockEntry] = []

    @property
    def warehouse_id(self) -> str:
        return self._warehouse_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def address(self) -> str:
        return self._address

    @property
    def entries(self) -> list[StockEntry]:
        return list(self._entries)

    def add_entry(self, entry: StockEntry) -> None:
        from lab2.source.models.resources.StockEntry import StockEntry

        if not isinstance(entry, StockEntry):
            raise TypeError("Ожидается объект StockEntry")
        if entry.warehouse is not self:
            raise ValueError("Запись об остатке относится к другому складу")
        if any(item is entry for item in self._entries):
            raise ValueError("Эта запись уже добавлена на склад")
        self._entries.append(entry)

    def remove_entry(self, entry: StockEntry) -> None:
        if not any(item is entry for item in self._entries):
            raise ValueError("Такой записи нет на складе")
        if entry.quantity != 0:
            raise ValueError("Нельзя удалить запись с ненулевым остатком")
        self._entries.remove(entry)

    def get_entries_for_material(self, material_id: str) -> list[StockEntry]:
        return [
            entry for entry in self._entries
            if entry.material.material_id == material_id
        ]

    def get_quantity(self, material_id: str) -> float:
        return sum(
            entry.quantity for entry in self._entries
            if entry.material.material_id == material_id
        )

    def get_total_value(self) -> float:
        return round(
            sum(entry.quantity * entry.material.unit_price for entry in self._entries),
            2,
        )

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Warehouse) and self._warehouse_id == other._warehouse_id

    def __hash__(self) -> int:
        return hash((Warehouse, self._warehouse_id))

    def __repr__(self) -> str:
        return f"Warehouse({self._warehouse_id!r}, {self._name!r})"
