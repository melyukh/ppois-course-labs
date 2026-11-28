from __future__ import annotations

from datetime import date
from uuid import uuid4

from lab2.source.models.resources.Material import Material
from lab2.source.models.resources.Warehouse import Warehouse


class StockEntry:
    """Учёт остатка конкретного материала на конкретном складе."""

    def __init__(
        self,
        material: Material,
        warehouse: Warehouse,
        quantity: float = 0,
        entry_id: str | None = None,
    ) -> None:
        if not isinstance(material, Material):
            raise TypeError("Ожидается объект Material")
        if not isinstance(warehouse, Warehouse):
            raise TypeError("Ожидается объект Warehouse")
        self._validate_quantity(quantity)

        self._entry_id = entry_id or uuid4().hex
        self._material = material
        self._warehouse = warehouse
        self._quantity = float(quantity)
        self._movements: list[tuple[date, float, str]] = []

    @property
    def entry_id(self) -> str:
        return self._entry_id

    @property
    def material(self) -> Material:
        return self._material

    @property
    def warehouse(self) -> Warehouse:
        return self._warehouse

    @property
    def quantity(self) -> float:
        return self._quantity

    @property
    def movements(self) -> list[tuple[date, float, str]]:
        return list(self._movements)

    def receive(self, quantity: float, on: date, reason: str = "") -> None:
        self._validate_positive_quantity(quantity)
        self._quantity += float(quantity)
        self._movements.append((on, float(quantity), reason.strip()))

    def issue(self, quantity: float, on: date, reason: str = "") -> None:
        self._validate_positive_quantity(quantity)
        if quantity > self._quantity:
            raise ValueError("Недостаточно материала на складе")
        self._quantity -= float(quantity)
        self._movements.append((on, -float(quantity), reason.strip()))

    def adjust(self, new_quantity: float, on: date, reason: str) -> None:
        self._validate_quantity(new_quantity)
        if not reason.strip():
            raise ValueError("Для корректировки нужно указать причину")
        difference = float(new_quantity) - self._quantity
        self._quantity = float(new_quantity)
        if difference:
            self._movements.append((on, difference, reason.strip()))

    @staticmethod
    def _validate_quantity(quantity: float) -> None:
        if isinstance(quantity, bool) or not isinstance(quantity, (int, float)):
            raise TypeError("Количество должно быть числом")
        if quantity < 0:
            raise ValueError("Количество не может быть отрицательным")

    @classmethod
    def _validate_positive_quantity(cls, quantity: float) -> None:
        cls._validate_quantity(quantity)
        if quantity == 0:
            raise ValueError("Количество должно быть больше нуля")

    def __repr__(self) -> str:
        return (
            f"StockEntry({self._entry_id!r}, {self._material.name!r}, "
            f"{self._quantity}, {self._warehouse.name!r})"
        )
