from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from lab2.source.enums.ExpenseCategory import ExpenseCategory
from lab2.source.exceptions.PaymentsErrors import InvalidAmountError
from lab2.source.models.finance.Expense import Expense

if TYPE_CHECKING:
    from lab2.source.models.construction.ConstructionSite import ConstructionSite


class Budget:
    """Бюджет объекта: общий лимит, лимиты по статьям и учёт расходов. Превышение не запрещает расход, а видно в показателях."""

    def __init__(
        self,
        budget_id: str,
        name: str,
        site: ConstructionSite,
        planned_total: float,
        created_on: date,
    ) -> None:
        if not budget_id.strip() or not name.strip():
            raise ValueError("Идентификатор и название бюджета не могут быть пустыми")
        if planned_total <= 0:
            raise InvalidAmountError("Плановый бюджет должен быть больше нуля")
        self._budget_id = budget_id.strip()
        self._name = name.strip()
        self._site = site
        self._planned_total = planned_total
        self._created_on = created_on
        self._limits: dict[ExpenseCategory, float] = {}
        self._expenses: list[Expense] = []
        self._revisions: list[tuple[date, float, float, str]] = []   # (дата, было, стало, причина)

    # --- чтение полей ---
    @property
    def budget_id(self) -> str:
        return self._budget_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def site(self) -> ConstructionSite:
        return self._site

    @property
    def planned_total(self) -> float:
        return self._planned_total

    @property
    def created_on(self) -> date:
        return self._created_on

    @property
    def expenses(self) -> list[Expense]:
        return list(self._expenses)

    @property
    def revisions(self) -> list[tuple[date, float, float, str]]:
        return list(self._revisions)

    # --- лимиты ---
    def set_category_limit(self, category: ExpenseCategory, amount: float) -> None:
        if amount <= 0:
            raise InvalidAmountError("Лимит статьи должен быть больше нуля")
        others = sum(v for k, v in self._limits.items() if k is not category)
        if others + amount > self._planned_total:
            raise ValueError("Сумма лимитов по статьям не может превышать общий бюджет")
        self._limits[category] = amount

    def category_limit(self, category: ExpenseCategory) -> float | None:
        return self._limits.get(category)

    def revise_total(self, new_total: float, reason: str, on: date) -> None:
        """Пересмотреть общий бюджет; общий лимит не может стать меньше суммы лимитов по статьям."""
        if new_total <= 0:
            raise InvalidAmountError("Плановый бюджет должен быть больше нуля")
        if not reason.strip():
            raise ValueError("Нужно указать причину пересмотра")
        if new_total < sum(self._limits.values()):
            raise ValueError("Новый бюджет меньше суммы лимитов по статьям")
        self._revisions.append((on, self._planned_total, new_total, reason.strip()))
        self._planned_total = new_total

    # --- расходы ---
    def add_expense(self, expense: Expense) -> None:
        if expense.is_cancelled:
            raise ValueError("Нельзя добавить уже отменённый расход")
        if any(e.expense_id == expense.expense_id for e in self._expenses):
            raise ValueError(f"Расход {expense.expense_id} уже добавлен")
        self._expenses.append(expense)

    def expenses_of(self, category: ExpenseCategory) -> list[Expense]:
        return [e for e in self._expenses if e.category is category]

    def expenses_between(self, start: date, end: date) -> list[Expense]:
        if end < start:
            raise ValueError("Конец периода не может быть раньше начала")
        return [e for e in self._expenses if e.is_within(start, end)]

    def largest_expense(self) -> Expense | None:
        active = [e for e in self._expenses if not e.is_cancelled]
        return max(active, key=lambda e: e.amount) if active else None

    # --- показатели ---
    @property
    def spent_total(self) -> float:
        return round(sum(e.net_amount for e in self._expenses), 2)

    def spent_by_category(self) -> dict[ExpenseCategory, float]:
        return {c: round(sum(e.net_amount for e in self.expenses_of(c)), 2) for c in ExpenseCategory}

    @property
    def direct_costs(self) -> float:
        return round(sum(e.net_amount for e in self._expenses if e.category.is_direct), 2)

    @property
    def remaining(self) -> float:
        return round(self._planned_total - self.spent_total, 2)

    @property
    def utilization(self) -> float:
        """Доля освоенного бюджета (больше 1 означает перерасход)."""
        return self.spent_total / self._planned_total

    @property
    def is_over_budget(self) -> bool:
        return self.spent_total > self._planned_total

    @property
    def overrun(self) -> float:
        return round(max(0.0, self.spent_total - self._planned_total), 2)

    def category_remaining(self, category: ExpenseCategory) -> float | None:
        """Остаток по статье; None, если лимит статьи не задан."""
        limit = self._limits.get(category)
        if limit is None:
            return None
        return round(limit - self.spent_by_category()[category], 2)

    def over_limit_categories(self) -> list[ExpenseCategory]:
        return [c for c in self._limits if (self.category_remaining(c) or 0) < 0]

    def would_exceed(self, amount: float, category: ExpenseCategory | None = None) -> bool:
        """Выйдет ли бюджет (общий или по статье) за лимит после такого расхода."""
        if self.spent_total + amount > self._planned_total:
            return True
        if category is not None:
            remaining = self.category_remaining(category)
            return remaining is not None and amount > remaining
        return False

    def average_daily_spend(self, start: date, end: date) -> float:
        """Средний расход в день за период [start, end]."""
        spent = sum(e.net_amount for e in self.expenses_between(start, end))
        return round(spent / ((end - start).days + 1), 2)
