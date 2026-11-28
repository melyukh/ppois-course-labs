from abc import ABC, abstractmethod
from datetime import date

class IInspectable(ABC):
    @abstractmethod
    def inspect(self, inspector_id: str, inspection_date: date, passed: bool, notes: str = "") -> bool:
        """Провести техническую проверку и вернуть результат (исправен ли объект)."""
        pass
