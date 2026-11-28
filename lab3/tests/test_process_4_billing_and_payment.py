from decimal import Decimal
from source.enums.InvoiceStatus import InvoiceStatus


def test_billing_partial_and_full_payment(workflow, patient, accountant, sample_services):
    invoice = workflow.issue_invoice_from_services(
        bill_id="BILL-1",
        invoice_id="INV-1",
        patient=patient,
        services=sample_services,
        accountant=accountant,
    )
    assert invoice.total_amount == Decimal("7000.00")
    assert invoice.status == InvoiceStatus.ISSUED

    # Частичная оплата
    workflow.pay_invoice("INV-1", "PAY-1", Decimal("3000.00"), patient.full_name, accountant)
    assert invoice.status == InvoiceStatus.PARTIALLY_PAID
    assert invoice.calculate_amount() == Decimal("4000.00")

    # Полная оплата остатка
    workflow.pay_invoice("INV-1", "PAY-2", Decimal("4000.00"), patient.full_name, accountant)
    assert invoice.status == InvoiceStatus.PAID
    assert invoice.calculate_amount() == Decimal("0.00")
    assert len(workflow.payment_ledger.payments) == 2
