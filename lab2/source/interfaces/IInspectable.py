from typing import Protocol, List
from datetime import date 

class IInspectable(Protocol):
    """Объект, который периодически проверяет инспектор."""

    @property
    def last_inspection_date(self) -> date | None: ...

    @property
    def inspection_interval_days(self) -> int: ...

    def needs_inspection(self, today: date) -> bool:
        """Пора ли проверять (по интервалу с последней инспекции)."""
        ...

    def inspect(self, inspector: SafetyInspector, on: date) -> InspectionReport:
        """Провести инспекцию, зафиксировать нарушения и вернуть отчёт."""
        ...

    def get_violations(self) -> List[Violation]:
        """Копия списка неустранённых нарушений."""
        ...

    def resolve_violation(self, violation: Violation, on: date) -> None:
        """Отметить нарушение устранённым."""
        ...

    def is_compliant(self) -> bool:
        """Нет ни одного неустранённого нарушения."""
        ...

    def get_inspection_history(self) -> List[InspectionReport]:
        """Копия списка проведённых инспекций."""
        ...