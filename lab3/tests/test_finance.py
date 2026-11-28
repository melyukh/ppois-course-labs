from decimal import Decimal
import pytest

from source.enums.InvoiceStatus import InvoiceStatus
from source.models.finance.MedicalBill import MedicalBill
from source.models.finance.PatientInvoice import PatientInvoice
from source.models.finance.Budget import Budget
from source.exceptions.InvalidPaymentError import InvalidPaymentError


def test_bill_invoice_and_partial_payments(patient):
    bill = MedicalBill("BILL-10", patient.patient_id)
    bill.add_service("S-1", "Приём", Decimal("1500.00"))
    bill.add_service("S-2", "ЭКГ", Decimal("1000.00"))
    assert bill.calculate_total() == Decimal("2500.00")

    invoice = PatientInvoice("INV-10", patient.patient_id, bill.bill_id, bill.calculate_total())
    assert invoice.status == InvoiceStatus.ISSUED
    assert invoice.calculate_amount() == Decimal("2500.00")

    invoice.pay(Decimal("1000.00"))
    assert invoice.status == InvoiceStatus.PARTIALLY_PAID
    assert invoice.calculate_amount() == Decimal("1500.00")

    invoice.pay(Decimal("1500.00"))
    assert invoice.status == InvoiceStatus.PAID
    assert invoice.calculate_amount() == Decimal("0.00")


def test_budget_limit_enforcement():
    budget = Budget("DEPT-1", Decimal("10000.00"))
    budget.allocate_expense(Decimal("7000.00"))
    assert budget.get_remaining() == Decimal("3000.00")

    with pytest.raises(InvalidPaymentError):
        budget.allocate_expense(Decimal("4000.00"))
