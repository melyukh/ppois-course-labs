"""Контракты: Estimate, EstimateItem, Contract, Invoice, Penalty."""
from datetime import date, datetime, timedelta

import pytest

from lab2.source.enums.ApprovalStatus import ApprovalStatus
from lab2.source.enums.ContractStatus import ContractStatus
from lab2.source.enums.EmployeeRole import EmployeeRole as R
from lab2.source.enums.ExpenseCategory import ExpenseCategory as C
from lab2.source.enums.InvoiceStatus import InvoiceStatus
from lab2.source.enums.WorkUnit import WorkUnit as U
from lab2.source.exceptions.ApprovalError import InvalidApprovalStateError
from lab2.source.exceptions.AuthorizationError import NotAuthorizedError
from lab2.source.exceptions.ContractsErrors import InvalidContractStateError
from lab2.source.exceptions.PaymentsErrors import InvalidAmountError
from lab2.source.models.construction.ConstructionSite import ConstructionSite
from lab2.source.models.contracts.Contract import Contract
from lab2.source.models.contracts.Estimate import Estimate
from lab2.source.models.contracts.EstimateItem import EstimateItem
from lab2.source.models.contracts.Invoice import Invoice
from lab2.source.models.contracts.Penalty import Penalty
from lab2.source.models.people.Employee import Employee

D = date(2026, 11, 27)
NOW = datetime(2026, 11, 27, 9)


def employee(uid, role):
    return Employee(uid, "Имя " + uid, role, "BY" + uid, clock=lambda: NOW)


def item(category=C.MATERIALS, quantity=10, price=100):
    return EstimateItem("работа", category, U.SQUARE_METERS, quantity, price)


@pytest.fixture
def site():
    return ConstructionSite("s", "Объект", "ул. 1", D, D + timedelta(100))


@pytest.fixture
def estimate(site):
    est = Estimate("e1", "Смета", site, D)
    est.add_item(item(C.MATERIALS, 10, 100))      # 1000
    est.add_item(item(C.LABOR, 5, 200))           # 1000
    return est


def approve(est):
    est.submit_for_approval()
    est.approve(employee("m", R.ENGINEER), D)
    return est


@pytest.fixture
def contract(estimate, site):
    return Contract("c1", object(), site, approve(estimate), D, D + timedelta(90),
                    markup_percent=10, prepayment_percent=30)      # цена 2200, предоплата 660


# ---------- EstimateItem ----------
@pytest.mark.parametrize("kwargs, error", [
    (dict(description=" "), ValueError),
    (dict(quantity=0), ValueError),
    (dict(unit_price=0), InvalidAmountError),
    (dict(unit_price=-1), InvalidAmountError),
])
def test_estimate_item_validation(kwargs, error):
    args = dict(description="x", category=C.LABOR, unit=U.PIECES, quantity=1, unit_price=1)
    args.update(kwargs)
    with pytest.raises(error):
        EstimateItem(**args)


def test_estimate_item_totals():
    i = EstimateItem(" кладка ", C.LABOR, U.SQUARE_METERS, 12.5, 8)
    assert (i.description, i.total, i.total_with_markup(10)) == ("кладка", 100, 110)
    with pytest.raises(ValueError):
        i.total_with_markup(-1)


# ---------- Estimate ----------
def test_estimate_totals_and_edit_rules(estimate):
    assert estimate.total == 2000 and estimate.total_by_category()[C.LABOR] == 1000
    assert estimate.total_with_reserve(10) == 2200 and estimate.share_of(C.LABOR) == 0.5
    first = estimate.items[0]
    with pytest.raises(ValueError):
        estimate.add_item(first)                      # дубль позиции
    estimate.remove_item(first.item_id)
    estimate.submit_for_approval()
    with pytest.raises(InvalidApprovalStateError):
        estimate.add_item(item())                     # после отправки правки закрыты


def test_estimate_approval_and_budget(estimate, site):
    with pytest.raises(ValueError):
        Estimate("e", "n", site, D).submit_for_approval()          # пустая
    with pytest.raises(InvalidApprovalStateError):
        estimate.to_budget("b", "Бюджет", D)                       # не утверждена
    estimate.submit_for_approval()
    with pytest.raises(NotAuthorizedError):
        estimate.approve(employee("w", R.WORKER), D)
    estimate.approve(employee("m", R.SITE_MANAGER), D)
    assert estimate.status is ApprovalStatus.APPROVED
    budget = estimate.to_budget("b", "Бюджет", D, reserve_percent=10)
    assert budget.planned_total == 2200 and budget.category_limit(C.LABOR) == 1100
    assert budget.category_limit(C.SAFETY) is None and budget.site is site


# ---------- Contract ----------
@pytest.mark.parametrize("kwargs", [
    dict(contract_id=" "), dict(end_date=D), dict(markup_percent=-1),
    dict(prepayment_percent=101), dict(daily_penalty_percent=101),
])
def test_contract_validation(estimate, site, kwargs):
    args = dict(contract_id="c", customer=object(), site=site, estimate=estimate,
                start_date=D, end_date=D + timedelta(10))
    args.update(kwargs)
    with pytest.raises(ValueError):
        Contract(**args)


def test_contract_foreign_site_estimate(estimate):
    other = ConstructionSite("o", "Другой", "ул. 2", D, D + timedelta(10))
    with pytest.raises(ValueError):
        Contract("c", object(), other, estimate, D, D + timedelta(10))


