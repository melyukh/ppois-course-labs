from decimal import Decimal
from datetime import datetime
from source.enums.PaymentStatus import PaymentStatus

class Payment:
    def __init__(self, payment_id: str, invoice_id: str, amount: Decimal, payer_name: str):
        self.payment_id = payment_id
        self.invoice_id = invoice_id
        self.amount = Decimal(str(amount))
        self.payer_name = payer_name
        self.timestamp = datetime.now()
        self.status = PaymentStatus.COMPLETED
