from datetime import date, timedelta
from decimal import Decimal
import pytest

from source.models.finance.PatientInvoice import PatientInvoice
from source.models.finance.Payroll import Payroll
from source.exceptions.InvalidPaymentError import InvalidPaymentError
from source.exceptions.AuthorizationError import AuthorizationError


def test_payment_ledger_and_overpayment_error(payment_ledger, patient):
    inv = PatientInvoice("INV-100", patient.patient_id, "BILL-100", Decimal("5000.00"))
    payment_ledger.register_invoice(inv)

    payment = payment_ledger.record_payment("INV-100", "PAY-1", Decimal("2000.00"), patient.full_name)
    assert payment.amount == Decimal("2000.00")
    assert inv.calculate_amount() == Decimal("3000.00")

    with pytest.raises(InvalidPaymentError):
        payment_ledger.record_payment("INV-100", "PAY-2", Decimal("4000.00"), patient.full_name)


def test_approval_registry(approval_registry, head_doctor):
    payroll = Payroll("PRL-10", head_doctor.employee_id, "2026-11", Decimal("120000.00"))
    approval_registry.approve_item(payroll, head_doctor.employee_id, "Проверено")
    assert payroll.is_approved() is True
    assert len(approval_registry.records) == 1

    with pytest.raises(AuthorizationError):
        approval_registry.approve_item(payroll, "", "Пустой ID")


def test_certificate_registry(cert_registry, cardiologist, future_date):
    assert cert_registry.verify(cardiologist) is True
    cert_registry.register_certificate(cardiologist, "LIC-NEW", future_date + timedelta(days=30))
    assert cardiologist.license_number == "LIC-NEW"