def test_contract_price_and_sign(estimate, site):
    contract = Contract("c", object(), site, estimate, D, D + timedelta(90),
                        markup_percent=10, prepayment_percent=30)
    assert contract.price == 2200 and contract.required_prepayment == 660
    with pytest.raises(InvalidContractStateError):
        contract.sign(D)                                           # смета не утверждена
    approve(estimate)
    contract.sign(D)
    assert contract.status is ContractStatus.ACTIVE and contract.signed_on == D
    with pytest.raises(InvalidContractStateError):
        contract.sign(D)


def test_contract_invoices_and_prepayment(contract):
    with pytest.raises(InvalidContractStateError):
        contract.issue_invoice(10, D, D)                           # ещё не подписан
    contract.sign(D)
    prepayment = contract.issue_prepayment_invoice(D, D + timedelta(10))
    assert prepayment.amount == 660 and contract.uninvoiced == 1540
    with pytest.raises(InvalidContractStateError):
        contract.issue_prepayment_invoice(D, D)                    # второй раз нельзя
    with pytest.raises(InvalidAmountError):
        contract.issue_invoice(1540.01, D, D)                      # больше остатка
    prepayment.register_payment(660, D)
    invoice = contract.issue_invoice(1540, D, D + timedelta(30))
    assert contract.is_fully_invoiced and contract.paid_total == 660 and contract.balance_due == 1540
    assert contract.overdue_invoices(D + timedelta(31)) == [invoice]
    assert contract.overdue_invoices(D + timedelta(30)) == []


# ---------- Invoice ----------
def test_invoice_payments_and_cancel_rules(contract):
    contract.sign(D)
    invoice = contract.issue_invoice(500, D, D + timedelta(5))
    assert invoice.status is InvoiceStatus.ISSUED and invoice.balance == 500
    for bad in (0, -1, 500.01):
        with pytest.raises(InvalidAmountError):
            invoice.register_payment(bad, D)
    invoice.register_payment(200, D + timedelta(2))
    assert invoice.status is InvoiceStatus.PARTIALLY_PAID and invoice.days_overdue(D + timedelta(9)) == 4
    with pytest.raises(InvalidContractStateError):
        invoice.cancel("x", D)                                     # уже есть оплата
    invoice.register_payment(300, D + timedelta(3))
    assert invoice.status is InvoiceStatus.PAID
    with pytest.raises(InvalidContractStateError):
        invoice.register_payment(1, D)                             # закрыт


def test_invoice_validation_and_cancel(contract):
    with pytest.raises(ValueError):
        Invoice(contract, 5, D, D - timedelta(1))
    with pytest.raises(InvalidAmountError):
        Invoice(contract, 0, D, D)
    contract.sign(D)
    invoice = contract.issue_invoice(100, D, D)
    invoice.cancel(" ошибка ", D)
    assert invoice.status is InvoiceStatus.CANCELLED and contract.invoiced_total == 0
    with pytest.raises(InvalidContractStateError):
        invoice.cancel("ещё", D)


# ---------- Penalty ----------
def test_delay_penalty_lifecycle(contract):
    with pytest.raises(InvalidContractStateError):
        contract.impose_penalty("x", 10, D)                        # не подписан
    contract.sign(D)
    late = contract.end_date + timedelta(5)
    with pytest.raises(ValueError):
        contract.impose_delay_penalty(contract.end_date, D)        # просрочки нет
    penalty = contract.impose_delay_penalty(late, late)
    assert penalty.amount == pytest.approx(2200 * 0.1 / 100 * 5) and contract.open_penalties_total == penalty.amount
    with pytest.raises(InvalidContractStateError):
        penalty.to_expense()                                       # ещё не оплачен
    penalty.pay(late + timedelta(1))
    expense = penalty.to_expense()
    assert expense.amount == penalty.amount and expense.category is C.OTHER and contract.open_penalties_total == 0
    with pytest.raises(InvalidContractStateError):
        penalty.waive("x", late + timedelta(2))                    # уже оплачен


def test_penalty_waive_and_validation(contract):
    with pytest.raises(ValueError):
        Penalty(contract, " ", 5, D)
    with pytest.raises(InvalidAmountError):
        Penalty(contract, "x", 0, D)
    penalty = Penalty(contract, "брак", 50, D)
    with pytest.raises(ValueError):
        penalty.waive(" ", D)
    penalty.waive("договорились", D)
    assert penalty.is_waived and penalty.amount_due == 0 and not penalty.is_open


# ---------- закрытие и расторжение ----------
def test_complete_requires_everything_paid(contract):
    with pytest.raises(InvalidContractStateError):
        contract.complete(D)                                       # не действует
    contract.sign(D)
    with pytest.raises(InvalidContractStateError):
        contract.complete(D)                                       # не выставлено
    invoice = contract.issue_invoice(2200, D, D + timedelta(5))
    with pytest.raises(InvalidContractStateError):
        contract.complete(D)                                       # не оплачено
    invoice.register_payment(2200, D)
    penalty = contract.impose_penalty("брак", 10, D)
    with pytest.raises(InvalidContractStateError):
        contract.complete(D)                                       # штраф открыт
    penalty.waive("простили", D)
    contract.complete(D + timedelta(60))
    assert contract.status is ContractStatus.COMPLETED


def test_terminate_cancels_only_unpaid_invoices(contract):
    contract.sign(D)
    unpaid = contract.issue_invoice(500, D, D + timedelta(5))
    partial = contract.issue_invoice(300, D, D + timedelta(5))
    partial.register_payment(100, D)
    with pytest.raises(ValueError):
        contract.terminate(" ", D)
    contract.terminate("заказчик отказался", D + timedelta(3))
    assert contract.status is ContractStatus.TERMINATED
    assert unpaid.status is InvoiceStatus.CANCELLED and partial.status is InvoiceStatus.PARTIALLY_PAID
    with pytest.raises(InvalidContractStateError):
        contract.issue_invoice(10, D, D)
