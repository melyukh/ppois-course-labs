from decimal import Decimal
from source.enums.InvoiceStatus import InvoiceStatus
from source.interfaces.IPayable import IPayable

class PatientInvoice(IPayable):
    def __init__(self, invoice_id: str, patient_id: str, bill_id: str, total_amount: Decimal):
        self.invoice_id = invoice_id
        self.patient_id = patient_id
        self.bill_id = bill_id
        self.total_amount = Decimal(str(total_amount))
        self.paid_amount = Decimal("0.00")
        self.status = InvoiceStatus.ISSUED

    def calculate_amount(self) -> Decimal:
        return self.total_amount - self.paid_amount

    def pay(self, amount: Decimal) -> None:
        self.paid_amount += Decimal(str(amount))
        if self.paid_amount >= self.total_amount:
            self.status = InvoiceStatus.PAID
        elif self.paid_amount > Decimal("0.00"):
            self.status = InvoiceStatus.PARTIALLY_PAID
