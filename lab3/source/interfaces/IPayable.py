from abc import ABC, abstractmethod
from decimal import Decimal

class IPayable(ABC):
    @abstractmethod
    def calculate_amount(self) -> Decimal:
        """Рассчитать сумму к начислению или оплате."""
        pass

    @abstractmethod
    def pay(self, amount: Decimal) -> None:
        """Зафиксировать оплату или выплату."""
        pass
