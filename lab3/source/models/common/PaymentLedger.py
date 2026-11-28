from decimal import Decimal
from source.models.finance.PatientInvoice import PatientInvoice
from source.models.finance.Payment import Payment
from source.enums.PaymentStatus import PaymentStatus
from source.exceptions.InvalidPaymentError import InvalidPaymentError


class PaymentLedger:
    """Реестр счетов и платежей пациентов."""

    def __init__(self):
        self.invoices: dict[str, PatientInvoice] = {}
        self.payments: list[Payment] = []

    def register_invoice(self, invoice: PatientInvoice) -> None:
        self.invoices[invoice.invoice_id] = invoice

    def record_payment(self, invoice_id: str, payment_id: str, amount: Decimal, payer_name: str) -> Payment:
        invoice = self.invoices.get(invoice_id)
        if invoice is None:
            raise InvalidPaymentError(f"Счёт {invoice_id} не найден в реестре")
        amt = Decimal(str(amount))
        if amt <= Decimal("0.00"):
            raise InvalidPaymentError("Сумма платежа должна быть положительной")
        remaining = invoice.calculate_amount()
        if amt > remaining:
            raise InvalidPaymentError("Сумма платежа превышает остаток по счёту")

        invoice.pay(amt)
        payment = Payment(payment_id=payment_id, invoice_id=invoice_id, amount=amt, payer_name=payer_name)
        payment.status = PaymentStatus.COMPLETED
        self.payments.append(payment)
        return payment
