from abc import ABC, abstractmethod

class ITreatable(ABC):
    @abstractmethod
    def perform_treatment(self, performer_id: str, details: str) -> None:
        """Выполнить лечебную или диагностическую манипуляцию."""
        pass
