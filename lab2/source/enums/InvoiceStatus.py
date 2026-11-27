from enum import Enum


class InvoiceStatus(Enum):
    """Состояние счёта, выставленного заказчику."""
    ISSUED = "issued"                      # выставлен
    PARTIALLY_PAID = "partially_paid"      # оплачен частично
    PAID = "paid"                          # оплачен полностью
    CANCELLED = "cancelled"                # отменён

    @property
    def is_final(self) -> bool:
        return self in (InvoiceStatus.PAID, InvoiceStatus.CANCELLED)

    @property
    def is_open(self) -> bool:
        """Счёт ещё ждёт оплаты."""
        return not self.is_final
