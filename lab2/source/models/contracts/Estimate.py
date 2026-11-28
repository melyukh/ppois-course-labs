from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from lab2.source.enums.ApprovalStatus import ApprovalStatus
from lab2.source.enums.ExpenseCategory import ExpenseCategory
from lab2.source.exceptions.ApprovalError import InvalidApprovalStateError
from lab2.source.models.finance.Budget import Budget
from lab2.source.models.common.ApprovalFlow import ApprovalFlow
from lab2.source.models.contracts.EstimateItem import EstimateItem

if TYPE_CHECKING:
    from lab2.source.models.construction.ConstructionSite import ConstructionSite
    from lab2.source.models.people.Employee import Employee


class Estimate:
    """Смета на объект (IApprovable). Позиции правятся только в черновике, утверждённая смета заморожена."""

    def __init__(self, estimate_id: str, name: str, site: ConstructionSite, created_on: date) -> None:
        if not estimate_id.strip() or not name.strip():
            raise ValueError("Идентификатор и название сметы не могут быть пустыми")
        self._estimate_id = estimate_id.strip()
        self._name = name.strip()
        self._site = site
        self._created_on = created_on
        self._items: list[EstimateItem] = []
        self._flow = ApprovalFlow(lambda employee: employee.role.can_approve)

    # --- чтение полей ---
    @property
    def estimate_id(self) -> str:
        return self._estimate_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def site(self) -> ConstructionSite:
        return self._site

    @property
    def created_on(self) -> date:
        return self._created_on

    @property
    def items(self) -> list[EstimateItem]:
        return list(self._items)

    # --- позиции ---
    def add_item(self, item: EstimateItem) -> None:
        self._check_editable()
        if any(i.item_id == item.item_id for i in self._items):
            raise ValueError(f"Позиция {item.item_id} уже есть в смете")
        self._items.append(item)

    def remove_item(self, item_id: str) -> None:
        self._check_editable()
        for item in self._items:
            if item.item_id == item_id:
                self._items.remove(item)
                return
        raise ValueError(f"В смете нет позиции {item_id}")

    def items_of(self, category: ExpenseCategory) -> list[EstimateItem]:
        return [i for i in self._items if i.category is category]

    def most_expensive_item(self) -> EstimateItem | None:
        return max(self._items, key=lambda i: i.total) if self._items else None

    # --- итоги ---
    @property
    def total(self) -> float:
        return round(sum(i.total for i in self._items), 2)

    def total_by_category(self) -> dict[ExpenseCategory, float]:
        return {c: round(sum(i.total for i in self.items_of(c)), 2) for c in ExpenseCategory}

    def total_with_reserve(self, reserve_percent: float) -> float:
        """Итог с резервом на непредвиденные расходы."""
        if reserve_percent < 0:
            raise ValueError("Резерв не может быть отрицательным")
        return round(self.total * (1 + reserve_percent / 100), 2)

    def share_of(self, category: ExpenseCategory) -> float:
        """Доля статьи в общей стоимости (0..1)."""
        total = self.total
        return 0.0 if total == 0 else self.total_by_category()[category] / total

    # --- утверждение (IApprovable) ---
    @property
    def status(self) -> ApprovalStatus:
        return self._flow.status

    @property
    def approved_by(self) -> Employee | None:
        return self._flow.approved_by

    @property
    def approval_date(self) -> date | None:
        return self._flow.approval_date

    @property
    def rejection_reason(self) -> str | None:
        return self._flow.rejection_reason

    def submit_for_approval(self) -> None:
        if not self._items:
            raise ValueError("Нельзя отправить на утверждение пустую смету")
        self._flow.submit()

    def can_be_approved_by(self, employee: Employee) -> bool:
        return self._flow.can_be_approved_by(employee)

    def approve(self, by: Employee, on: date) -> None:
        self._flow.approve(by, on)

    def reject(self, by: Employee, reason: str) -> None:
        self._flow.reject(by, reason)

    def is_approved(self) -> bool:
        return self._flow.is_approved()

    # --- связь с бюджетом ---
    def to_budget(self, budget_id: str, name: str, created_on: date, reserve_percent: float = 0.0) -> Budget:
        """Бюджет по утверждённой смете: лимиты по статьям равны их стоимости плюс резерв."""
        if not self.is_approved():
            raise InvalidApprovalStateError("Бюджет создаётся только по утверждённой смете")
        limits = {
            category: round(amount * (1 + reserve_percent / 100), 2)
            for category, amount in self.total_by_category().items()
            if amount > 0
        }
        budget = Budget(budget_id, name, self._site, round(sum(limits.values()), 2), created_on)
        for category, limit in limits.items():
            budget.set_category_limit(category, limit)
        return budget

    # --- служебное ---
    def _check_editable(self) -> None:
        if self._flow.status is not ApprovalStatus.DRAFT:
            raise InvalidApprovalStateError("Позиции меняются только в черновике сметы")

    def __repr__(self) -> str:
        return f"Estimate({self._estimate_id!r}, {self._name!r}, {self.total:g})"
