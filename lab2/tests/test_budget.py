"""Бюджет: Budget, Expense, ExpenseCategory."""
from datetime import date, datetime, timedelta

import pytest

from lab2.source.enums.EmployeeRole import EmployeeRole as R
from lab2.source.enums.ExpenseCategory import ExpenseCategory as C
from lab2.source.exceptions.PaymentsErrors import InvalidAmountError
from lab2.source.models.construction.ConstructionSite import ConstructionSite
from lab2.source.models.finance.Budget import Budget
from lab2.source.models.finance.Expense import Expense
from lab2.source.models.finance.Payment import Payment
from lab2.source.models.people.Employee import Employee

D = date(2026, 11, 27)
NOW = datetime(2026, 11, 27, 9)


@pytest.fixture
def site():
    return ConstructionSite("s", "Объект", "ул. 1", D, D + timedelta(100))


@pytest.fixture
def budget(site):
    return Budget("bd", "Бюджет", site, 1000, D)


# ---------- ExpenseCategory ----------
@pytest.mark.parametrize("category, direct", [
    (C.LABOR, True), (C.MATERIALS, True), (C.EQUIPMENT, True), (C.SUBCONTRACT, True),
    (C.TRANSPORT, False), (C.SAFETY, False), (C.OTHER, False),
])
def test_category_is_direct(category, direct):
    assert category.is_direct is direct


# ---------- Expense ----------
@pytest.mark.parametrize("amount", [0, -5])
def test_expense_rejects_non_positive_amount(amount):
    with pytest.raises(InvalidAmountError):
        Expense(C.OTHER, amount, D)


def test_expense_cancel():
    expense = Expense(C.MATERIALS, 100, D, " цемент ", " ТТН-1 ")
    assert (expense.description, expense.document_ref, expense.is_documented) == ("цемент", "ТТН-1", True)
    assert expense.is_within(D, D) and not expense.is_within(D + timedelta(1), D + timedelta(2))
    with pytest.raises(ValueError):
        expense.cancel(" ", D)
    with pytest.raises(ValueError):
        expense.cancel("x", D - timedelta(1))
    expense.cancel("дубль", D)
    assert expense.is_cancelled and expense.net_amount == 0
    with pytest.raises(ValueError):
        expense.cancel("ещё", D)


def test_expense_from_payment():
    worker = Employee("w", "Рабочий", R.WORKER, "BY1", clock=lambda: NOW)
    payment = Payment(worker, 50, NOW, "Выплата")
    expense = Expense.from_payment(payment, C.LABOR, "ВЕД-7")
    assert (expense.amount, expense.incurred_on, expense.description) == (50, D, "Выплата")
    assert expense.payment is payment and expense.is_linked_to_payment


# ---------- Budget ----------
@pytest.mark.parametrize("budget_id, name, total, error", [
    ("", "n", 10, ValueError), ("b", " ", 10, ValueError),
    ("b", "n", 0, InvalidAmountError), ("b", "n", -1, InvalidAmountError),
])
def test_budget_validation(site, budget_id, name, total, error):
    with pytest.raises(error):
        Budget(budget_id, name, site, total, D)


def test_budget_spending_indicators(budget):
    first, second = Expense(C.MATERIALS, 300, D), Expense(C.LABOR, 200, D + timedelta(1))
    budget.add_expense(first)
    budget.add_expense(second)
    with pytest.raises(ValueError):
        budget.add_expense(first)                                  # дубль
    cancelled = Expense(C.OTHER, 5, D)
    cancelled.cancel("x", D)
    with pytest.raises(ValueError):
        budget.add_expense(cancelled)                              # отменённый нельзя
    assert budget.spent_total == 500 and budget.remaining == 500 and budget.utilization == 0.5
    assert budget.direct_costs == 500 and budget.largest_expense() is first
    assert budget.spent_by_category()[C.MATERIALS] == 300 and budget.expenses_of(C.LABOR) == [second]
    assert budget.average_daily_spend(D, D + timedelta(1)) == 250
    with pytest.raises(ValueError):
        budget.expenses_between(D + timedelta(1), D)
    first.cancel("возврат", D)
    assert budget.spent_total == 200 and budget.largest_expense() is second


def test_budget_limits_and_overrun(budget):
    budget.set_category_limit(C.MATERIALS, 400)
    budget.set_category_limit(C.LABOR, 500)
    with pytest.raises(ValueError):
        budget.set_category_limit(C.EQUIPMENT, 200)                # сумма лимитов > бюджета
    with pytest.raises(InvalidAmountError):
        budget.set_category_limit(C.SAFETY, 0)
    budget.add_expense(Expense(C.MATERIALS, 450, D))
    assert budget.over_limit_categories() == [C.MATERIALS]
    assert budget.category_remaining(C.MATERIALS) == -50 and budget.category_remaining(C.SAFETY) is None
    assert budget.would_exceed(10, C.MATERIALS) and not budget.would_exceed(10, C.LABOR)
    budget.add_expense(Expense(C.OTHER, 600, D))
    assert budget.is_over_budget and budget.overrun == 50


def test_budget_revise_total(budget):
    budget.set_category_limit(C.LABOR, 600)
    with pytest.raises(ValueError):
        budget.revise_total(500, "урезали", D)                     # меньше суммы лимитов
    with pytest.raises(ValueError):
        budget.revise_total(2000, " ", D)
    with pytest.raises(InvalidAmountError):
        budget.revise_total(0, "x", D)
    budget.revise_total(2000, "рост цен", D)
    assert budget.planned_total == 2000 and budget.revisions == [(D, 1000, 2000, "рост цен")]
