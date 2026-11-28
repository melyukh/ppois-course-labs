from abc import ABC, abstractmethod

class IApprovable(ABC):
    @abstractmethod
    def approve(self, approver_id: str) -> None:
        """Утвердить документ, табель или заявку."""
        pass

    @abstractmethod
    def is_approved(self) -> bool:
        """Проверить, утверждён ли объект."""
        pass
