from __future__ import annotations

from uuid import uuid4

from lab2.source.enums.ExpenseCategory import ExpenseCategory
from lab2.source.enums.WorkUnit import WorkUnit
from lab2.source.exceptions.PaymentsErrors import InvalidAmountError


class EstimateItem:
    """Позиция сметы: вид работ или затрат, объём и цена за единицу. Не меняется."""

    def __init__(
        self,
        description: str,
        category: ExpenseCategory,
        unit: WorkUnit,
        quantity: float,
        unit_price: float,
        item_id: str | None = None,
    ) -> None:
        if not description.strip():
            raise ValueError("Описание позиции не может быть пустым")
        if quantity <= 0:
            raise ValueError("Объём позиции должен быть больше нуля")
        if unit_price <= 0:
            raise InvalidAmountError("Цена за единицу должна быть больше нуля")
        self._item_id = item_id or uuid4().hex
        self._description = description.strip()
        self._category = category
        self._unit = unit
        self._quantity = quantity
        self._unit_price = unit_price

    @property
    def item_id(self) -> str:
        return self._item_id

    @property
    def description(self) -> str:
        return self._description

    @property
    def category(self) -> ExpenseCategory:
        return self._category

    @property
    def unit(self) -> WorkUnit:
        return self._unit

    @property
    def quantity(self) -> float:
        return self._quantity

    @property
    def unit_price(self) -> float:
        return self._unit_price

    @property
    def total(self) -> float:
        return round(self._quantity * self._unit_price, 2)

    def total_with_markup(self, percent: float) -> float:
        """Стоимость позиции с наценкой в процентах."""
        if percent < 0:
            raise ValueError("Наценка не может быть отрицательной")
        return round(self.total * (1 + percent / 100), 2)

    def summary(self) -> str:
        return f"{self._description}: {self._quantity:g} {self._unit.symbol} × {self._unit_price:g} = {self.total:g}"
